"""Microphone capture, STT, TTS, and playback."""

__all__ = ["VoiceAssistant", "speak_welcome"]


def __getattr__(name: str):
    if name == "VoiceAssistant":
        from debot.audio.voice_assistant import VoiceAssistant

        return VoiceAssistant
    if name == "speak_welcome":
        from debot.audio.welcome_speech import speak_welcome

        return speak_welcome
    raise AttributeError(name)
