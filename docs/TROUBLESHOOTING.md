# Troubleshooting

The first place to look is `synora doctor` — it checks every part of the
environment and tells you exactly what is missing.

## `ffmpeg not found on PATH`

`doctor` fails the ffmpeg check, or every run errors with
`command failed ... could not run 'ffmpeg'`.

- Install ffmpeg (see [INSTALL.md](INSTALL.md#step-1--install-ffmpeg)).
- On Windows: put the `bin` folder on `PATH`, then **start a new terminal** —
  `PATH` changes don't apply to already-open shells.

## `faster-whisper is not installed`

The transcription step fails immediately.

```powershell
python -m pip install faster-whisper
```

If bare `pip` is blocked (AppLocker), use `python -m pip`.

## First run downloads forever / fails to download the model

The `small.en` model is ~460 MB from Hugging Face. The download happens once
on the first `combine` or `captions` run.

- Make sure you have a working internet connection for the first run only.
- Try a smaller model: `--model base.en` (~145 MB).
- If the Hugging Face download is blocked, run `faster-whisper`'s download
  separately (e.g. via `huggingface_hub`) on a machine that can reach it, then
  copy the cache.

## No captions appear in the output

The transcription produced no text. This is normal for:

- Videos with no speech (music, ambient noise, silence).
- Very short clips.
- Non-English speech — transcription is English-only (`language="en"`).

The run still succeeds and logs a warning:
`transcription produced no caption text; burning without subtitles`.

## Wrong output location

Output defaults to `Desktop\Synora\output.mp4`, resolved against the **real
Desktop** (OneDrive-aware). To control it:

```powershell
python -m synora captions sample.mp4 -o "C:\explicit\path\final.mp4"
```

## `subtitles=` filter errors / drive colon problems

The burn step runs inside a temp directory and references the SRT by its bare
filename so ffmpeg's filter parser never sees a drive colon
(`C:\...`). If you ever see a ffmpeg error mentioning `subtitles`, it usually
means a tool script bypassed the pipeline. Run through `python -m synora`
instead.

## Output is written but looks identical to the input

- `combine` with an MP3 shorter than the video only plays until the audio ends
  (`-shortest`) — check the narration length.
- `captions` on a video with no transcribable speech produces an exact copy.

## Terminal shows garbled characters

Synora reconfigures stdout/stderr/stdin to UTF-8 on startup. If you see mojibake
in the progress output, your terminal isn't using UTF-8. In Windows Terminal /
VS Code, set the encoding to UTF-8, or set `chcp 65001` first.

## Piped output has no spinner / no progress

That's by design. Progress steps only animate on an interactive terminal; when
piped they render as plain `[n/m] step ... ok (0.0s)` lines. `--quiet`
suppresses even those.

## The `-q` and `-v` flags conflict

They are mutually exclusive on purpose. Pick one.

## I still can't figure it out

Run the failing command again with `--verbose` — it prints the exact ffmpeg
commands and a full traceback:

```powershell
python -m synora combine sample.mp4 narration.mp3 --verbose
```

Include that output when reporting an issue.
