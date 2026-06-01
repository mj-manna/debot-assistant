"""Tkinter welcome screen."""

from __future__ import annotations

from typing import Any

from debot.config.constants import WELCOME_MESSAGE, WINDOW_TITLE

_TKINTER_HINT = (
    "Tkinter is required for the UI. On Ubuntu install: sudo apt install python3-tk"
)


def _import_tk() -> Any:
    try:
        import tkinter as tk
        from tkinter import font as tkfont

        return tk, tkfont
    except ImportError as exc:
        raise SystemExit(_TKINTER_HINT) from exc


class WelcomeWindow:
    def __init__(self) -> None:
        self._root = None

    def show(self) -> None:
        tk, tkfont = _import_tk()
        self._root = tk.Tk()
        self._configure_window(tk)
        self._build_widgets(tk, tkfont)
        self._root.mainloop()

    def _configure_window(self, tk: Any) -> None:
        assert self._root is not None
        self._root.title(WINDOW_TITLE)
        self._root.minsize(480, 280)
        self._root.geometry("640x360")
        self._root.configure(bg="#1a1a2e")
        self._root.attributes("-topmost", True)

    def _build_widgets(self, tk: Any, tkfont: Any) -> None:
        assert self._root is not None
        frame = tk.Frame(self._root, bg="#1a1a2e")
        frame.place(relx=0.5, rely=0.5, anchor="center")

        title_font = tkfont.Font(family="Helvetica", size=28, weight="bold")
        label = tk.Label(
            frame,
            text=WELCOME_MESSAGE,
            font=title_font,
            fg="#eaeaea",
            bg="#1a1a2e",
            padx=24,
            pady=16,
        )
        label.pack()
