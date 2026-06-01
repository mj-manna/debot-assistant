"""Avatar state machine and event bus tests."""

from debot.ui.avatar.controller import AvatarController
from debot.ui.avatar.events import RobotEventBus
from debot.ui.avatar.state import RobotState


def test_event_bus_listen_to_thinking() -> None:
    bus = RobotEventBus()
    states: list[RobotState] = []

    AvatarController(
        bus,
        on_state_change=states.append,
    )
    bus.emit("listen_start")
    assert states[-1] == RobotState.LISTENING
    bus.emit("listen_end")
    assert states[-1] == RobotState.THINKING


def test_event_bus_command_ok_happy() -> None:
    bus = RobotEventBus()
    states: list[RobotState] = []

    AvatarController(bus, on_state_change=states.append)
    bus.emit("command_ok")
    assert states[-1] == RobotState.HAPPY


def test_event_bus_move_start() -> None:
    bus = RobotEventBus()
    states: list[RobotState] = []

    AvatarController(bus, on_state_change=states.append)
    bus.emit("move_start", direction="right")
    assert states[-1] == RobotState.MOVING
    bus.emit("move_end")
    assert states[-1] == RobotState.IDLE


def test_event_bus_speak_cycle() -> None:
    bus = RobotEventBus()
    states: list[RobotState] = []

    AvatarController(bus, on_state_change=states.append)
    bus.emit("speak_start")
    assert states[-1] == RobotState.SPEAKING
    bus.emit("speak_end")
    assert states[-1] == RobotState.IDLE
