"""Exception hierarchy for Synora."""


class SynoraError(Exception):
    """Base class for every expected Synora failure."""


class FFmpegError(SynoraError):
    """An ffmpeg invocation failed or ffmpeg is missing."""


class TranscriptionError(SynoraError):
    """Speech-to-text could not run (e.g. faster-whisper is not installed)."""
