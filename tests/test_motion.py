"""Motion offset tests."""

from debot.ui.avatar.motion import compute_motion
from debot.ui.avatar.move_direction import MoveDirection
from debot.ui.avatar.state import RobotState


def test_moving_has_trails_and_offset() -> None:
    m = compute_motion(
        state=RobotState.MOVING,
        direction=MoveDirection.LEFT,
        frame=10,
    )
    assert m.show_trails is True
    assert m.dx < 0


def test_idle_bob_only() -> None:
    m = compute_motion(state=RobotState.IDLE, direction=MoveDirection.FORWARD, frame=5)
    assert m.show_trails is False
    assert m.dx == 0.0
