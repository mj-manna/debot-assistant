"""Event bus — audio/commands emit; avatar listens."""

from __future__ import annotations

from collections import defaultdict
from typing import Any, Callable

Listener = Callable[..., None]


class RobotEventBus:
    """Lightweight pub/sub for decoupling voice pipeline from UI."""

    def __init__(self) -> None:
        self._listeners: dict[str, list[Listener]] = defaultdict(list)

    def on(self, event: str, callback: Listener) -> None:
        self._listeners[event].append(callback)

    def off(self, event: str, callback: Listener) -> None:
        if callback in self._listeners[event]:
            self._listeners[event].remove(callback)

    def emit(self, event: str, **payload: Any) -> None:
        for callback in list(self._listeners[event]):
            callback(**payload)
