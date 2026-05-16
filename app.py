import streamlit as st
from utils import load_css

# --- PAGE SETUP ---
st.set_page_config(
    page_title="Smart Travel Companion",
    page_icon="🌏",
    layout="wide"
)

# Load Global Styles
load_css()

# --- MAIN LANDING PAGE ---
st.title("🌏 Smart Travel Companion")
st.subheader("Your AI-Powered Assistant for Seamless Travel")

st.markdown("""
### Welcome!
Traveling to a new place can be challenging, especially when you don't speak the local language. 
**Smart Travel Companion** is designed to bridge that gap, helping you communicate, understand documents, and find essential services with ease.

### 🚀 Key Features

*   **🎙️ Voice Interpreter**  
    Speak in your native language, and our AI will translate it instantly to the local language (and vice versa). perfect for conversations with locals.

*   **📸 Document Scanner**  
    Snap a photo of menus, signboards, or documents. We'll extract the text and translate it for you using advanced OCR technology.

*   **📍 Nearby Services**  
    Emergency? Hungry? Need Cash? Quickly find hospitals, police stations, ATMs, and more based on your live location.

---
### 👈 Select a Feature from the Sidebar to Begin!
""")

st.sidebar.success("Select a feature above 👆")
st.sidebar.markdown("---")
st.sidebar.info("Designed for seamless travel interaction.")