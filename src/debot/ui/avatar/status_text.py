"""Status bar messages — loaded from locale/bn/status.json."""

from __future__ import annotations

from debot.locale.bn_catalog import get_catalog
from debot.ui.avatar.move_direction import MoveDirection
from debot.ui.avatar.state import RobotState


def status_for_state(state: RobotState) -> str:
    return get_catalog().status_for_state(state)


def status_for_move(direction: MoveDirection) -> str:
    return get_catalog().status_for_move(direction)


# Backward-compatible aliases for imports
def _build_status_maps() -> tuple[dict[RobotState, str], dict[MoveDirection, str]]:
    cat = get_catalog()
    by_state = {s: cat.status_for_state(s) for s in RobotState}
    by_move = {d: cat.status_for_move(d) for d in MoveDirection}
    return by_state, by_move


STATUS_BY_STATE, STATUS_BY_MOVE = _build_status_maps()
