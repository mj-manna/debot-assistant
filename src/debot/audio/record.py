"""Microphone capture to WAV (16 kHz mono for Whisper)."""

from __future__ import annotations

from pathlib import Path

SAMPLE_RATE = 16_000

_PORTAUDIO_HINT = (
    "Microphone needs PortAudio. On Ubuntu run:\n"
    "  sudo apt install libportaudio2"
)


def is_recording_available() -> bool:
    """True if sounddevice can access PortAudio."""
    try:
        import sounddevice as sd  # noqa: F401

        sd.query_devices()
        return True
    except OSError:
        return False
    except Exception:
        return False


def record_seconds(
    path: Path,
    *,
    seconds: float = 4.0,
    sample_rate: int = SAMPLE_RATE,
) -> Path:
    """Record from default mic and write a WAV file."""
    try:
        import numpy as np
        import sounddevice as sd
        import scipy.io.wavfile as wav
    except OSError as exc:
        raise RuntimeError(_PORTAUDIO_HINT) from exc

    frames = int(seconds * sample_rate)
    path.parent.mkdir(parents=True, exist_ok=True)
    audio = sd.rec(frames, samplerate=sample_rate, channels=1, dtype="float32")
    sd.wait()
    audio_int16 = np.clip(audio * 32767, -32768, 32767).astype(np.int16)
    wav.write(str(path), sample_rate, audio_int16)
    return path
