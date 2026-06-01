"""Animated robot avatar."""

from debot.ui.avatar.canvas_animator import CanvasRobotAnimator
from debot.ui.avatar.controller import AvatarController
from debot.ui.avatar.events import RobotEventBus
from debot.ui.avatar.state import RobotState

__all__ = [
    "CanvasRobotAnimator",
    "AvatarController",
    "RobotEventBus",
    "RobotState",
]
