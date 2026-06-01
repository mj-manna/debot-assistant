"""Computes position offsets and walk cycle for move animations."""

from __future__ import annotations

import math
from dataclasses import dataclass

from debot.ui.avatar.move_direction import MoveDirection
from debot.ui.avatar.state import RobotState


@dataclass(frozen=True)
class MotionOffset:
    dx: float
    dy: float
    tilt: float
    walk_bob: float
    leg_phase: float
    show_trails: bool


def compute_motion(
    *,
    state: RobotState,
    direction: MoveDirection,
    frame: int,
) -> MotionOffset:
    """Return pixel offsets and walk phase for the current frame."""
    if state != RobotState.MOVING:
        bob = math.sin(frame * 0.12) * 3 if state == RobotState.IDLE else 0.0
        if state == RobotState.HAPPY:
            bob = math.sin(frame * 0.35) * 8
        return MotionOffset(0.0, bob, 0.0, 0.0, 0.0, False)

    phase = frame * 0.35
    walk_bob = math.sin(phase) * 6
    leg_phase = phase

    base_shift = 28 + 6 * math.sin(frame * 0.2)
    tilt = 0.0
    dx = 0.0
    dy = walk_bob

    if direction == MoveDirection.LEFT:
        dx = -base_shift
        tilt = -10.0
    elif direction == MoveDirection.RIGHT:
        dx = base_shift
        tilt = 10.0
    elif direction == MoveDirection.FORWARD:
        dy = walk_bob - 12 - 4 * math.sin(frame * 0.25)
        tilt = -3.0
    elif direction == MoveDirection.BACK:
        dy = walk_bob + 10 + 3 * math.sin(frame * 0.25)
        tilt = 3.0

    return MotionOffset(dx, dy, tilt, walk_bob, leg_phase, show_trails=True)
