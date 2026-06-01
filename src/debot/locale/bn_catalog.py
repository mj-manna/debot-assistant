"""Load and pick natural Bangla lines from locale/bn/*.json."""

from __future__ import annotations

import json
import random
from dataclasses import dataclass
from pathlib import Path

from debot.ui.avatar.move_direction import MoveDirection
from debot.ui.avatar.state import RobotState

_PROJECT_ROOT = Path(__file__).resolve().parents[3]
_DEFAULT_LOCALE_DIR = _PROJECT_ROOT / "locale" / "bn"


@dataclass(frozen=True)
class BanglaCommand:
    action: str
    phrases: tuple[str, ...]


class BanglaCatalog:
    def __init__(self, locale_dir: Path) -> None:
        self._dir = locale_dir
        self._commands = self._load_commands()
        self._responses: dict[str, list[str]] = self._load_json("responses.json")
        self._system: dict[str, list[str]] = self._load_json("system.json")
        self._status: dict[str, str] = self._load_json("status.json", expect_list=False)
        self._last_reply_by_action: dict[str, str] = {}
        self._last_system_key: dict[str, str] = {}

    def _load_json(self, name: str, *, expect_list: bool = True) -> dict:
        path = self._dir / name
        with path.open(encoding="utf-8") as f:
            data = json.load(f)
        if not expect_list and isinstance(data, dict):
            return data
        return data

    def _load_commands(self) -> tuple[BanglaCommand, ...]:
        path = self._dir / "commands.json"
        with path.open(encoding="utf-8") as f:
            raw = json.load(f)
        out: list[BanglaCommand] = []
        for item in raw.get("commands", []):
            out.append(
                BanglaCommand(
                    action=item["action"],
                    phrases=tuple(item["phrases"]),
                )
            )
        return tuple(out)

    def commands(self) -> tuple[BanglaCommand, ...]:
        return self._commands

    def pick_response(self, action: str) -> str:
        """Natural reply for an action; avoids same line twice in a row."""
        return self._pick_variant(self._responses.get(action, []), self._last_reply_by_action, action)

    def pick_system(self, key: str) -> str:
        """Welcome, unknown, listening, etc."""
        items = self._system.get(key, [])
        if key == "heard_prefix" and isinstance(items, str):
            return items
        if isinstance(items, str):
            return items
        return self._pick_variant(items, self._last_system_key, key)

    def status_for_state(self, state: RobotState) -> str:
        key = state.value
        return self._status.get(key, state.value)

    def status_for_move(self, direction: MoveDirection) -> str:
        key = f"move_{direction.value}"
        return self._status.get(key, direction.value)

    def heard_prefix(self) -> str:
        val = self._system.get("heard_prefix", "তুমি বলেছ: ")
        if isinstance(val, list):
            return val[0] if val else "তুমি বলেছ: "
        return str(val)

    @staticmethod
    def _pick_variant(
        variants: list[str],
        memory: dict[str, str],
        memory_key: str,
    ) -> str:
        if not variants:
            return ""
        pool = [v for v in variants if v != memory.get(memory_key)]
        if not pool:
            pool = list(variants)
        choice = random.choice(pool)
        memory[memory_key] = choice
        return choice


_catalog: BanglaCatalog | None = None


def get_catalog(locale_dir: Path | None = None) -> BanglaCatalog:
    global _catalog
    if _catalog is None or (locale_dir is not None and locale_dir != _catalog._dir):
        _catalog = BanglaCatalog(locale_dir or _DEFAULT_LOCALE_DIR)
    return _catalog
