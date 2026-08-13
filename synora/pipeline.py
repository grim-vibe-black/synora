"""Pipeline orchestration: one stage per step, temp dir cleaned every run.

Three operations:
  combine   MP4 + MP3 → replace audio, transcribe the MP3, burn captions.
  captions  MP4 only  → transcribe the video's own audio, burn captions.
  mute      MP4 only  → strip the audio track, no transcription.
"""

import logging
import os
import shutil
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path

from . import ffmpeg, subtitles, transcribe, ui

log = logging.getLogger("synora.pipeline")


def _desktop_dir():
    """The user's real Desktop folder, even under a OneDrive redirect.

    Reads the Windows shell-folder registry entry so the location works no
    matter where the CLI is launched from. Falls back to ~/Desktop.
    """
    if sys.platform == "win32":
        try:
            import winreg
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders",
            )
            value, _ = winreg.QueryValueEx(key, "Desktop")
            winreg.CloseKey(key)
            expanded = os.path.expandvars(value)
            if expanded and os.path.isdir(expanded):
                return Path(expanded)
        except OSError:
            pass
    return Path.home() / "Desktop"


DESKTOP_DIR = _desktop_dir()
OUTPUT_DIR = DESKTOP_DIR / "Synora"
DEFAULT_OUTPUT = OUTPUT_DIR / "output.mp4"


@dataclass
class Result:
    output: Path
    srt: Path | None
    captions: int
    detail: str


def _output(output):
    path = (Path(output).resolve() if output else DEFAULT_OUTPUT)
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def _keep_srt(srt, output):
    kept = output.with_suffix(".srt")
    shutil.copy2(srt, kept)
    return kept


def _caption_detail(count):
    return f"{count} {'caption' if count == 1 else 'captions'}"


def _transcribe(video, model, workdir, start, total):
    with ui.stage(start, total, "extract speech audio (16 kHz wav)"):
        wav = ffmpeg.extract_audio(video, workdir)
    with ui.stage(start + 1, total, f"transcribe with '{model}'"):
        segments = transcribe.transcribe(wav, model)
    with ui.stage(start + 2, total, "build captions"):
        captions = subtitles.build_captions(segments)
    with ui.stage(start + 3, total, "write subtitle file"):
        srt = subtitles.write_srt(captions, workdir / "subs.srt")
    if not captions:
        log.warning("transcription produced no caption text; burning without subtitles")
    return srt, captions


def combine(video, audio, output=None, model=transcribe.DEFAULT_MODEL, keep_srt=False):
    output = _output(output)
    with tempfile.TemporaryDirectory(prefix="synora_") as workdir:
        workdir = Path(workdir)
        with ui.stage(1, 6, f"mux {video.name} + {audio.name}"):
            combined = ffmpeg.mux(video, audio, workdir)
        srt, captions = _transcribe(combined, model, workdir, 2, 6)
        with ui.stage(6, 6, "burn captions into video"):
            ffmpeg.burn(combined, srt, output, workdir)
        kept = _keep_srt(srt, output) if keep_srt else None
    return Result(output, kept, len(captions), _caption_detail(len(captions)))


def captions(video, output=None, model=transcribe.DEFAULT_MODEL, keep_srt=False):
    output = _output(output)
    with tempfile.TemporaryDirectory(prefix="synora_") as workdir:
        workdir = Path(workdir)
        srt, caps = _transcribe(video, model, workdir, 1, 5)
        with ui.stage(5, 5, "burn captions into video"):
            ffmpeg.burn(video, srt, output, workdir)
        kept = _keep_srt(srt, output) if keep_srt else None
    return Result(output, kept, len(caps), _caption_detail(len(caps)))


def mute(video, output=None):
    output = _output(output)
    with ui.stage(1, 1, f"remove audio from {video.name}"):
        ffmpeg.mute(video, output)
    return Result(output, None, 0, "audio removed")


def execute(mode, video, audio=None, output=None, model=transcribe.DEFAULT_MODEL, keep_srt=False):
    """Validate ffmpeg, run the requested operation, and print the summary."""
    ffmpeg.require()
    start = time.perf_counter()
    if mode == "mute":
        result = mute(video, output=output)
    elif mode == "captions":
        result = captions(video, output=output, model=model, keep_srt=keep_srt)
    else:
        result = combine(video, audio, output=output, model=model, keep_srt=keep_srt)
    ui.summary(result, time.perf_counter() - start)
    return result


run = combine  # legacy alias
