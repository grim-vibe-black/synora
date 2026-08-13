"""Agent-style terminal UI: staged progress, timing, and summaries."""

import sys
import threading
import time
from contextlib import contextmanager

from .log import GREEN, STEEL, WINE, color, use_color

_quiet = False
_stream = sys.stdout


def configure(quiet=False):
    global _quiet
    _quiet = quiet


def _write(text):
    _stream.write(text)
    _stream.flush()


def _tty():
    try:
        return _stream.isatty()
    except Exception:
        return False


def _elapsed(start):
    return f"{time.perf_counter() - start:.1f}s"


def header():
    if _quiet:
        return
    _write(f"{color(WINE, 'synora')} · MP4 + MP3 → video with burned-in captions\n\n")


def ok_mark():
    return color(GREEN, "✓") if use_color() else "[ok]"


def fail_mark():
    return color(WINE, "✗") if use_color() else "[FAIL]"


class _Spinner:
    FRAMES = "/-\\|"

    def __init__(self, text):
        self._text = text
        self._stop = threading.Event()
        self._thread = None

    def start(self):
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self):
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=0.5)

    def _run(self):
        i = 0
        while not self._stop.is_set():
            frame = self.FRAMES[i % len(self.FRAMES)]
            _write(f"\r{self._text} {color(STEEL, frame)}")
            i += 1
            time.sleep(0.1)


@contextmanager
def stage(index, total, label):
    """Render a pipeline step: spinner while it runs, 'ok (Ns)' when done."""
    if _quiet:
        yield
        return
    line = f"[{index}/{total}] {label}"
    start = time.perf_counter()
    tty = _tty()
    if not tty:
        _write(f"{line} ... ")
    spinner = _Spinner(line) if tty else None
    if spinner:
        spinner.start()
    try:
        yield
    except BaseException:
        if spinner:
            spinner.stop()
        _write(f"\r{line} ... {color(WINE, 'failed')} ({_elapsed(start)})\n")
        raise
    else:
        if spinner:
            spinner.stop()
            _write(f"\r{line} ... {color(GREEN, 'ok')} ({_elapsed(start)})\n")
        else:
            _write(f"{color(GREEN, 'ok')} ({_elapsed(start)})\n")


def _human_size(path):
    size = path.stat().st_size
    if size < 1024:
        return f"{size} B"
    if size < 1024 ** 2:
        return f"{size / 1024:.1f} KB"
    if size < 1024 ** 3:
        return f"{size / 1024 ** 2:.1f} MB"
    return f"{size / 1024 ** 3:.1f} GB"


def summary(result, elapsed):
    if _quiet:
        return
    size = _human_size(result.output)
    line = f"done in {elapsed:.1f}s · {result.output}  ({size}, {result.detail})"
    if result.srt:
        line += f"\n    subtitles: {result.srt}"
    _write(f"\n{color(GREEN, '✓')} {line}\n")
