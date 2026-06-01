"""Bangla text-to-speech via Microsoft Edge neural voices."""

from __future__ import annotations

import asyncio
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

DEFAULT_VOICE = "bn-BD-NabanitaNeural"


async def synthesize_to_file(
    text: str,
    output_path: Path,
    *,
    voice: str = DEFAULT_VOICE,
) -> None:
    import edge_tts

    output_path.parent.mkdir(parents=True, exist_ok=True)
    communicate = edge_tts.Communicate(text, voice=voice)
    await communicate.save(str(output_path))


def synthesize_to_file_sync(
    text: str,
    output_path: Path,
    *,
    voice: str = DEFAULT_VOICE,
) -> None:
    asyncio.run(synthesize_to_file(text, output_path, voice=voice))


def is_tts_available() -> bool:
    try:
        import edge_tts  # noqa: F401

        return True
    except ImportError:
        return False
