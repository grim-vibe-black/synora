"""Logging setup and terminal color helpers."""

import logging
import os
import sys

WINE = (196, 48, 60)
STEEL = (120, 160, 210)
GREEN = (60, 180, 90)
AMBER = (220, 180, 40)
GREY = (150, 150, 150)

_LEVEL_COLORS = {
    "DEBUG": GREY,
    "INFO": (230, 230, 230),
    "WARNING": AMBER,
    "ERROR": WINE,
    "CRITICAL": WINE,
}


def _supports_color(stream):
    if os.environ.get("NO_COLOR"):
        return False
    if os.environ.get("TERM") == "dumb":
        return False
    try:
        return stream.isatty()
    except Exception:
        return False


def use_color():
    """True when ANSI color codes are safe on stdout."""
    return _supports_color(sys.stdout)


def _ansi(rgb, text):
    return f"\033[38;2;{rgb[0]};{rgb[1]};{rgb[2]}m{text}\033[0m"


def color(rgb, text):
    """Color text when the terminal supports it, otherwise return it unchanged."""
    return _ansi(rgb, text) if use_color() else text


class _ColorFormatter(logging.Formatter):
    def __init__(self, fmt, colored):
        super().__init__(fmt)
        self._colored = colored

    def format(self, record):
        message = super().format(record)
        if not self._colored:
            return message
        prefix, sep, rest = message.partition(" ")
        rgb = _LEVEL_COLORS.get(record.levelname)
        if rgb and sep:
            return f"{_ansi(rgb, prefix)} {rest}"
        return message


class _AtOrBelowInfo(logging.Filter):
    def filter(self, record):
        return record.levelno <= logging.INFO


def configure(verbose=False, quiet=False):
    """Set up the 'synora' logger: INFO+ on stdout, WARNING+ on stderr."""
    logger = logging.getLogger("synora")
    logger.setLevel(logging.DEBUG)
    logger.propagate = False
    logger.handlers.clear()

    fmt = "%(levelname)s %(message)s"

    stdout = logging.StreamHandler(sys.stdout)
    stdout.setLevel(logging.DEBUG if verbose else (logging.ERROR if quiet else logging.INFO))
    stdout.addFilter(_AtOrBelowInfo())
    stdout.setFormatter(_ColorFormatter(fmt, _supports_color(sys.stdout)))

    stderr = logging.StreamHandler(sys.stderr)
    stderr.setLevel(logging.WARNING)
    stderr.setFormatter(_ColorFormatter(fmt, _supports_color(sys.stderr)))

    logger.addHandler(stdout)
    logger.addHandler(stderr)
    return logger
