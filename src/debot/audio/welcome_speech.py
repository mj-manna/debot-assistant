"""Speak the Bangla welcome message on startup."""

from __future__ import annotations

import logging
from pathlib import Path

from debot.audio.speak_text import speak_text
from debot.locale.bn_catalog import get_catalog
from debot.ui.avatar.events import RobotEventBus

logger = logging.getLogger(__name__)


def speak_welcome(
    bus: RobotEventBus,
    *,
    cache_dir: Path,
) -> None:
    """Pick a welcome variant from locale/bn/system.json."""
    text = get_catalog().pick_system("welcome")
    logger.info("Playing Bangla welcome")
    speak_text(bus, text, cache_dir=cache_dir, force=True)
