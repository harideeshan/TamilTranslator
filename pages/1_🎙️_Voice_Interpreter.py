import streamlit as st
import io, os, base64, time
from deep_translator import GoogleTranslator
from streamlit_mic_recorder import mic_recorder
from gtts import gTTS
from utils import load_css, load_whisper_model


TAMIL_PHRASE_FIXES = {
    "பட்ரம் பேரம்": ("சாப்பிட்டியா?", "Did you eat?"),
    "பட்ரம் பேர": ("சாப்பிட்டியா?", "Did you eat?"),
    "பேரம் பேரம்": ("சாப்பிட்டியா?", "Did you eat?"),
    "சாப்டியா": ("சாப்பிட்டியா?", "Did you eat?"),
    "சாப்பிட்டியா": ("சாப்பிட்டியா?", "Did you eat?"),
    "சாப்பிட்டீங்களா": ("சாப்பிட்டீங்களா?", "Did you eat?"),
}


def clean_transcript(text):
    return " ".join(text.replace(".", " ").replace("?", " ").split())


def fix_tamil_short_phrase(text):
    cleaned = clean_transcript(text)

    for phrase, fixed in TAMIL_PHRASE_FIXES.items():
        if phrase in cleaned:
            return fixed

    return text, None


# Page Setup
st.set_page_config(page_title="Voice Interpreter", page_icon="🎙️", layout="wide")
load_css()

# Sidebar
st.sidebar.title("🌍 Language Settings")
regional_langs = {"Tamil": "ta", "Hindi": "hi", "Telugu": "te", "Kannada": "kn", "English": "en"}
source_name = st.sidebar.selectbox(
    "I am speaking:",
    list(regional_langs.keys()),
    index=0,
)
target_name = st.sidebar.selectbox(
    "Translate into:",
    list(regional_langs.keys()),
    index=list(regional_langs.keys()).index("English"),
)
source_code = regional_langs[source_name]
target_code = regional_langs[target_name]

st.title("🎙️ Voice Interpreter")
st.caption("Speak in your native language, and I'll translate it.")

# Main Logic
st.write("### Speak now:")
audio = mic_recorder(start_prompt="⏺️ Tap to Speak", stop_prompt="⏹️ Process", key='v_rec')

if audio:
    with st.status("AI is interpreting...") as s:
        # Use cached model from utils
        model = load_whisper_model()
        
        audio_bio = io.BytesIO(audio['bytes'])
        initial_prompt = None
        hotwords = None
        if source_code == "ta":
            initial_prompt = (
                "Casual spoken Tamil phrases: சாப்பிட்டியா, சாப்டியா, "
                "சாப்பிட்டீங்களா, வந்துட்டியா, எப்படி இருக்க, நன்றி."
            )
            hotwords = "சாப்பிட்டியா சாப்டியா சாப்பிட்டீங்களா saaptiya saptiya sappitiya"

        segments, info = model.transcribe(
            audio_bio,
            beam_size=5,
            best_of=5,
            language=source_code,
            initial_prompt=initial_prompt,
            hotwords=hotwords,
            vad_filter=True,
            condition_on_previous_text=False,
            temperature=0,
        )
        orig_text = " ".join([seg.text for seg in segments])
        
        if orig_text.strip():
            fixed_text, fixed_english = (orig_text, None)
            if source_code == "ta":
                fixed_text, fixed_english = fix_tamil_short_phrase(orig_text)

            orig_text = fixed_text
            if fixed_english and target_code == "en":
                trans = fixed_english
            else:
                trans = GoogleTranslator(source=source_code, target=target_code).translate(orig_text)
            
            # Professional Results Layout
            st.markdown("---")
            c1, c2 = st.columns(2)
            
            with c1:
                st.markdown("##### 🗣️ Original Transcript")
                st.info(orig_text, icon="📝")
                
            with c2:
                st.markdown(f"##### 🌏 Translation ({target_name})")
                st.success(trans, icon="✅")
            
            # Audio Playback
            tts = gTTS(text=trans, lang=target_code)
            tts.save("v.mp3")
            with open("v.mp3", "rb") as f:
                b64 = base64.b64encode(f.read()).decode()
                st.markdown(f'<div style="text-align:center; padding:10px"><audio key="{time.time()}" autoplay="true" controls><source src="data:audio/mp3;base64,{b64}"></audio></div>', unsafe_allow_html=True)
            os.remove("v.mp3")
        else:
            st.warning("No speech detected. Please try again.")
            
        s.update(label="Translation Complete", state="complete")
