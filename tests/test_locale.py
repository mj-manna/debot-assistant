"""Bangla locale catalog tests."""

from debot.locale.bn_catalog import get_catalog


def test_pick_response_varies_or_nonempty() -> None:
    cat = get_catalog()
    a = cat.pick_response("forward")
    b = cat.pick_response("forward")
    assert a
    assert b


def test_parse_forward_from_catalog() -> None:
    from debot.commands.parser import parse_command

    cmd = parse_command("সামনে যাও")
    assert cmd is not None
    assert cmd.action == "forward"


def test_speech_memory_skips_duplicate() -> None:
    from debot.audio.speech_memory import SpeechMemory

    m = SpeechMemory()
    m.remember("হ্যালো")
    assert m.should_speak("হ্যালো") is False
    assert m.should_speak("অন্য কথা") is True
