from __future__ import annotations

import io
import struct
import wave
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from streamlit.runtime.uploaded_file_manager import UploadedFile


def extract_text(file: "UploadedFile") -> str:
    name = (file.name or "").lower()
    if name.endswith(".txt"):
        return file.read().decode("utf-8", errors="replace")
    # Replace with real extraction (PyPDF2, python-docx, etc.)
    return (
        "Lorem ipsum dolor sit amet, consectetur adipiscing elit.\n\n"
        "Sed do eiusmod tempor incididunt ut labore et dolore magna aliqua.\n\n"
        "Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris."
    )


def text_to_speech(text: str) -> bytes:
    # Replace with real TTS API (gTTS, ElevenLabs, etc.)
    sample_rate = 44100
    duration_s = max(0.1, min(2.0, 0.05 * len(text)))
    n_samples = int(sample_rate * duration_s)
    bits = 16
    channels = 1

    buf = io.BytesIO()
    with wave.open(buf, "wb") as wav:
        wav.setnchannels(channels)
        wav.setsampwidth(bits // 8)
        wav.setframerate(sample_rate)
        for i in range(n_samples):
            t = i / sample_rate
            val = int(16384 * (1 if (int(t * 440) % 2 == 0) else -1))
            wav.writeframes(struct.pack("<h", val))

    return buf.getvalue()
