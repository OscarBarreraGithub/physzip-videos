"""For styles drawn by another engine: add the narration and the captions to a silent picture, and check the file.

A style's render.py makes the picture with its own tool and calls finish(). The canvas styles do the same
work inside render.mjs.
"""
import subprocess

import gates


def finish(folder, picture, style, duration, hint=""):
    """Write out/NAME.mp4 from `picture`, confirm its length and size, and record the render gate. Returns 0 when it passed."""
    out = folder / "out" / f"{folder.name}.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(picture), "-i", str(folder / "audio" / "narration.wav"), "-i", str(folder / "out" / "captions.srt"),
                    "-map", "0:v", "-map", "1:a", "-map", "2:s", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                    "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-c:s", "mov_text",
                    "-metadata:s:s:0", "language=eng", "-movflags", "+faststart", str(out)], check=True)
    probe = lambda entries, stream: subprocess.run(["ffprobe", "-v", "error", *stream, "-show_entries", entries, "-of", "csv=p=0", str(out)],
                                                   capture_output=True, text=True).stdout.strip()
    dur, size = float(probe("format=duration", []) or 0), probe("stream=width,height", ["-select_streams", "v:0"])
    black = subprocess.run(["ffmpeg", "-v", "info", "-i", str(out), "-vf", "blackdetect=d=1.5:pix_th=0.06:pic_th=0.9995", "-an", "-f", "null", "-"],
                           capture_output=True, text=True).stderr.count("black_start")
    problems = []
    if abs(dur - duration) > 0.5:
        problems.append(f"the picture is {dur:.1f} s and the narration {duration:.1f} s" + (f": {hint}" if hint else ""))
    if size != "1920,1080":
        problems.append(f"the frame is {size}")
    if black:
        problems.append(f"{black} stretches of black longer than 1.5 s")
    summary = f"{out.name}: {dur:.1f} s, {size.replace(',', 'x')}, {style} style" + ("; " + "; ".join(problems) if problems else "; length, size and no long black stretch confirmed")
    print(summary)
    gates.record(folder, "render", not problems, summary, "picture", file=str(out))
    return 0 if not problems else 1
