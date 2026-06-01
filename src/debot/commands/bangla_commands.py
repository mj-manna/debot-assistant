"""Bangla commands loaded from locale/bn/commands.json."""

from __future__ import annotations

from debot.locale.bn_catalog import BanglaCommand, get_catalog


def commands() -> tuple[BanglaCommand, ...]:
    return get_catalog().commands()
