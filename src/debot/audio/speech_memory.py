"""Avoid speaking the exact same sentence twice in a row."""

from __future__ import annotations


class SpeechMemory:
    def __init__(self) -> None:
        self._last: str | None = None

    def should_speak(self, text: str) -> bool:
        t = text.strip()
        if not t:
            return False
        return t != self._last

    def remember(self, text: str) -> None:
        self._last = text.strip() or None

    def clear(self) -> None:
        self._last = None


_global_memory = SpeechMemory()


def get_speech_memory() -> SpeechMemory:
    return _global_memory
