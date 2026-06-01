"""Main UI: animated robot avatar + status bar."""

from __future__ import annotations

import logging
import threading
from pathlib import Path
from typing import Any

from debot.audio.voice_assistant import VoiceAssistant
from debot.audio.welcome_speech import speak_welcome
from debot.config.constants import KEYBOARD_HELP, WELCOME_MESSAGE, WELCOME_MESSAGE_BN, WINDOW_TITLE
from debot.config.settings import Settings
from debot.ui.avatar.status_text import STATUS_BY_STATE
from debot.ui.avatar.canvas_animator import CanvasRobotAnimator
from debot.ui.avatar.controller import AvatarController
from debot.ui.avatar.events import RobotEventBus
from debot.ui.avatar.state import RobotState
from debot.ui.welcome_window import _import_tk

_BG = "#1a1a2e"
_FG = "#eaeaea"
_ACCENT = "#6eb5ff"

logger = logging.getLogger(__name__)


class MainWindow:
    def __init__(self, *, settings: Settings | None = None) -> None:
        self._settings = settings or Settings.from_env()
        self._root = None
        self._bus = RobotEventBus()
        self._animator: CanvasRobotAnimator | None = None
        self._controller: AvatarController | None = None
        self._status_var = None
        self._transcript_var = None
        self._voice: VoiceAssistant | None = None

    @property
    def event_bus(self) -> RobotEventBus:
        return self._bus

    def show(self) -> None:
        tk, tkfont = _import_tk()
        self._root = tk.Tk()
        self._configure_window()
        self._build_layout(tk, tkfont)
        self._bind_keys()
        self._animator.start()
        if self._settings.speak_welcome_on_start:
            self._schedule_welcome_speech()
        self._root.mainloop()

    def _configure_window(self) -> None:
        assert self._root is not None
        self._root.title(WINDOW_TITLE)
        self._root.minsize(440, 580)
        self._root.geometry("520x620")
        self._root.configure(bg=_BG)
        self._root.attributes("-topmost", True)

    def _build_layout(self, tk: Any, tkfont: Any) -> None:
        assert self._root is not None

        header = tkfont.Font(family="Helvetica", size=14, weight="bold")
        tk.Label(
            self._root,
            text=WELCOME_MESSAGE,
            font=header,
            fg=_FG,
            bg=_BG,
            pady=4,
        ).pack()
        sub = tkfont.Font(family="Helvetica", size=11)
        tk.Label(
            self._root,
            text=WELCOME_MESSAGE_BN,
            font=sub,
            fg="#aabbcc",
            bg=_BG,
            pady=2,
        ).pack()

        canvas = tk.Canvas(self._root, width=320, height=320, bg=_BG, highlightthickness=0)
        canvas.pack(pady=4)

        self._animator = CanvasRobotAnimator(canvas, size=320, bus=self._bus)
        self._animator.attach(self._root)

        self._status_var = tk.StringVar(value=STATUS_BY_STATE[RobotState.IDLE])
        status_font = tkfont.Font(family="Helvetica", size=11)
        tk.Label(
            self._root,
            textvariable=self._status_var,
            font=status_font,
            fg=_ACCENT,
            bg=_BG,
            pady=6,
            wraplength=480,
            justify="center",
        ).pack()

        help_font = tkfont.Font(family="Helvetica", size=9)
        tk.Label(
            self._root,
            text=KEYBOARD_HELP,
            font=help_font,
            fg="#8888aa",
            bg=_BG,
            wraplength=440,
            justify="center",
            pady=4,
        ).pack(side="bottom")

        self._controller = AvatarController(
            self._bus,
            on_state_change=self._animator.set_state,
            on_status_change=self._status_var.set,
        )

        self._transcript_var = tk.StringVar(value="")
        transcript_font = tkfont.Font(family="Helvetica", size=9)
        tk.Label(
            self._root,
            textvariable=self._transcript_var,
            font=transcript_font,
            fg="#7788aa",
            bg=_BG,
            wraplength=440,
            justify="center",
        ).pack()

        self._voice = VoiceAssistant(
            self._bus,
            self._settings,
            on_status=self._status_var.set,
            on_transcript=self._transcript_var.set,
        )

    def _bind_keys(self) -> None:
        assert self._root is not None
        bindings = {
            "l": self._start_voice_listen,
            "L": self._start_voice_listen,
            "<space>": self._start_voice_listen,
            "t": lambda: self._bus.emit("think_start"),
            "T": lambda: self._bus.emit("think_start"),
            "S": self._toggle_speak,
            "h": lambda: self._bus.emit("command_ok"),
            "H": lambda: self._bus.emit("command_ok"),
            "c": lambda: self._bus.emit("command_fail"),
            "C": lambda: self._bus.emit("command_fail"),
            "x": lambda: self._bus.emit("error"),
            "X": lambda: self._bus.emit("error"),
            "i": lambda: self._bus.emit("idle"),
            "I": lambda: self._bus.emit("idle"),
            "Escape": lambda: self._bus.emit("idle"),
            "Left": lambda: self._bus.emit("move_start", direction="left"),
            "Right": lambda: self._bus.emit("move_start", direction="right"),
            "Up": lambda: self._bus.emit("move_start", direction="forward"),
            "Down": lambda: self._bus.emit("move_start", direction="back"),
            "w": lambda: self._bus.emit("move_start", direction="forward"),
            "W": lambda: self._bus.emit("move_start", direction="forward"),
            "a": lambda: self._bus.emit("move_start", direction="left"),
            "A": lambda: self._bus.emit("move_start", direction="left"),
            "s": lambda: self._bus.emit("move_start", direction="back"),
            "d": lambda: self._bus.emit("move_start", direction="right"),
            "D": lambda: self._bus.emit("move_start", direction="right"),
            "KeyRelease-Left": lambda: self._bus.emit("move_end"),
            "KeyRelease-Right": lambda: self._bus.emit("move_end"),
            "KeyRelease-Up": lambda: self._bus.emit("move_end"),
            "KeyRelease-Down": lambda: self._bus.emit("move_end"),
            "KeyRelease-w": lambda: self._bus.emit("move_end"),
            "KeyRelease-W": lambda: self._bus.emit("move_end"),
            "KeyRelease-a": lambda: self._bus.emit("move_end"),
            "KeyRelease-A": lambda: self._bus.emit("move_end"),
            "KeyRelease-d": lambda: self._bus.emit("move_end"),
            "KeyRelease-D": lambda: self._bus.emit("move_end"),
            "KeyRelease-s": lambda: self._bus.emit("move_end"),
        }
        for key, handler in bindings.items():
            self._root.bind(key, lambda _e, h=handler: h())

    def _start_voice_listen(self) -> None:
        if self._voice is not None:
            self._voice.listen_and_respond()

    def _schedule_welcome_speech(self) -> None:
        assert self._root is not None
        self._root.after(500, self._start_welcome_speech)

    def _start_welcome_speech(self) -> None:
        cache_dir = self._settings.data_dir / "cache" / "tts"

        def worker() -> None:
            try:
                speak_welcome(self._bus, cache_dir=cache_dir)
            except Exception:
                logger.exception("Background welcome speech failed")

        threading.Thread(target=worker, daemon=True, name="welcome-tts").start()

    def _toggle_speak(self) -> None:
        assert self._controller is not None
        if self._controller.state == RobotState.SPEAKING:
            self._bus.emit("speak_end")
        else:
            self._bus.emit("speak_start")
