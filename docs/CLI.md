# Synora — CLI reference

This is the authoritative reference for the `synora` command. It is generated
from the actual argparse definitions in `synora/cli.py`; run any command with
`--help` to see the same text live.

## Invocation

```powershell
python -m synora [COMMAND] [ARGS] [OPTIONS]
```

On a system where `synora` is on `PATH`, `python -m synora` can be shortened to
`synora`. Both forms are equivalent; all examples below use `python -m synora`.

## Commands

| Command | Purpose | Synopsis |
|---|---|---|
| `combine` (default) | MP4 + MP3 → video with new voiceover + burned-in captions | `synora [combine] VIDEO AUDIO [options]` |
| `captions` | MP4 → video with burned-in captions from its own audio | `synora captions VIDEO [options]` |
| `mute` | MP4 → silent video, audio track removed | `synora mute VIDEO [options]` |
| `doctor` | Verify the environment is ready to run | `synora doctor` |
| `version` | Print the installed version | `synora version` |
| `run` | Alias for `combine` | `synora run VIDEO AUDIO [options]` |

Running `synora` with **no arguments** launches the interactive menu instead
(see [USAGE.md](USAGE.md#interactive-mode)).

## Global options

Available on every command:

| Option | Description |
|---|---|
| `-h, --help` | Show the help message and exit |
| `--version` | Show `synora <version>` and exit |
| `-v, --verbose` | Debug-level logging, full ffmpeg output, full tracebacks |
| `-q, --quiet` | Suppress all progress output; errors only |

`-v` and `-q` are mutually exclusive.

## Common options

`-o, --output` and (for caption commands) `--model` / `--keep-srt` behave
identically across the commands that accept them.

### `-o, --output PATH`

Output video path.

- If omitted, defaults to `Desktop\Synora\output.mp4` — the real Desktop
  folder (OneDrive-aware) is located, and the `Synora` folder is created
  automatically.
- Relative paths resolve against the current working directory.
- Existing files are overwritten (`-y`).

### `--model {base.en,small.en,medium.en}`

Whisper model used for transcription (combine / captions only).

| Model | Speed | Accuracy | One-time download |
|---|---|---|---|
| `base.en` | fastest | good | ~145 MB |
| `small.en` (default) | balanced | better | ~460 MB |
| `medium.en` | slowest | best | ~1.5 GB |

Models are downloaded once from Hugging Face on first use, then cached locally.
Every run after the first is fully offline.

### `--keep-srt`

Keep the generated `.srt` subtitle file alongside the output video. Without it,
the SRT is temporary and deleted when the run finishes.

## Command details

### `combine`

```text
usage: synora [combine] VIDEO AUDIO [options]

Combine an MP4 and an MP3, transcribe the audio locally, and burn synced
English captions into a copy of the video.

positional arguments:
  video                 input video file (.mp4)
  audio                 input audio/voiceover file (.mp3)

options:
  -h, --help            show this help message and exit
  --version             show program's version number and exit
  -v, --verbose         debug-level output
  -q, --quiet           suppress progress; errors only
  -o OUTPUT, --output OUTPUT
                        output video path (default: 'Desktop/Synora/output.mp4')
  --model {base.en,small.en,medium.en}
                        whisper model (default: small.en)
  --keep-srt            also keep the generated .srt subtitle file
```

What happens:

1. Mux — the MP3 replaces the video's audio (`-map 0:v -map 1:a -c:v copy -c:a aac -shortest`). Video stream copied with zero re-encode.
2. Extract — the combined audio is converted to a 16 kHz mono WAV for the speech model.
3. Transcribe — `faster-whisper` on CPU (int8, English, word-level timestamps).
4. Build captions — words chunked into short readable blocks (max 6 words / 2.2 s / 42 chars), broken on punctuation and pauses.
5. Write SRT — UTF-8 with BOM.
6. Burn — libass hard-subtitles at bottom center (`Alignment=2,MarginV=30,FontSize=18,FontName=Arial`), re-encoded `libx264 -crf 18`, audio copied lossless.

`combine` is the default, so the word is optional. `run` is an accepted alias.

### `captions`

```text
usage: synora captions VIDEO [options]

Add captions to a video using its own audio track (no MP3 needed).

positional arguments:
  video                 input video file (.mp4)

options:
  -h, --help            show this help message and exit
  --version             show program's version number and exit
  -v, --verbose         debug-level output
  -q, --quiet           suppress progress; errors only
  -o OUTPUT, --output OUTPUT
                        output video path (default: 'Desktop/Synora/output.mp4')
  --model {base.en,small.en,medium.en}
                        whisper model (default: small.en)
  --keep-srt            also keep the generated .srt subtitle file
```

Same caption pipeline as `combine`, skipping the mux step: the video's own
audio is transcribed and the captions are burned into a copy.

### `mute`

```text
usage: synora mute VIDEO [options]

Remove the audio track from a video (mute), keeping the video stream lossless.

positional arguments:
  video                 input video file (.mp4)

options:
  -h, --help            show this help message and exit
  --version             show program's version number and exit
  -v, --verbose         debug-level output
  -q, --quiet           suppress progress; errors only
  -o OUTPUT, --output OUTPUT
                        output video path (default: 'Desktop/Synora/output.mp4')
```

Runs a single ffmpeg invocation (`-map 0:v -c:v copy -an`): the video stream
is copied lossless and the audio track is dropped. No transcription, no model
download.

### `doctor`

```text
usage: synora doctor [-h] [--version] [-v | -q]

Check that the environment is ready to run.
```

Checks, in order:

1. Python version
2. `ffmpeg` on PATH and its version
3. `faster-whisper` installed
4. Whisper models already cached
5. Output directory (`Desktop\Synora`) exists and is writable

Exits `0` when all checks pass, `1` otherwise.

### `version`

```text
usage: synora version [-h] [--version] [-v | -q]

Show the installed version.
```

## Examples

```powershell
# Interactive menu
python -m synora

# Combine: default model, default output, keep the SRT
python -m synora combine sample.mp4 narration.mp3 --keep-srt

# combine is the default command
python -m synora sample.mp4 narration.mp3

# Faster but less accurate transcription
python -m synora captions sample.mp4 --model base.en

# Most accurate transcription, custom output name
python -m synora combine sample.mp4 narration.mp3 --model medium.en -o "C:\out\final.mp4"

# No transcription at all — just drop the audio
python -m synora mute sample.mp4

# Environment check
python -m synora doctor
```

## Exit codes

| Code | Meaning |
|---|---|
| `0` | Success |
| `1` | An expected Synora failure (missing file, ffmpeg error, missing dependency) or an unexpected error |
| `130` | Interrupted (Ctrl-C / KeyboardInterrupt) |

## Notes on behavior

- **UTF-8 everywhere** — stdout/stderr/stdin are reconfigured to UTF-8; paths
  with spaces, accented characters, or emoji work.
- **Drag & drop friendly** — interactive prompts strip surrounding quotes and
  UTF-8 BOMs automatically.
- **Temp files** — every run uses a fresh temp directory that is deleted when
  the run finishes, even on failure.
- **ffmpeg is silenced** by default (`-loglevel error`); add `-v` to see the
  exact ffmpeg commands.
- **Language** — transcription is English-only (`language="en"`).
