# Synora

> **A professional CLI agent that works with a video's audio: replace it, caption it, or remove it — all locally, free, offline.**

```
     MP4 🎬            MP4 🎬          MP4 🎬
       +          →      or       →      or
     MP3 🎙️
       ↓                        ↓            ↓
  ┌────────────┐      ┌────────────┐   ┌────────────┐
  │  SYNORA    │      │  SYNORA    │   │  SYNORA    │
  └────────────┘      └────────────┘   └────────────┘
       ↓                        ↓            ↓
  voiceover                captions     silent video
  + captions               only         (audio removed)
```

## The pitch

"Drop in a video (and optionally a voice recording). Get back the same video, same quality, with a new voiceover on it, synced captions burned in at the bottom — or just the captions, or the video with its audio removed. It runs completely locally — your audio never leaves your machine."

## Status — **BUILT AND WORKING** ✅ (v1.0.6)

Three operations, all tested end-to-end on real files:

| Operation | Input | Output |
|---|---|---|
| **combine** | MP4 + MP3 | Copy of the video with the MP3 as its audio **and** burned-in captions |
| **captions** | MP4 | Copy with burned-in captions transcribed from the video's own audio |
| **mute** | MP4 | Copy with the audio track removed (video stream lossless) |

`combine` and `captions` auto-generate *professional* subtitles — short ~2s chunks via word-level timestamps, broken on punctuation and natural pauses (max 6 words / 2.2s / 42 chars).

---

## Documentation

| Doc | Contents |
|---|---|
| [docs/CLI.md](docs/CLI.md) | Complete command reference: every command, option, example, and exit code |
| [docs/INSTALL.md](docs/INSTALL.md) | Prerequisites, ffmpeg setup, the one dependency, first run |
| [docs/USAGE.md](docs/USAGE.md) | Interactive menu walkthrough, recipes, output naming, privacy |
| [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) | Common problems and fixes, `--verbose` diagnosis |

---

## Example — input → output

A real **combine** run: give Synora a video and a voice recording, and get back the same video (unchanged quality) with the narration as its new audio and synced captions burned in.

**Input**

```
sample.mp4      (your original video, any length)
narration.mp3   (the voiceover you recorded)
```

**Command**

```powershell
python -m synora combine sample.mp4 narration.mp3 --keep-srt
```

**Output**

```
Desktop\Synora\output.mp4   ← sample.mp4 with narration audio + burned-in captions
Desktop\Synora\output.srt   ← the generated subtitles (kept because of --keep-srt)
```

**Generated subtitles**

```
1
00:00:00,160 --> 00:00:02,080
Welcome to the launch demo.

2
00:00:02,240 --> 00:00:04,000
Everything below runs on your machine.
```

**The single mux command behind `combine`**

```powershell
ffmpeg -i sample.mp4 -i narration.mp3 -map 0:v -map 1:a -c:v copy -c:a aac -shortest output.mp4
```

The video stream is **copied with zero re-encode**; only the narration is encoded to AAC (the standard audio codec in MP4).

---

## Screenshot — the interactive drag-and-drop menu

Running `synora` with no arguments drops you into a guided menu. You can drag & drop files from Explorer right onto the prompt — surrounding quotes are stripped automatically.

```
synora · MP4 + MP3 → video with burned-in captions

Choose an operation:
  1) Combine MP4 + MP3 and create captions
  2) Add captions only (use the video's own audio)
  3) Remove audio (mute the video)
  q) Quit

Choice: 1
Video (drag & drop or type path): C:\Users\mkaru\Videos\sample.mp4
Voiceover MP3 (drag & drop or type path): C:\Users\mkaru\Desktop\narration.mp3
Output file name (default: output.mp4 in C:\Users\mkaru\OneDrive\Desktop\Synora): 
Keep the .srt subtitle file? [y/N]: y

[1/6] mux sample.mp4 + narration.mp3 ......... ok (2.1s)
[2/6] extract speech audio (16 kHz wav) ...... ok (2.0s)
[3/6] transcribe with 'small.en' ............. ok (6.5s)
[4/6] build captions ......................... ok (0.0s)
[5/6] write subtitle file .................... ok (0.0s)
[6/6] burn captions into video ............... ok (2.1s)

✓ done in 12.7s · C:\Users\mkaru\OneDrive\Desktop\Synora\output.mp4  (132.9 KB, 2 captions)
    subtitles: C:\Users\mkaru\OneDrive\Desktop\Synora\output.srt
```

