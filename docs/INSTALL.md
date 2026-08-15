# Installing Synora

Synora is a Python command-line tool that runs entirely on your machine. There
are no installers and no package registries — you run it from a source checkout.

## Prerequisites

| Component | Minimum | Notes |
|---|---|---|
| Python | 3.10+ (verified on 3.12.10) | 64-bit recommended |
| `ffmpeg` | any recent build | must be on `PATH` |
| `faster-whisper` | 1.2.1 | the only pip dependency |

> **Windows pip note:** if bare `pip` is blocked by AppLocker or policy on your
> machine, always use `python -m pip`.

## Step 1 — Install ffmpeg

### Windows

- Download the **ffmpeg full build** from https://www.gyan.dev/ffmpeg/builds/
  (this project is verified against `ffmpeg 9.0-full_build-www.gyan.dev`).
- Extract it and add the `bin` folder to `PATH`.

### macOS

```bash
brew install ffmpeg
```

### Linux

```bash
# Debian / Ubuntu
sudo apt install ffmpeg

# Fedora
sudo dnf install ffmpeg
```

Verify with `ffmpeg -version`. Synora's `doctor` command confirms it for you.

## Step 2 — Clone and install the dependency

```powershell
git clone https://github.com/grim-vibe-black/synora
cd synora
python -m pip install faster-whisper
```

That is the entire install. There is no `requirements.txt` to resolve and no
build step — just the one package.

## Step 3 — First run

```powershell
python -m synora doctor
```

This confirms Python, ffmpeg, faster-whisper, and the output folder are all
ready.

The first real run (a `combine` or `captions` operation) downloads the Whisper
model from Hugging Face:

- `base.en` ~145 MB
- `small.en` ~460 MB (default)
- `medium.en` ~1.5 GB

This happens **once**. Every run afterwards is fully offline.

## Output location

Finished videos (and any kept `.srt` files) land in:

```
Desktop\Synora\
```

The folder is created automatically on the real Desktop — it works even when
your Desktop is redirected through OneDrive, and never depends on where you
launched the command. Override per-run with `-o, --output`.

## Verify

Run the test suite (stdlib only, no pytest needed):

```powershell
python -m unittest discover -s tests
```

All tests pass on Windows and Linux (the CI matrix covers Windows + Ubuntu on
Python 3.10 and 3.12).
