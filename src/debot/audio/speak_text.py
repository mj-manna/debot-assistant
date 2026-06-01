"""Speak arbitrary Bangla text (cached MP3)."""

from __future__ import annotations

import hashlib
import logging
from pathlib import Path

from debot.audio.player import play_file
from debot.audio.speech_memory import get_speech_memory
from debot.audio.tts_bn import is_tts_available, synthesize_to_file_sync
from debot.ui.avatar.events import RobotEventBus

logger = logging.getLogger(__name__)


def _cache_path(cache_dir: Path, text: str) -> Path:
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]
    return cache_dir / f"tts_{digest}.mp3"


def speak_text(
    bus: RobotEventBus,
    text: str,
    *,
    cache_dir: Path,
    force: bool = False,
) -> bool:
    """
    Synthesize if needed, play audio, sync avatar speak animation.
    Returns False if skipped (duplicate of last spoken line).
    """
    text = text.strip()
    if not text:
        return False
    if not is_tts_available():
        logger.warning("TTS not available. pip install -r requirements/voice.txt")
        return False

    memory = get_speech_memory()
    if not force and not memory.should_speak(text):
        logger.debug("Skip duplicate speech: %s", text[:50])
        return False

    cache_dir.mkdir(parents=True, exist_ok=True)
    path = _cache_path(cache_dir, text)
    try:
        if not path.is_file():
            synthesize_to_file_sync(text, path)
        bus.emit("speak_start")
        play_file(path)
        memory.remember(text)
        return True
    except Exception:
        logger.exception("speak_text failed: %s", text[:40])
        return False
    finally:
        bus.emit("speak_end")
