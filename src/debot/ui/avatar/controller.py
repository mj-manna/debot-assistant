"""Maps events and API calls to avatar state + status text."""

from __future__ import annotations

from typing import Callable

from debot.ui.avatar.move_direction import MoveDirection
from debot.ui.avatar.status_text import STATUS_BY_MOVE, STATUS_BY_STATE
from debot.ui.avatar.events import RobotEventBus
from debot.ui.avatar.state import RobotState

StatusCallback = Callable[[str], None]


class AvatarController:
    def __init__(
        self,
        bus: RobotEventBus,
        *,
        on_state_change: Callable[[RobotState], None],
        on_status_change: StatusCallback | None = None,
    ) -> None:
        self._on_state_change = on_state_change
        self._on_status_change = on_status_change
        self._state = RobotState.IDLE
        self._register_bus(bus)

    @property
    def state(self) -> RobotState:
        return self._state

    def set_state(self, state: RobotState) -> None:
        if state == self._state and state not in (
            RobotState.HAPPY,
            RobotState.CONFUSED,
            RobotState.MOVING,
        ):
            return
        self._state = state
        self._on_state_change(state)
        if self._on_status_change:
            self._on_status_change(STATUS_BY_STATE[state])

    def _on_move_start(self, direction: str = "forward", **_kwargs: object) -> None:
        from debot.locale.bn_catalog import get_catalog

        try:
            move_dir = MoveDirection(direction)
        except ValueError:
            move_dir = MoveDirection.FORWARD
        self._state = RobotState.MOVING
        self._on_state_change(RobotState.MOVING)
        if self._on_status_change:
            self._on_status_change(get_catalog().status_for_move(move_dir))

    def _register_bus(self, bus: RobotEventBus) -> None:
        bus.on("listen_start", lambda **_k: self.set_state(RobotState.LISTENING))
        bus.on("listen_end", lambda **_k: self.set_state(RobotState.THINKING))
        bus.on("think_start", lambda **_k: self.set_state(RobotState.THINKING))
        bus.on("speak_start", lambda **_k: self.set_state(RobotState.SPEAKING))
        bus.on("speak_end", lambda **_k: self.set_state(RobotState.IDLE))
        bus.on("command_ok", lambda **_k: self.set_state(RobotState.HAPPY))
        bus.on("command_fail", lambda **_k: self.set_state(RobotState.CONFUSED))
        bus.on("error", lambda **_k: self.set_state(RobotState.SAD))
        bus.on("idle", lambda **_k: self.set_state(RobotState.IDLE))
        bus.on("move_start", self._on_move_start)
        bus.on("move_end", lambda **_k: self.set_state(RobotState.IDLE))
