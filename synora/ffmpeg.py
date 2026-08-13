"""Thin wrapper around the ffmpeg CLI (mux, extract, burn)."""

import logging
import shutil
import subprocess
from pathlib import Path

from .errors import FFmpegError
from .subtitles import SUBTITLE_STYLE

log = logging.getLogger("synora.ffmpeg")

FFMPEG = "ffmpeg"
_log_level = "error"


def configure(verbose=False):
    """Silence ffmpeg chatter by default; show it under --verbose."""
    global _log_level
    _log_level = "info" if verbose else "error"


def require():
    if shutil.which(FFMPEG) is None:
        raise FFmpegError("ffmpeg not found on PATH. Install it or add it to PATH.")


def version():
    try:
        result = subprocess.run([FFMPEG, "-version"], capture_output=True, text=True)
    except OSError:
        return "unknown"
    if result.returncode != 0 or not result.stdout:
        return "unknown"
    return result.stdout.splitlines()[0]


def run(cmd, cwd=None):
    log.debug("running: %s", " ".join(cmd))
    try:
        result = subprocess.run(cmd, cwd=cwd)
    except OSError as exc:
        raise FFmpegError(f"could not run '{cmd[0]}': {exc}") from None
    if result.returncode != 0:
        raise FFmpegError(f"command failed (exit {result.returncode}): {' '.join(cmd)}")
    return result


def mux(video, audio, workdir):
    combined = Path(workdir) / "combined.mp4"
    run([
        FFMPEG, "-y",
        "-loglevel", _log_level,
        "-i", str(video),
        "-i", str(audio),
        "-map", "0:v",
        "-map", "1:a",
        "-c:v", "copy",
        "-c:a", "aac",
        "-shortest",
        str(combined),
    ])
    return combined


def extract_audio(combined, workdir):
    wav = Path(workdir) / "audio.wav"
    run([
        FFMPEG, "-y",
        "-loglevel", _log_level,
        "-i", str(combined),
        "-vn",
        "-ac", "1",
        "-ar", "16000",
        "-c:a", "pcm_s16le",
        str(wav),
    ])
    return wav


def burn(combined, srt, output, workdir):
    # Run with cwd=workdir and a relative SRT name so the 'subtitles=' filter
    # never receives a drive colon (C:\...), which breaks ffmpeg's filter parser.
    srt_name = Path(srt).name
    vf = f"subtitles={srt_name}:force_style='{SUBTITLE_STYLE}'"
    run(
        [
            FFMPEG, "-y",
            "-loglevel", _log_level,
            "-i", str(combined),
            "-vf", vf,
            "-c:a", "copy",
            "-c:v", "libx264",
            "-crf", "18",
            "-preset", "medium",
            str(output),
        ],
        cwd=workdir,
    )
    return Path(output)


def mute(video, output):
    """Remove the audio track entirely; the video stream is copied lossless."""
    run(
        [
            FFMPEG, "-y",
            "-loglevel", _log_level,
            "-i", str(video),
            "-map", "0:v",
            "-c:v", "copy",
            "-an",
            str(output),
        ]
    )
    return Path(output)
