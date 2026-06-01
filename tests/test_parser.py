"""Bangla command parser tests."""

from debot.commands.parser import parse_command


def test_parse_forward() -> None:
    cmd = parse_command("দয়া করে সামনে যাও")
    assert cmd is not None
    assert cmd.action == "forward"


def test_parse_stop() -> None:
    cmd = parse_command("থামো")
    assert cmd is not None
    assert cmd.action == "stop"


def test_parse_unknown() -> None:
    assert parse_command("কিছু অদ্ভুত বাক্য") is None
