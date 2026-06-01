"""Welcome speech helpers."""

from debot.audio.tts_bn import is_tts_available
def test_welcome_variants_exist() -> None:
    from debot.locale.bn_catalog import get_catalog

    text = get_catalog().pick_system("welcome")
    assert len(text.strip()) > 0


def test_tts_available_is_bool() -> None:
    assert isinstance(is_tts_available(), bool)


def test_recording_available_is_bool() -> None:
    from debot.audio.record import is_recording_available

    assert isinstance(is_recording_available(), bool)
