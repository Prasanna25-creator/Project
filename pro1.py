import streamlit as st # pyright: ignore[reportMissingImports]
from gtts import gTTS # pyright: ignore[reportMissingImports]
from pydub import AudioSegment
import io

st.set_page_config(page_title="🎈 Child Voice Assistant", page_icon="🎤")
st.title("🎈 APF Child Voice Assistant")
st.write("Enter text below and hear it in a cheerful, child-like tone 🎵")

# --- Helper: increase pitch and speed ---
def make_child_like(audio_bytes):
    audio = AudioSegment.from_file(io.BytesIO(audio_bytes), format="mp3")
    # Increase pitch and speed (simulate child voice)
    new_audio = audio._spawn(audio.raw_data, overrides={
        "frame_rate": int(audio.frame_rate * 1.3)  # higher pitch
    }).set_frame_rate(audio.frame_rate)
    new_audio = new_audio.speedup(playback_speed=1.25)  # faster tempo
    out_bytes = io.BytesIO()
    new_audio.export(out_bytes, format="mp3")
    out_bytes.seek(0)
    return out_bytes

# --- Streamlit UI ---
text_input = st.text_area("Enter text here:", height=120)

if st.button("🔊 Generate Child Voice"):
    if not text_input.strip():
        st.warning("Please enter some text.")
    else:
        with st.spinner("Generating cheerful child-like voice... ⏳"):
            try:
                # Step 1: Generate speech via gTTS
                tts = gTTS(text=text_input, lang='en', slow=False)
                temp_bytes = io.BytesIO()
                tts.write_to_fp(temp_bytes)
                temp_bytes.seek(0)

                # Step 2: Apply pitch & speed adjustment
                child_audio = make_child_like(temp_bytes.read())

                # Step 3: Play the adjusted audio
                st.audio(child_audio, format='audio/mp3')
                st.success("✅ Here’s your cheerful child-like voice!")

            except Exception as e:
                st.error(f"Error: {e}")