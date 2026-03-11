from __future__ import annotations

import io
import re
import wave


def format_text(text: str) -> str:
    text = text.strip()
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text


def split_text(text: str) -> list[str]:
    parts = [p.strip() for p in text.split("\n\n") if p.strip()]
    if not parts:
        return [text] if text else []
    return parts


def stitch_wavs(wav_bytes_list: list[bytes]) -> bytes:
    if not wav_bytes_list:
        return b""
    if len(wav_bytes_list) == 1:
        return wav_bytes_list[0]

    pcm_chunks: list[bytes] = []
    sample_rate = 44100
    channels = 1
    sample_width = 2

    for wav_bytes in wav_bytes_list:
        with wave.open(io.BytesIO(wav_bytes), "rb") as wav:
            sample_rate = wav.getframerate()
            channels = wav.getnchannels()
            sample_width = wav.getsampwidth()
            pcm_chunks.append(wav.readframes(wav.getnframes()))

    combined_pcm = b"".join(pcm_chunks)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as out:
        out.setnchannels(channels)
        out.setsampwidth(sample_width)
        out.setframerate(sample_rate)
        out.writeframes(combined_pcm)
    return buf.getvalue()
