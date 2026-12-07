# 0. Setting up

The person asked for a video. They did not ask to install software, and many of them have never opened
a terminal. Do the whole setup yourself. Bring the person in only when the computer needs something
that only they can give, and then make it easy for them.

## What you do on your own

1. Say one sentence before you start: "I am setting up the tools first. This takes about ten minutes
   the first time and downloads about 3 GB. I will tell you when it is ready."
2. Run `./video doctor`. If it ends with `ready`, skip to step 4.
3. Run `./setup.sh`. It is safe to run again after any failure, and it continues where it stopped.
4. Run `./video selftest`. It builds a one-minute example and every check has to pass.
5. Say one sentence when it is done: "The tools are ready." Then go on with the video.

Do not ask permission for any of this. What `./setup.sh` installs stays inside this folder, apart from
`uv`, the voice models and a copy of the Chromium browser, which go into the usual cache folders in the
person's home folder. Nothing is installed system-wide.

A style other than the default needs one more command the first time, `./video styles setup ID`.
Run it when the person picks that style.

## When you need the person

Two things need them: a program that has to be installed on the computer itself (ffmpeg, Node), and
anything that asks for their password. Ask before you install a program on their computer, in one
sentence that says what it is and why.

## How to talk when something breaks

Assume the person has no technical background.

- Try to fix it yourself first. Read the message, run the fix it names, and run `./setup.sh` again.
  Most failures are a download that stopped halfway, and running it again is the fix.
- If you still need the person, say what happened in one plain sentence. Do not paste the error.
  "The program that makes video files is not on this computer yet" is enough.
- Give one step at a time. Say exactly what to open, what to type or click, and what they will see.
  Then wait for them to say it is done.
- Offer one way to do it. Do not list alternatives.
- Tell them when something is normal: a password that shows nothing while it is typed, a download that
  sits still for a minute, a window that asks for permission.
- After each step, check the result yourself with `./video doctor`, and tell them it worked.
- Say that nothing is broken and nothing is lost. Setup can be repeated any number of times.
- If the same step fails twice, stop. Say plainly what is not working, what you tried, and that this
  computer may need someone who can look at it. Do not keep trying new things on their machine.

## The usual problems

Each one has how to recognise it, what to try yourself, and words to use with the person.

**ffmpeg is missing.** `./setup.sh` prints `ffmpeg MISSING`.
On Linux, when you can run `sudo` without a password, run `sudo apt-get install -y ffmpeg`.
On a Mac with Homebrew (`brew --version` works), ask, then run `brew install ffmpeg`.
On a Mac without Homebrew, the person has to install it:

> One program is missing: ffmpeg, which turns pictures and sound into a video file. I can't install it
> without you. It takes about five minutes.
> 1. Open the app called Terminal. Press Command and Space together, type Terminal, and press Return.
> 2. Go to brew.sh in your browser. Copy the one line in the grey box near the top of the page.
> 3. Paste it into the Terminal window and press Return. It will ask for your Mac password. Nothing
>    appears while you type it. That is normal. Press Return when you have typed it.
> 4. Wait until it stops printing and shows a line ending in % or $. Then tell me, and I will do the rest.

**Node is missing or too old.** `./setup.sh` prints `node MISSING`. Node 18 or newer is needed, and
the motion graphics style needs 22.19 or newer.

> One program is missing: Node, which draws the pictures. Please go to nodejs.org, press the green
> button that says LTS, and open the file it downloads. Click Continue until it finishes. Then tell me.

**A download is blocked or the network is down.** Messages contain `Could not resolve`,
`Connection refused`, `403`, `timed out`, or `could not load them`. Run `./setup.sh` once more. If it
fails at the same place:

> The setup needs to download its voice models and can't reach the internet from here. Please check
> that this computer is online. If you are on a work or university network, it may be blocking
> downloads, and a home network or a phone hotspot will work.

In a cloud session with restricted network access, the environment has to allow these hosts, and the
person changes that in the environment's settings: `astral.sh`, `github.com`,
`objects.githubusercontent.com`, `pypi.org`, `files.pythonhosted.org`, `download.pytorch.org`,
`registry.npmjs.org`, `huggingface.co`, `cdn.playwright.dev`, `arxiv.org`, `export.arxiv.org`, and
`cdn.jsdelivr.net` for the motion graphics style.

**The disk is full.** Messages contain `No space left on device`. Run `df -h .` to see how much is free.

> The setup needs about 3 GB of free space and this computer has less than that left. Could you free
> some space, for example by emptying the Trash or removing a large file you no longer need? Tell me
> when you have, and I will carry on from where it stopped.

**The browser does not start.** `./setup.sh` prints `browser MISSING`. Run
`npx playwright install chromium`. On Linux, if it names missing system libraries, run
`npx playwright install --with-deps chromium`, which needs `sudo`.

**A password is asked for.** You cannot type it. Ask the person to run that one command themselves, and
give it to them on a line of its own to copy. Tell them that the password does not show while typed.

**Windows.** The tools run on macOS and Linux.

> These tools don't run on Windows directly. The simplest way is to open this project in Claude Code
> on the web, where it runs on a Linux computer in the cloud and nothing has to be installed on yours.

**The selftest fails.** Run it once more. If the same step fails, the message names the step. Tell the
person which step it was in plain words (the voice, the listening check, the pictures, the video
file), and that you will try the video anyway if the step is not one the video needs.

## What the tools need

macOS or Linux, about 3 GB of disk, and a network connection for the first run. Everything runs on a
CPU. No account and no API key is needed. After setup, making a video needs the network only to fetch
the paper, and for the motion graphics style.
