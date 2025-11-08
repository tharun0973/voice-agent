"""Utility helpers for text-to-speech using ElevenLabs."""

from __future__ import annotations

import base64
import os
from typing import Optional

from elevenlabs.client import ElevenLabs

VOICE_MODEL_ID = "eleven_monolingual_v1"


class VoiceSynthesizer:
    def __init__(self) -> None:
        api_key = os.getenv("ELEVENLABS_API_KEY")
        if not api_key:
            raise ValueError("ELEVENLABS_API_KEY is required")
        self._client = ElevenLabs(api_key=api_key)
        self._voice_id = os.getenv("ELEVENLABS_VOICE_ID", "21m00Tcm4TlvDq8ikWAM")

    def speak(self, text: str) -> str:
        """Return base64-encoded MP3 audio for the given text."""
        if not text.strip():
            raise ValueError("Cannot synthesize empty text")

        audio_stream = self._client.text_to_speech.convert(
            voice_id=self._voice_id,
            model_id=VOICE_MODEL_ID,
            optimize_streaming_latency="3",
            text=text,
        )
        audio_bytes = b"".join(audio_stream)
        return base64.b64encode(audio_bytes).decode("utf-8")


_synth: Optional[VoiceSynthesizer] = None


def get_synthesizer() -> VoiceSynthesizer:
    global _synth
    if _synth is None:
        _synth = VoiceSynthesizer()
    return _synth
