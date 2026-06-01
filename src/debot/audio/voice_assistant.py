"""Listen → Bangla STT → parse → execute → speak reply."""

from __future__ import annotations

import logging
import threading
from typing import Callable

from debot.audio.speak_text import speak_text
from debot.audio.stt_bn import is_stt_available, transcribe_bn
from debot.commands.executor import CommandExecutor
from debot.commands.parser import parse_command
from debot.config.settings import Settings
from debot.locale.bn_catalog import get_catalog
from debot.ui.avatar.events import RobotEventBus

logger = logging.getLogger(__name__)


class VoiceAssistant:
    """One-shot listen / interpret / respond cycle (run on a worker thread)."""

    def __init__(
        self,
        bus: RobotEventBus,
        settings: Settings,
        *,
        on_status: Callable[[str], None] | None = None,
        on_transcript: Callable[[str], None] | None = None,
    ) -> None:
        self._bus = bus
        self._settings = settings
        self._catalog = get_catalog()
        self._on_status = on_status
        self._on_transcript = on_transcript
        self._executor = CommandExecutor(bus)
        self._lock = threading.Lock()
        self._running = False

    def listen_and_respond(self) -> None:
        if not self._lock.acquire(blocking=False):
            logger.info("Voice assistant already running")
            return
        threading.Thread(
            target=self._run_cycle,
            daemon=True,
            name="voice-assistant",
        ).start()

    def _run_cycle(self) -> None:
        try:
            self._running = True
            self._cycle()
        except Exception:
            logger.exception("Voice cycle failed")
            self._bus.emit("error")
            self._speak(self._catalog.pick_system("error_generic"))
        finally:
            self._running = False
            self._lock.release()

    def _cycle(self) -> None:
        if not is_stt_available():
            self._status("STT not installed")
            self._speak(self._catalog.pick_system("stt_missing"))
            return

        from debot.audio.record import is_recording_available, record_seconds

        if not is_recording_available():
            self._status("Install libportaudio2")
            self._speak(self._catalog.pick_system("mic_missing"))
            return

        self._status(self._catalog.pick_system("listening"))
        self._bus.emit("listen_start")

        wav_path = self._settings.data_dir / "cache" / "stt" / "last.wav"
        try:
            record_seconds(wav_path, seconds=self._settings.listen_seconds)
        except RuntimeError as exc:
            logger.error("%s", exc)
            self._bus.emit("listen_end")
            self._status("Microphone error")
            self._speak(self._catalog.pick_system("mic_missing"))
            return

        self._bus.emit("listen_end")
        self._status(self._catalog.pick_system("thinking"))

        text = transcribe_bn(wav_path, model_name=self._settings.whisper_model)
        if self._on_transcript:
            self._on_transcript(text)

        if not text:
            self._bus.emit("command_fail")
            self._say_system("empty_hearing")
            return

        cmd = parse_command(text)
        if cmd is None:
            self._bus.emit("command_fail")
            self._status(f"{self._catalog.heard_prefix()}{text[:200]}")
            self._say_system("unknown")
            return

        reply = self._catalog.pick_response(cmd.action)
        self._executor.execute(cmd)
        self._bus.emit("command_ok")
        self._status(reply)
        self._speak(reply)

    def _say_system(self, key: str) -> None:
        """One long line for status + speech (avoids duplicate pick / skip)."""
        msg = self._catalog.pick_system(key)
        short = msg if len(msg) <= 120 else msg[:117] + "…"
        self._status(short)
        self._speak(msg)

    def _speak(self, text: str) -> None:
        cache = self._settings.data_dir / "cache" / "tts"
        speak_text(self._bus, text, cache_dir=cache)

    def _status(self, msg: str) -> None:
        if self._on_status:
            self._on_status(msg)