Real terminal screenshots belong in `docs/screenshots/` (see the project structure below); the transcript above shows the exact on-screen experience. On an interactive terminal each step gets a live spinner; under `--quiet` there is no progress output at all; `--verbose` shows ffmpeg commands and full tracebacks.

---

## Installing

Run from source — clone, install the one dependency, and go:

```powershell
git clone https://github.com/grim-vibe-black/synora
cd synora
python -m pip install faster-whisper
python -m synora
```

`ffmpeg` must also be on your PATH (see [Doctor](#doctor) to check).

---

## CLI usage

```
synora [COMMAND] [ARGS] [OPTIONS]
```

Run with no command to open the interactive menu. Supported commands: `combine`, `captions`, `mute`, `doctor`, `version`.

### Interactive (easiest)

Run with no arguments and pick an operation (see the screenshot above):

```powershell
synora
```

Each operation then asks for the file paths (drag & drop works — quotes are stripped automatically), the output name, and whether to keep the `.srt`. The menu returns after each run; `q` (or Ctrl-C) quits.

### Command reference

#### `combine`

Replace a video's audio with an MP3 voiceover, transcribe it, and burn synced captions into a copy of the video.

```
synora combine VIDEO AUDIO [OPTIONS]
synora run VIDEO AUDIO [OPTIONS]        # alias for combine
synora VIDEO AUDIO [OPTIONS]            # combine is the default command
```

| Argument | Description |
|---|---|
| `VIDEO` | Input video file (`.mp4`) — required |
| `AUDIO` | Input voiceover/audio file (`.mp3`) — required |

| Option | Description |
|---|---|
| `-o, --output PATH` | Output video path (default: `Desktop/Synora/output.mp4`) |
| `--model NAME` | Whisper model: `small.en` (default), `base.en` (faster), `medium.en` (more accurate) |
| `--keep-srt` | Also keep the generated `.srt` subtitle file alongside the video |

```powershell
synora combine sample.mp4 narration.mp3 --keep-srt
synora captions-demo.mp4 voice.mp3 -o build/captioned.mp4 --model base.en
```

#### `captions`

Add captions to a video using its own audio track — no MP3 needed.

```
synora captions VIDEO [OPTIONS]
```

| Argument | Description |
|---|---|
| `VIDEO` | Input video file (`.mp4`) — required |

Same options as `combine` (`-o/--output`, `--model`, `--keep-srt`).

```powershell
synora captions talk.mp4 --keep-srt
synora captions talk.mp4 -o Desktop\Synora\talk-captioned.mp4 --model medium.en
```

#### `mute`

Remove the audio track, copying the video stream lossless (no re-encode).

```
synora mute VIDEO [OPTIONS]
```

| Argument | Description |
|---|---|
| `VIDEO` | Input video file (`.mp4`) — required |

| Option | Description |
|---|---|
| `-o, --output PATH` | Output video path (default: `Desktop/Synora/output.mp4`) |

```powershell
synora mute raw.mp4 -o silent.mp4
```

#### `doctor`

Check the environment and report what is ready (and what is not). Exits `0` when all checks pass, `1` otherwise.

```powershell
synora doctor
[ok] python           3.12.10
[ok] ffmpeg           ffmpeg version 9.0-full_build-www.gyan.dev ...
[ok] faster-whisper   1.2.1
[ok] models           small.en
[ok] output dir       C:\Users\mkaru\OneDrive\Desktop\Synora (writable)
✓ all checks passed — ready:  synora video.mp4 audio.mp3
```

| Check | Verified |
|---|---|
| `python` | Running Python version |
| `ffmpeg` | On PATH and executable (`ffmpeg -version`) |
| `faster-whisper` | Installed and importable |
| `models` | Whisper models already cached locally (first run downloads on demand) |
| `output dir` | `Desktop/Synora/` created and writable |

#### `version`

Print the installed version and exit.

```powershell
synora version
synora 1.0.6
```

`synora --version` is equivalent.

### Global options

| Option | Description |
|---|---|
| `-v, --verbose` | Debug-level logging + full ffmpeg output (implies full tracebacks on error) |
| `-q, --quiet` | Suppress all progress output; errors only |
| `--version` | Print version and exit |

`-v` and `-q` are mutually exclusive and apply to every command. Without a TTY (piped output), spinners and ANSI colors are disabled automatically.

### Exit codes

| Code | Meaning |
|---|---|
| `0` | Success |
| `1` | Expected error (`SynoraError` — missing file, missing ffmpeg/faster-whisper, failed ffmpeg run) or unexpected error |
| `130` | Interrupted with Ctrl-C |

### Common errors

| Message | Cause / fix |
|---|---|
| `video file not found: <path>` | The `VIDEO` path does not exist — check the path |
| `audio file not found: <path>` | The `AUDIO` path does not exist — check the path |
| `ffmpeg not found on PATH...` | Install ffmpeg or add it to PATH, then run `synora doctor` |
| `faster-whisper is not installed...` | Run `python -m pip install faster-whisper` |
| `command failed (exit N): ffmpeg ...` | ffmpeg rejected the input/output — re-run with `--verbose` to see ffmpeg's full error output |

For any unexpected failure, re-run with `--verbose` for the full traceback.

---

## Architecture

```
 [Input files]                    [User]
 sample.mp4 ──────┐                  │
 narration.mp3 ───┤   `synora` (no args) ─ interactive menu (interactive.py)
                  ▼                  │ choice
      ┌─────────────────────────┐    │
      │     cli.py              │◄───┘
      │  subcommand dispatch    │
      └───────────┬─────────────┘
                  │
                  ▼
      ┌───────────────────────────┐
      │     pipeline.py           │  orchestrates stages in a
      │  ①  mux      (ffmpeg)     │  TemporaryDirectory that is
      │  ②  extract  (ffmpeg→wav) │  deleted after every run
      │  ③  transcribe            │
      │       (faster-whisper)    │
      │  ④  chunk captions        │
      │       (subtitles.py)      │
      │  ⑤  write .srt            │
      │  ⑥  burn     (ffmpeg+libass)│
      └───────────┬───────────────┘
                  │
                  ▼
   Desktop\Synora\output.mp4  (+ output.srt if --keep-srt)
```

**Modules**

| Module | Responsibility |
|---|---|
| `cli.py` | Subcommand parsing, dispatch, exit codes |
| `interactive.py` | No-args menu: pick an operation, guided drag-and-drop prompts |
| `pipeline.py` | combine / captions / mute + stage orchestration |
| `subtitles.py` | Word-timestamp chunking + `.srt` writing |
| `transcribe.py` | `faster-whisper` wrapper (CPU, int8, English) |
| `ffmpeg.py` | ffmpeg wrapper (mux / extract / burn / mute) |
| `ui.py` | Agent-style progress: stages, spinner, timing, summary |
| `log.py` | Logging + ANSI colors (auto-disabled when piped) |
| `errors.py` | `SynoraError` hierarchy |

## How it works (technical)

Each operation is one ffmpeg invocation per stage, orchestrated by `pipeline.py` inside a `TemporaryDirectory` that is deleted after every run:

- **combine:** `mux()` replaces the video's audio with the MP3 (`-map 0:v -map 1:a -c:v copy -c:a aac -shortest`), then the combined file is transcribed. The MP3 is encoded to AAC (standard in MP4); video is copied with zero re-encode.
- **captions:** the video's own audio is extracted to a 16 kHz mono WAV and transcribed — same caption pipeline as combine, no MP3 needed.
- **mute:** the video stream is copied lossless and the audio track is dropped (`-map 0:v -c:v copy -an`).

Both caption modes:
- **Transcribe** with `faster-whisper` on CPU (int8), forced English (`language="en"`), `word_timestamps=True`, default model `small.en`.
- **Chunk** words into short captions (max 6 words / 2.2s / 42 chars), breaking on punctuation and pauses.
- **Burn** via libass at **bottom center** (`subtitles=...:force_style='Alignment=2,MarginV=30,FontSize=18,FontName=Arial'`), re-encoding at `libx264 -crf 18` while copying the audio lossless.

### Gotchas handled in code (do not regress)

1. **Drive colon in `subtitles=`** breaks ffmpeg's filter parser → the SRT lives in the temp dir and is referenced by relative path with `cwd` set there.
2. **Relative `-o` vs `cwd`** — the burn step runs ffmpeg in the temp dir, so the output path is resolved to absolute first.
3. **Spaces in paths** (`OneDrive\Desktop`) → ffmpeg always gets argument lists, never shell strings.
4. **UTF-8 everywhere** — stdout/stderr/stdin are reconfigured to UTF-8; the `.srt` is written UTF-8 with BOM so libass reads it safely.
5. **ffmpeg chatter** is silenced with `-loglevel error` by default so it never pollutes the staged UI (`--verbose` → `info`).
6. **`python -m pip`**, never bare `pip` (AppLocker blocks it on this machine).
7. **Interactive prompts** strip drag & drop quotes and UTF-8 BOMs, and exit cleanly on drained stdin (`EOFError`).

---

## Offline & privacy — no cloud APIs

Synora is **local-first by design**:

- **Audio never leaves your machine.** Transcription runs on your CPU via `faster-whisper` (the same Whisper engine OpenAI uses), not through any API.
- **No account, no API key, no usage limits, no per-minute cost.** Everything is free and works offline after the one-time model download.
- **The only network traffic, ever:** the first run downloads the Whisper model (~460 MB for `small.en`) from Hugging Face. Every run after that is fully offline.
- **Cloud transcription APIs are intentionally never supported.** Your videos are private by construction — great for unreleased content, client work, or anything confidential.

---

## Environment (verified working)

| Component | Status |
|---|---|
| Python | 3.12.10 installed |
| pip | Works via `python -m pip` (bare `pip` is blocked by AppLocker) |
| ffmpeg | 9.0 full build (gyan.dev) — installed ✓ |
| faster-whisper | 1.2.1 installed ✓ |
| GPU | None — Whisper runs on CPU |
| OS | Windows (win32), paths under OneDrive\Desktop (spaces!) |

## One-time setup

```powershell
python -m pip install faster-whisper
```

First run downloads the model (~460 MB for `small.en`) from Hugging Face. One time only — every run after that is fully offline.

## Tests

```powershell
python -m unittest discover -s tests
```

## Project structure

```
├── .github/workflows/ci.yml  CI: tests on push & PR (win + ubuntu, 3.10 + 3.12)
├── docs/                     full docs
│   ├── index.md              docs hub
│   ├── CLI.md                complete command reference (commands, options, exit codes)
│   ├── INSTALL.md            prerequisites, ffmpeg, first run
│   ├── USAGE.md              interactive mode, recipes, output naming
│   ├── TROUBLESHOOTING.md    common problems & fixes
│   └── screenshots/          real terminal screenshots (drop here)
├── synora/
│   ├── __init__.py      version
│   ├── __main__.py      `python -m synora`
│   ├── cli.py           commands, dispatch, exit codes
│   ├── interactive.py   no-args menu: pick an operation, guided prompts
│   ├── pipeline.py      combine / captions / mute + stage orchestration
│   ├── subtitles.py     caption chunking + .srt writing
│   ├── transcribe.py    faster-whisper wrapper
│   ├── ffmpeg.py        ffmpeg wrapper (mux / extract / burn / mute)
│   ├── ui.py            agent-style progress: stages, spinner, timing, summary
│   ├── log.py           logging + ANSI colors (auto-disabled when piped)
│   └── errors.py        SynoraError hierarchy
├── tests/               stdlib unittest (chunking, SRT, dispatch, prompts)
├── LICENSE              MIT license
└── Desktop/Synora/      finished videos (and .srt) land here (auto-created)
```

## Version history

Versions follow `A.B.C`: `C` increments by 1 for every feature added or removed; `B` increments when `C` rolls over 9 → 0; `A` increments when `B` rolls over 9 → 0. Bug fixes do **not** bump the version.

- **v1.0.6** (current): output defaults to a `Desktop/Synora\` folder that is auto-created and OneDrive-aware (never depends on the launch directory). Full rebrand to **Synora**.
- **v1.0.5**: two new operations — `captions` (transcribe a video's own audio, no MP3) and `mute` (remove the audio track) — plus an interactive no-args menu that asks which operation to run. Docs trimmed to a single README for publishing.
- **v1.0.4**: professional CLI agent — package restructure, `run`/`doctor`/`version` subcommands, staged progress with spinner and timing, `--verbose`/`--quiet`, exit codes, tests, strict caption limits, relative-output burn fix; interactive double-click mode removed.
- **v1.0.3**: professional captioning — word-level timestamps + smart chunking into short synced captions.
- **v1.0.2**: output files default to `output files\`.
- **v1.0.1**: interactive double-click mode.
- **v1.0.0**: initial release — mux, transcribe, SRT, burn.

## License

MIT — see [LICENSE](LICENSE). Free to use, modify, and distribute, including commercially.

## Deferred

- LLM pass to "fix" subtitles (natural wording, filler words, punctuation) via local Ollama `llama3.2` — Phase 2.
- Soft-subtitle track (togglable subs) instead of burned-in.
- Batch mode — multiple video+audio pairs in one run.
- Word-level karaoke-style highlighting.
- Cloud transcription APIs — intentionally never; the design is local-first.
