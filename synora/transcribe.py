"""Local speech-to-text via faster-whisper (CPU only)."""

import logging
from pathlib import Path

from .errors import TranscriptionError

log = logging.getLogger("synora.transcribe")

SUPPORTED_MODELS = ("base.en", "small.en", "medium.en")
DEFAULT_MODEL = "small.en"


def transcribe(wav, model_name):
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        raise TranscriptionError(
            "faster-whisper is not installed. Run: python -m pip install faster-whisper"
        ) from None
    log.debug("loading model '%s' (first run downloads it)", model_name)
    model = WhisperModel(model_name, device="cpu", compute_type="int8")
    log.debug("transcribing %s", wav)
    segments, _info = model.transcribe(
        str(wav), language="en", beam_size=5, word_timestamps=True
    )
    return list(segments)


def cached_models():
    """Names of faster-whisper models already downloaded to the HF cache."""
    cache = Path.home() / ".cache" / "huggingface" / "hub"
    if not cache.is_dir():
        return []
    return [
        model
        for model in SUPPORTED_MODELS
        if (cache / f"models--Systran--faster-whisper-{model}").is_dir()
    ]
