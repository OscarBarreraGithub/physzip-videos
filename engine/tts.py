"""Text-to-speech engines for narrate.py and audition.py.

An engine turns one sentence into mono float32 audio at `engine.sr`.
A voice spec is  engine:voice  and picks both:

  kokoro:af_heart                  Kokoro-82M voice (54 built in)
  kokoro:am_michael+am_fenrir      an even blend of two Kokoro voices
  kokoro:af_heart*0.7+af_bella*0.3 a weighted blend
  phonon:Miles                     Phonon 31M voice (about 40 English voices; see ptts.catalog_voices())
  pocket:alba                      Kyutai Pocket TTS voice (optional: uv pip install --python .venv/bin/python pocket-tts)
  af_heart                         no engine named means Kokoro

`speed` is the speaking rate. Kokoro takes it natively; the other engines speak at
their own pace and are then time-stretched (pitch kept) with ffmpeg.
"""
import subprocess
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent


def _models_dir():
    """Where the Kokoro model files are; they are downloaded into ./models the first time Kokoro is used."""
    for d in (ROOT.parent / "models", ROOT / "models", Path("/opt/video-studio/models")):
        if (d / "kokoro-v1.0.onnx").exists() and (d / "voices-v1.0.bin").exists():
            return d
    import urllib.request
    d = ROOT.parent / "models"
    d.mkdir(exist_ok=True)
    base = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
    for f in ("kokoro-v1.0.onnx", "voices-v1.0.bin"):
        print(f"downloading {f} for the Kokoro voices (once, about 340 MB in all) ...", flush=True)
        try:
            urllib.request.urlretrieve(base + f, d / (f + ".part"))
        except Exception:
            subprocess.run(["curl", "-fsSL", "--retry", "3", "-o", str(d / (f + ".part")), base + f], check=True)
        (d / (f + ".part")).rename(d / f)
    return d


def stretch(audio, sr, speed):
    """Change tempo without changing pitch."""
    if abs(speed - 1.0) < 0.005:
        return audio
    p = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-",
                        "-af", f"atempo={speed:.4f}", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-"],
                       input=audio.astype(np.float32).tobytes(), capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.float32).copy()


def trim(audio, sr, pad=0.05, floor=0.0015):
    """Cut leading and trailing near-silence so pauses are set by the timeline, not the engine."""
    loud = np.flatnonzero(np.abs(audio) > floor)
    if not len(loud):
        return audio
    a, b = max(0, loud[0] - int(pad * sr)), min(len(audio), loud[-1] + int(pad * sr))
    return audio[a:b]


class Kokoro:
    """Kokoro-82M through kokoro-onnx. Fast on a CPU; 54 built-in voices; blends supported."""
    name, sr, _model = "kokoro", 24000, None

    def __init__(self, voice="af_heart", speed=1.0):
        from kokoro_onnx import Kokoro as K
        if Kokoro._model is None:
            d = _models_dir()
            Kokoro._model = K(str(d / "kokoro-v1.0.onnx"), str(d / "voices-v1.0.bin"))
        self.k, self.voice_name, self.speed = Kokoro._model, voice, speed
        self.voice = self._blend(voice) if ("+" in voice or "*" in voice) else voice

    def _blend(self, spec):
        parts = [p.split("*") for p in spec.split("+")]
        weights = np.array([float(p[1]) if len(p) > 1 else 1.0 for p in parts], np.float32)
        styles = [self.k.get_voice_style(p[0].strip()) for p in parts]
        return sum(w * s for w, s in zip(weights / weights.sum(), styles)).astype(np.float32)

    def say(self, text):
        audio, _ = self.k.create(text, voice=self.voice, speed=self.speed, lang="en-us")
        return audio.astype(np.float32)


class Phonon:
    """Phonon 31M (Gradium) through ptts. Very fast on a CPU; voices are picked by name."""
    name, _model = "phonon", None

    def __init__(self, voice="Miles", speed=1.0):
        import ptts
        if Phonon._model is None:
            Phonon._model = ptts.TTS("hf://gradium/phonon-31m-en", lang="en")
        self.t, self.voice_name, self.speed, self.sr = Phonon._model, voice, speed, Phonon._model.sample_rate

    def say(self, text):
        audio = np.asarray(self.t.synth(text, voice=self.voice_name), np.float32)
        return stretch(trim(audio, self.sr), self.sr, self.speed)


class Pocket:
    """Kyutai Pocket TTS. Runs on a CPU through PyTorch; voices are picked by name."""
    name, _model, _states = "pocket", None, {}

    def __init__(self, voice="alba", speed=1.0):
        from pocket_tts import TTSModel
        if Pocket._model is None:
            Pocket._model = TTSModel.load_model()
        self.t, self.voice_name, self.speed, self.sr = Pocket._model, voice, speed, Pocket._model.sample_rate
        if voice not in Pocket._states:
            Pocket._states[voice] = self.t.get_state_for_audio_prompt(voice)

    def say(self, text):
        audio = self.t.generate_audio(Pocket._states[self.voice_name], text).numpy().astype(np.float32)
        return stretch(trim(audio, self.sr), self.sr, self.speed)


ENGINES = {"kokoro": Kokoro, "phonon": Phonon, "pocket": Pocket}


def make(spec="phonon:Russell", speed=1.0):
    """Build an engine from a voice spec such as 'phonon:Miles' or 'af_heart'."""
    engine, voice = spec.split(":", 1) if spec.split(":")[0] in ENGINES else ("kokoro", spec)
    e = ENGINES[engine](voice, speed)
    e.key = f"{engine}:{voice}|{speed}"
    return e
