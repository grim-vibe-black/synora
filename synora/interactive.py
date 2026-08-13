"""Interactive menu: pick an operation, get guided prompts, loop until quit."""

import logging
from pathlib import Path

from . import pipeline, ui
from .errors import SynoraError

log = logging.getLogger("synora.interactive")

MENU = [
    ("1", "Combine MP4 + MP3 and create captions", "combine"),
    ("2", "Add captions only (use the video's own audio)", "captions"),
    ("3", "Remove audio (mute the video)", "mute"),
]


def _prompt(text):
    try:
        value = input(text).strip()
    except EOFError:
        return None
    value = value.lstrip("\ufeff")
    if len(value) >= 2 and value[0] == '"' and value[-1] == '"':
        return value[1:-1]
    return value


def _pick_file(text):
    while True:
        raw = _prompt(text)
        if raw is None:
            return None
        path = Path(raw).resolve()
        if not path.is_file():
            print(f"not found: {path}")
            continue
        return path


def _pick_output():
    raw = _prompt(f"Output file name (default: {pipeline.DEFAULT_OUTPUT.name} in {pipeline.OUTPUT_DIR}): ")
    if raw is None:
        return None
    if not raw:
        return pipeline.DEFAULT_OUTPUT
    path = Path(raw)
    if not (path.is_absolute() or "\\" in raw or "/" in raw or ":" in raw):
        return pipeline.OUTPUT_DIR / path
    return path.resolve()


def _pick_keep_srt():
    raw = _prompt("Keep the .srt subtitle file too? (y/n): ")
    return raw is not None and raw.strip().lower() in ("y", "yes")


def run():
    while True:
        print()
        print("Choose an operation:")
        for key, label, _ in MENU:
            print(f"  {key}) {label}")
        print("  q) Quit")
        choice = _prompt("\nChoice: ")
        if choice is None:
            print()
            return 0
        choice = choice.strip().lower()
        if choice in ("q", "quit", "exit"):
            return 0
        mode = next((m for k, _, m in MENU if k == choice), None)
        if mode is None:
            print(f"invalid choice: {choice!r}")
            continue
        try:
            _run_once(mode)
        except SynoraError as exc:
            log.error("%s", exc)
        except KeyboardInterrupt:
            log.error("interrupted")
            return 130


def _run_once(mode):
    if mode == "combine":
        video = _pick_file("Video file (drag the .mp4 here and press Enter): ")
        if video is None:
            return
        audio = _pick_file("Audio file (drag the .mp3 here and press Enter): ")
        if audio is None:
            return
        output = _pick_output()
        if output is None:
            return
        keep = _pick_keep_srt()
        pipeline.execute("combine", video, audio, output=output, keep_srt=keep)
    elif mode == "captions":
        video = _pick_file("Video file (drag the .mp4 here and press Enter): ")
        if video is None:
            return
        output = _pick_output()
        if output is None:
            return
        keep = _pick_keep_srt()
        pipeline.execute("captions", video, output=output, keep_srt=keep)
    else:
        video = _pick_file("Video file (drag the .mp4 here and press Enter): ")
        if video is None:
            return
        output = _pick_output()
        if output is None:
            return
        pipeline.execute("mute", video, output=output)
