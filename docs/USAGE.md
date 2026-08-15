# Using Synora

This guide covers the two ways to drive Synora: the interactive menu and the
command line. For the full option reference, see [CLI.md](CLI.md).

## Interactive mode

Run with no arguments to get the guided menu:

```powershell
python -m synora
```

```
Choose an operation:
  1) Combine MP4 + MP3 and create captions
  2) Add captions only (use the video's own audio)
  3) Remove audio (mute the video)
  q) Quit

Choice: 1
```

Each operation then prompts for:

1. The input file(s) — **drag & drop works**. Drop a file from Explorer onto
   the prompt and press Enter; surrounding quotes are stripped automatically.
2. The output file name — press Enter to accept the default
   (`Desktop\Synora\output.mp4`). A bare name like `final.mp4` is placed in
   the default output folder; a path is used as given.
3. Whether to keep the `.srt` subtitle file (`y`/`n`).

The menu returns after each run so you can chain several jobs in one session.
`q` quits; Ctrl-C also quits cleanly.

A real session looks like this:

```
[1/6] mux sample.mp4 + narration.mp3 ......... ok (2.1s)
[2/6] extract speech audio (16 kHz wav) ...... ok (2.0s)
[3/6] transcribe with 'small.en' ............. ok (6.5s)
[4/6] build captions ......................... ok (0.0s)
[5/6] write subtitle file .................... ok (0.0s)
[6/6] burn captions into video ............... ok (2.1s)

✓ done in 12.7s · C:\Users\...\Desktop\Synora\output.mp4  (132.9 KB, 2 captions)
```

On an interactive terminal each step shows a live spinner; when output is
piped, steps are printed as plain lines instead. `--quiet` hides everything
except errors, `--verbose` reveals the ffmpeg commands and timings.

## Command line

All three operations can be run non-interactively:

```powershell
# Voiceover + captions: MP4 with an MP3 as its new audio
python -m synora combine sample.mp4 narration.mp3 --keep-srt

# Captions from the video's own audio
python -m synora captions sample.mp4

# Silent video (audio removed, video lossless)
python -m synora mute sample.mp4
```

`combine` is the default command, so the word is optional:

```powershell
python -m synora sample.mp4 narration.mp3 --keep-srt
```

### Output naming

Default output is `Desktop\Synora\output.mp4`, created automatically. Give a
custom name or path with `-o`:

```powershell
python -m synora captions sample.mp4 -o "D:\captions\final.mp4"
```

A bare filename (`-o final.mp4`) goes to the default output folder; any path
with separators or a drive letter is used as-is.

### Choosing a transcription model

```powershell
python -m synora combine sample.mp4 narration.mp3 --model base.en     # fastest
python -m synora combine sample.mp4 narration.mp3                     # small.en (default)
python -m synora combine sample.mp4 narration.mp3 --model medium.en   # most accurate
```

The model affects only speed and accuracy, never the output format. `mute`
never needs a model.

### Keeping subtitles

Captions are burned into the video. With `--keep-srt`, the same subtitles are
also saved as `output.srt` next to the video (UTF-8, BOM, standard SRT
format):

```powershell
python -m synora combine sample.mp4 narration.mp3 --keep-srt
```

### Checking the environment

```powershell
python -m synora doctor
```

Prints the status of Python, ffmpeg, faster-whisper, cached models, and the
output folder, and exits nonzero if anything is broken.

## Recipe: a narrated explainer video

1. Record your narration as an MP3.
2. Run:

   ```powershell
   python -m synora combine script.mp4 narration.mp3 --keep-srt
   ```

3. The output is your video, unchanged in quality, with your narration as its
   audio and synced captions burned in at the bottom.
4. Edit the `.srt` if you want to adjust wording, then re-burn with any
   SRT-burning tool (or re-run Synora).

## Privacy

Everything runs locally. Your audio is processed by Whisper on your own CPU;
it never leaves your machine, and no account or API key is involved. The only
network access in the tool's lifetime is the one-time model download.
