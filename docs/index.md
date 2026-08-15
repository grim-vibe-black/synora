# Synora documentation

Synora is a local CLI agent that works with a video's audio: replace it,
caption it, or remove it — all on your machine, free and offline.

## Getting started

- **[INSTALL.md](INSTALL.md)** — prerequisites, ffmpeg, the one dependency, first run
- **[USAGE.md](USAGE.md)** — interactive menu, command-line recipes, output naming

## Reference

- **[CLI.md](CLI.md)** — the complete command reference: every command, flag, example, and exit code
- **[TROUBLESHOOTING.md](TROUBLESHOOTING.md)** — common problems and fixes

## Quick overview

| Command | What it does |
|---|---|
| `synora combine VIDEO AUDIO` | Replace the audio with your MP3 **and** burn synced captions |
| `synora captions VIDEO` | Burn captions transcribed from the video's own audio |
| `synora mute VIDEO` | Remove the audio track (video stream lossless) |
| `synora doctor` | Check that the environment is ready |
| `synora version` | Print the installed version |

Run `synora` with no arguments for the interactive menu.

> Privacy: transcription runs on your CPU via `faster-whisper`. The only
> network access is a one-time Whisper model download (~460 MB for the default
> `small.en`); every run after that is fully offline.
