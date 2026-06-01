"""Runtime settings (env-based stubs for future use)."""

from dataclasses import dataclass
import os
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    debug: bool = False
    data_dir: Path = Path("data")
    speak_welcome_on_start: bool = True
    whisper_model: str = "base"
    listen_seconds: float = 4.0

    @classmethod
    def from_env(cls, *, debug: bool = False) -> "Settings":
        data = Path(os.environ.get("DEBOT_DATA_DIR", "data"))
        speak = os.environ.get("DEBOT_SPEAK_WELCOME", "1").lower() not in ("0", "false", "no")
        model = os.environ.get("DEBOT_WHISPER_MODEL", "base")
        try:
            listen = float(os.environ.get("DEBOT_LISTEN_SECONDS", "4"))
        except ValueError:
            listen = 4.0
        return cls(
            debug=debug or os.environ.get("DEBOT_DEBUG", "").lower() in ("1", "true"),
            data_dir=data,
            speak_welcome_on_start=speak,
            whisper_model=model,
            listen_seconds=listen,
        )
