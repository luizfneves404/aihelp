from __future__ import annotations

import streamlit as st
from streamlit.runtime.uploaded_file_manager import UploadedFile

from logic import format_text, split_text, stitch_wavs
from placeholders import extract_text, text_to_speech

# TODO: add semchunk

st.set_page_config(page_title="Document to Audio", layout="wide")
st.title("Document to Audio")
st.markdown(
    "Upload a document, extract its text, and convert it to audio. "
    "Download each part separately or the full stitched version."
)

uploaded = st.file_uploader(
    "Choose a document",
    type=["txt", "pdf", "docx"],
    accept_multiple_files=False,
)

if st.button("Process", type="primary", disabled=uploaded is None):
    if not isinstance(uploaded, UploadedFile):
        st.warning("Please upload a file first.")
    else:
        with st.spinner("Processing..."):
            raw = uploaded.read()
            if not raw:
                st.warning("The file is empty.")
            else:
                uploaded.seek(0)
                text = extract_text(uploaded)
                if not text.strip():
                    st.warning("No text could be extracted from the file.")
                else:
                    formatted = format_text(text)
                    parts = split_text(formatted)
                    if not parts:
                        st.warning("No content after splitting.")
                    else:
                        parts_audio: list[bytes] = []
                        for part in parts:
                            parts_audio.append(text_to_speech(part))
                        full_audio = stitch_wavs(parts_audio)
                        st.session_state["parts_audio"] = parts_audio
                        st.session_state["full_audio"] = full_audio
                        st.session_state["parts_text"] = parts

if "parts_audio" in st.session_state:
    st.subheader("Audio parts")
    parts_audio = st.session_state["parts_audio"]
    parts_text = st.session_state["parts_text"]

    for i, (audio_bytes, text_part) in enumerate(zip(parts_audio, parts_text), 1):
        with st.container():
            st.markdown(f"**Part {i}**")
            with st.expander("Text preview"):
                st.text(text_part[:500] + ("..." if len(text_part) > 500 else ""))
            col1, col2 = st.columns([3, 1])
            with col1:
                st.audio(audio_bytes, format="audio/wav")
            with col2:
                st.download_button(
                    f"Download part {i}",
                    data=audio_bytes,
                    file_name=f"part_{i}.wav",
                    mime="audio/wav",
                    key=f"dl_part_{i}",
                )

    st.subheader("Full audio")
    full_audio = st.session_state["full_audio"]
    st.audio(full_audio, format="audio/wav")
    st.download_button(
        "Download full audio",
        data=full_audio,
        file_name="full_audio.wav",
        mime="audio/wav",
        key="dl_full",
    )
