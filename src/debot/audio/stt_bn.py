"""Bangla speech-to-text using OpenAI Whisper."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

_model: Any = None
_model_name: str | None = None


def is_stt_available() -> bool:
    try:
        import whisper  # noqa: F401

        return True
    except ImportError:
        return False


def load_model(name: str = "base") -> Any:
    global _model, _model_name
    if _model is not None and _model_name == name:
        return _model
    import whisper

    logger.info("Loading Whisper model %r (first run may download)…", name)
    _model = whisper.load_model(name)
    _model_name = name
    return _model


def transcribe_bn(
    audio_path: Path,
    *,
    model_name: str = "base",
) -> str:
    """Transcribe audio file; forces Bengali language."""
    model = load_model(model_name)
    result = model.transcribe(
        str(audio_path),
        language="bn",
        fp16=False,
    )
    text = (result.get("text") or "").strip()
    logger.info("STT result: %s", text)
    return text
