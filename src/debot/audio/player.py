"""Play audio files without blocking the UI thread."""

from __future__ import annotations

import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def play_file(path: Path) -> None:
    """Play an audio file to completion (call from a background thread)."""
    try:
        import pygame
    except ImportError as exc:
        raise RuntimeError(
            "pygame is required for playback. Install: pip install -r requirements/voice.txt"
        ) from exc

    if not path.is_file():
        raise FileNotFoundError(path)

    pygame.mixer.init()
    try:
        pygame.mixer.music.load(str(path))
        pygame.mixer.music.play()
        clock = pygame.time.Clock()
        while pygame.mixer.music.get_busy():
            clock.tick(10)
    finally:
        pygame.mixer.quit()
