"""Parse Bengali STT text into a command action."""

from __future__ import annotations

import re

from debot.commands.bangla_commands import commands
from debot.locale.bn_catalog import BanglaCommand


def _normalize(text: str) -> str:
    t = text.strip().lower()
    t = re.sub(r"\s+", " ", t)
    return t


def parse_command(text: str) -> BanglaCommand | None:
    """Return first matching command, or None."""
    if not text.strip():
        return None
    normalized = _normalize(text)
    catalog = sorted(commands(), key=lambda c: -max(len(p) for p in c.phrases))
    for cmd in catalog:
        for phrase in cmd.phrases:
            if _normalize(phrase) in normalized:
                return cmd
    return None
