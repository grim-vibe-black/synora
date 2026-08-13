"""Command-line interface: combine / captions / mute / doctor / version.

With no arguments, an interactive menu asks which operation to run.
"""

import argparse
import logging
import os
import sys
from pathlib import Path

from . import __version__, ffmpeg, interactive, pipeline, transcribe, ui
from .errors import SynoraError
from .log import configure as configure_logging

log = logging.getLogger("synora.cli")

COMMANDS = ("combine", "run", "captions", "mute", "doctor", "version")


def _add_common(parser, prog="synora"):
    parser.add_argument("--version", action="version", version=f"{prog} {__version__}")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("-v", "--verbose", action="store_true", help="debug-level output")
    group.add_argument("-q", "--quiet", action="store_true", help="suppress progress; errors only")
    return parser


def _caption_args(parser):
    parser.add_argument(
        "--model", choices=transcribe.SUPPORTED_MODELS, default=transcribe.DEFAULT_MODEL,
        help="whisper model (default: %(default)s)",
    )
    parser.add_argument("--keep-srt", action="store_true", help="also keep the generated .srt subtitle file")


def _combine_parser():
    parser = argparse.ArgumentParser(
        prog="synora",
        usage="synora [combine] VIDEO AUDIO [options]",
        description="Combine an MP4 and an MP3, transcribe the audio locally, and burn "
                    "synced English captions into a copy of the video.",
    )
    _add_common(parser)
    parser.add_argument("video", help="input video file (.mp4)")
    parser.add_argument("audio", help="input audio/voiceover file (.mp3)")
    parser.add_argument("-o", "--output", help="output video path (default: 'Desktop/Synora/output.mp4')")
    _caption_args(parser)
    return parser


def _captions_parser():
    parser = argparse.ArgumentParser(
        prog="synora captions",
        usage="synora captions VIDEO [options]",
        description="Add captions to a video using its own audio track (no MP3 needed).",
    )
    _add_common(parser, prog="synora captions")
    parser.add_argument("video", help="input video file (.mp4)")
    parser.add_argument("-o", "--output", help="output video path (default: 'Desktop/Synora/output.mp4')")
    _caption_args(parser)
    return parser


def _mute_parser():
    parser = argparse.ArgumentParser(
        prog="synora mute",
        usage="synora mute VIDEO [options]",
        description="Remove the audio track from a video (mute), keeping the video stream lossless.",
    )
    _add_common(parser, prog="synora mute")
    parser.add_argument("video", help="input video file (.mp4)")
    parser.add_argument("-o", "--output", help="output video path (default: 'Desktop/Synora/output.mp4')")
    return parser


def _doctor_parser():
    parser = argparse.ArgumentParser(
        prog="synora doctor",
        description="Check that the environment is ready to run.",
    )
    _add_common(parser, prog="synora doctor")
    return parser


def _version_parser():
    parser = argparse.ArgumentParser(
        prog="synora version",
        description="Show the installed version.",
    )
    _add_common(parser, prog="synora version")
    return parser


def _parser_for(command):
    if command == "combine":
        return _combine_parser()
    if command == "captions":
        return _captions_parser()
    if command == "mute":
        return _mute_parser()
    if command == "doctor":
        return _doctor_parser()
    return _version_parser()


def _split_command(argv):
    if argv and argv[0] in COMMANDS:
        return argv[0], argv[1:]
    return "combine", argv


def _configure(args):
    configure_logging(args.verbose, args.quiet)
    ffmpeg.configure(args.verbose)
    ui.configure(args.quiet)


def main(argv=None):
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass

    raw = list(sys.argv[1:] if argv is None else argv)

    if not raw:
        _configure(ArgStub(verbose=False, quiet=False))
        ui.header()
        return interactive.run()

    command, rest = _split_command(raw)
    if command == "run":
        command = "combine"

    parser = _parser_for(command)
    args = parser.parse_args(rest)
    _configure(args)

    if command in ("combine", "captions", "mute", "doctor"):
        ui.header()

    try:
        if command == "combine":
            return _cmd_combine(args)
        if command == "captions":
            return _cmd_captions(args)
        if command == "mute":
            return _cmd_mute(args)
        if command == "doctor":
            return _cmd_doctor(args)
        return _cmd_version(args)
    except SynoraError as exc:
        log.error("%s", exc)
        return 1
    except KeyboardInterrupt:
        log.error("interrupted")
        return 130
    except Exception as exc:
        if args.verbose:
            log.exception("unexpected error: %s", exc)
        else:
            log.error("unexpected error: %s (re-run with --verbose for the full traceback)", exc)
        return 1


class ArgStub:
    __slots__ = ("verbose", "quiet")

    def __init__(self, verbose, quiet):
        self.verbose = verbose
        self.quiet = quiet


def _cmd_version(args):
    print(f"synora {__version__}")
    return 0


def _cmd_combine(args):
    video = Path(args.video).resolve()
    audio = Path(args.audio).resolve()
    if not video.is_file():
        raise SynoraError(f"video file not found: {video}")
    if not audio.is_file():
        raise SynoraError(f"audio file not found: {audio}")
    pipeline.execute("combine", video, audio, output=args.output, model=args.model, keep_srt=args.keep_srt)
    return 0


def _cmd_captions(args):
    video = Path(args.video).resolve()
    if not video.is_file():
        raise SynoraError(f"video file not found: {video}")
    pipeline.execute("captions", video, output=args.output, model=args.model, keep_srt=args.keep_srt)
    return 0


def _cmd_mute(args):
    video = Path(args.video).resolve()
    if not video.is_file():
        raise SynoraError(f"video file not found: {video}")
    pipeline.execute("mute", video, output=args.output)
    return 0


def _cmd_doctor(args):
    import platform

    checks = []

    checks.append(("python", platform.python_version(), True))

    try:
        ffmpeg.require()
        checks.append(("ffmpeg", ffmpeg.version(), True))
    except SynoraError as exc:
        checks.append(("ffmpeg", str(exc), False))

    try:
        import faster_whisper
        checks.append(("faster-whisper", getattr(faster_whisper, "__version__", "installed"), True))
    except ImportError:
        checks.append(("faster-whisper", "MISSING — install: python -m pip install faster-whisper", False))

    cached = transcribe.cached_models()
    label = ", ".join(cached) if cached else "none (first run downloads)"
    checks.append(("models", label, True))

    out = pipeline.OUTPUT_DIR
    try:
        out.mkdir(parents=True, exist_ok=True)
        writable = os.access(out, os.W_OK)
    except OSError:
        writable = False
    checks.append(("output dir", f"{out} ({'writable' if writable else 'NOT writable'})", writable))

    passed = True
    for name, detail, good in checks:
        mark = ui.ok_mark() if good else ui.fail_mark()
        print(f"{mark} {name:<16} {detail}")
        passed = passed and good

    print()
    if passed:
        print(f"{ui.ok_mark()} all checks passed — ready:  python -m synora video.mp4 audio.mp3")
        return 0
    print(f"{ui.fail_mark()} fix the issues above, then re-run  synora doctor")
    return 1
