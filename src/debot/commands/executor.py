"""Run parsed commands via the event bus (avatar + future robot)."""

from __future__ import annotations

import logging
import threading
import time

from debot.locale.bn_catalog import BanglaCommand
from debot.ui.avatar.events import RobotEventBus

logger = logging.getLogger(__name__)

_MOVE_DURATION_SEC = 3.5


class CommandExecutor:
    def __init__(self, bus: RobotEventBus) -> None:
        self._bus = bus

    def execute(self, cmd: BanglaCommand) -> None:
        action = cmd.action
        logger.info("Executing action: %s", action)

        if action in ("forward", "back", "left", "right"):
            self._move(action)
        elif action == "stop":
            self._bus.emit("move_end")
            self._bus.emit("idle")
        elif action in ("listen_prompt", "greet"):
            self._bus.emit("idle")
        else:
            logger.warning("Unknown action: %s", action)

    def _move(self, direction: str) -> None:
        def run() -> None:
            self._bus.emit("move_start", direction=direction)
            time.sleep(_MOVE_DURATION_SEC)
            self._bus.emit("move_end")

        threading.Thread(target=run, daemon=True, name=f"move-{direction}").start()
