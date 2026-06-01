"""Robot avatar animation states."""

from enum import Enum


class RobotState(str, Enum):
    IDLE = "idle"
    LISTENING = "listening"
    THINKING = "thinking"
    SPEAKING = "speaking"
    MOVING = "moving"
    HAPPY = "happy"
    CONFUSED = "confused"
    SAD = "sad"
