"""Movement directions for the avatar."""

from enum import Enum


class MoveDirection(str, Enum):
    LEFT = "left"
    RIGHT = "right"
    FORWARD = "forward"
    BACK = "back"
