"""Draws an animated robot on a Tkinter Canvas (no external sprites required)."""

from __future__ import annotations

import math
from typing import Any

from debot.ui.avatar.events import RobotEventBus
from debot.ui.avatar.motion import MotionOffset, compute_motion
from debot.ui.avatar.move_direction import MoveDirection
from debot.ui.avatar.state import RobotState

_TICK_MS = 50
_HAPPY_FRAMES = 40
_CONFUSED_FRAMES = 50


class CanvasRobotAnimator:
    def __init__(
        self,
        canvas: Any,
        *,
        size: int = 320,
        bus: RobotEventBus | None = None,
    ) -> None:
        self._canvas = canvas
        self._size = size
        self._cx = size // 2
        self._cy = size // 2 + 10
        self._state = RobotState.IDLE
        self._move_direction = MoveDirection.FORWARD
        self._frame = 0
        self._oneshot_remaining = 0
        self._root = None
        self._running = False
        if bus is not None:
            bus.on("move_start", self._handle_move_start)
            bus.on("move_end", self._handle_move_end)

    @property
    def state(self) -> RobotState:
        return self._state

    def attach(self, root: Any) -> None:
        self._root = root

    def _handle_move_start(self, direction: str = "forward", **_kwargs: object) -> None:
        try:
            self._move_direction = MoveDirection(direction)
        except ValueError:
            self._move_direction = MoveDirection.FORWARD
        self.set_state(RobotState.MOVING)

    def _handle_move_end(self, **_kwargs: object) -> None:
        self.set_state(RobotState.IDLE)

    def set_state(self, state: RobotState) -> None:
        self._state = state
        self._frame = 0
        if state == RobotState.HAPPY:
            self._oneshot_remaining = _HAPPY_FRAMES
        elif state == RobotState.CONFUSED:
            self._oneshot_remaining = _CONFUSED_FRAMES
        else:
            self._oneshot_remaining = 0
        self._draw()

    def start(self) -> None:
        if self._root is None:
            return
        self._running = True
        self._schedule_tick()

    def stop(self) -> None:
        self._running = False

    def _schedule_tick(self) -> None:
        if self._root is not None and self._running:
            self._root.after(_TICK_MS, self._tick)

    def _tick(self) -> None:
        self._frame += 1
        if self._oneshot_remaining > 0:
            self._oneshot_remaining -= 1
            if self._oneshot_remaining == 0 and self._state in (
                RobotState.HAPPY,
                RobotState.CONFUSED,
            ):
                self._state = RobotState.IDLE
        self._draw()
        self._schedule_tick()

    def _motion(self) -> MotionOffset:
        return compute_motion(
            state=self._state,
            direction=self._move_direction,
            frame=self._frame,
        )

    def _draw(self) -> None:
        c = self._canvas
        c.delete("all")
        s = self._size
        c.configure(width=s, height=s)

        motion = self._motion()
        cx = self._cx + motion.dx
        cy = self._cy + motion.dy

        if motion.show_trails:
            self._draw_motion_trails(c, cx, cy)

        body_color = "#4a6fa5"
        accent = "#6eb5ff"
        if self._state == RobotState.SAD:
            body_color = "#3d4f6f"
        elif self._state == RobotState.HAPPY:
            body_color = "#5a8f6a"
        elif self._state == RobotState.MOVING:
            body_color = "#5278b8"

        lean = motion.tilt * 0.4
        c.create_rectangle(
            cx - 55 + lean,
            cy + 20,
            cx + 55 + lean,
            cy + 95,
            fill=body_color,
            outline=accent,
            width=2,
        )
        c.create_oval(
            cx - 70 + lean * 0.5,
            cy - 75,
            cx + 70 + lean * 0.5,
            cy + 65,
            fill=body_color,
            outline=accent,
            width=2,
        )

        if self._state == RobotState.MOVING:
            self._draw_legs(c, cx, cy, motion.leg_phase)

        self._draw_antenna(c, cx + lean * 0.3, cy - 75)
        self._draw_eyes(c, cx + lean * 0.3, cy)
        self._draw_mouth(c, cx + lean * 0.3, cy + 25)
        self._draw_state_fx(c, cx, cy)

    def _draw_motion_trails(self, c: Any, cx: float, cy: float) -> None:
        direction = self._move_direction
        for i in range(4):
            alpha_offset = (i + 1) * 14
            if direction == MoveDirection.LEFT:
                x1, x2 = cx + 60 + alpha_offset, cx + 95 + alpha_offset
            elif direction == MoveDirection.RIGHT:
                x1, x2 = cx - 95 - alpha_offset, cx - 60 - alpha_offset
            elif direction == MoveDirection.FORWARD:
                y1, y2 = cy + 70 + alpha_offset, cy + 100 + alpha_offset
                c.create_line(cx - 20, y1, cx - 40, y2, fill="#3d5a80", width=2)
                c.create_line(cx + 20, y1, cx + 40, y2, fill="#3d5a80", width=2)
                continue
            else:
                y1, y2 = cy - 100 - alpha_offset, cy - 70 - alpha_offset
                c.create_line(cx - 20, y1, cx - 40, y2, fill="#3d5a80", width=2)
                c.create_line(cx + 20, y1, cx + 40, y2, fill="#3d5a80", width=2)
                continue
            c.create_line(x1, cy - 10, x2, cy + 30, fill="#3d5a80", width=2)
            c.create_line(x1, cy + 40, x2, cy + 70, fill="#3d5a80", width=2)

    def _draw_legs(self, c: Any, cx: float, cy: float, phase: float) -> None:
        swing_l = math.sin(phase) * 12
        swing_r = math.sin(phase + math.pi) * 12
        foot_y = cy + 95
        for dx, swing in ((-22, swing_l), (22, swing_r)):
            lx = cx + dx + swing
            c.create_line(cx + dx, cy + 75, lx, foot_y, fill="#2d3f5c", width=5)
            c.create_oval(lx - 10, foot_y - 4, lx + 10, foot_y + 8, fill="#1a1a2e", outline="#6eb5ff")

    def _draw_antenna(self, c: Any, cx: int, head_top: int) -> None:
        pulse = 0
        if self._state == RobotState.LISTENING:
            pulse = 4 + 3 * math.sin(self._frame * 0.4)
        tip_y = head_top - 28 - pulse
        c.create_line(cx, head_top - 5, cx, tip_y, fill="#6eb5ff", width=3)
        color = "#ff6b6b" if self._state == RobotState.LISTENING else "#6eb5ff"
        c.create_oval(cx - 8, tip_y - 8, cx + 8, tip_y + 8, fill=color, outline="")

    def _draw_eyes(self, c: Any, cx: int, cy: int) -> None:
        blink = False
        if self._state == RobotState.IDLE and (self._frame % 90) < 4:
            blink = True

        eye_y = cy - 15
        if self._state == RobotState.THINKING:
            eye_y = cy - 28

        for dx in (-28, 28):
            ex = cx + dx
            if blink:
                c.create_line(ex - 12, eye_y, ex + 12, eye_y, fill="#eaeaea", width=3)
                continue
            w, h = 14, 18
            if self._state == RobotState.LISTENING:
                w, h = 16, 22
            if self._state == RobotState.CONFUSED:
                w, h = 12, 12
            c.create_oval(
                ex - w,
                eye_y - h,
                ex + w,
                eye_y + h,
                fill="#eaeaea",
                outline="#1a1a2e",
            )
            if self._state != RobotState.CONFUSED:
                c.create_oval(ex - 5, eye_y - 4, ex + 5, eye_y + 6, fill="#1a1a2e")

    def _draw_mouth(self, c: Any, cx: int, cy: int) -> None:
        if self._state == RobotState.SPEAKING:
            open_h = 8 + int(6 * abs(math.sin(self._frame * 0.5)))
            c.create_oval(cx - 18, cy - open_h, cx + 18, cy + open_h, fill="#1a1a2e", outline="")
            return
        if self._state in (RobotState.HAPPY, RobotState.IDLE, RobotState.MOVING):
            c.create_arc(
                cx - 22,
                cy - 8,
                cx + 22,
                cy + 22,
                start=200,
                extent=140,
                style="arc",
                outline="#eaeaea",
                width=3,
            )
            return
        if self._state == RobotState.SAD:
            c.create_arc(
                cx - 22,
                cy + 5,
                cx + 22,
                cy + 35,
                start=20,
                extent=140,
                style="arc",
                outline="#eaeaea",
                width=3,
            )
            return
        if self._state == RobotState.CONFUSED:
            c.create_oval(cx - 6, cy + 2, cx + 6, cy + 14, fill="#eaeaea", outline="")
            return
        c.create_line(cx - 18, cy + 8, cx + 18, cy + 8, fill="#eaeaea", width=3)

    def _draw_state_fx(self, c: Any, cx: int, cy: int) -> None:
        if self._state == RobotState.LISTENING:
            r = 95 + 8 * math.sin(self._frame * 0.25)
            c.create_oval(
                cx - r,
                cy - r - 20,
                cx + r,
                cy + r + 40,
                outline="#6eb5ff",
                width=2,
                dash=(6, 4),
            )
        if self._state == RobotState.THINKING:
            dots = "." * (1 + (self._frame // 12) % 3)
            c.create_text(cx + 75, cy - 50, text=dots, fill="#eaeaea", font=("Helvetica", 20, "bold"))
        if self._state == RobotState.CONFUSED and self._oneshot_remaining > 0:
            wobble = math.sin(self._frame * 0.3) * 6
            c.create_text(
                cx + 80 + wobble,
                cy - 60,
                text="?",
                fill="#ffcc66",
                font=("Helvetica", 28, "bold"),
            )
