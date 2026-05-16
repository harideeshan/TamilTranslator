import streamlit as st
from utils import load_css

# --- PAGE CONFIG ---
st.set_page_config(
    page_title="Travel Companion",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load Global Styles
load_css()

# --- MAIN CONTENT ---
st.title("🌍 Travel Companion")
st.caption("Your AI-powered assistant for breaking language barriers.")

st.markdown("---")

col1, col2 = st.columns(2)

with col1:
    st.image("https://images.unsplash.com/photo-1488646953014-85cb44e25828?q=80&w=1000&auto=format&fit=crop", use_container_width=True)

with col2:
    st.subheader("Welcome!")
    st.markdown("""
    This application is designed to help you navigate new places with ease.
    
    ### 🚀 Features:
    
    - **🎙️ Voice Interpreter**: Speak in your native language and translate it instantly to local languages (Tamil, Hindi, etc.).
    - **📸 Document Scanner**: Point your camera at menus, signs, or documents to translate them.
    - **📍 Nearby Services**: Find essential services like Hospitals, ATMs, and Police Stations on an interactive map.
    
    ### 👈 Select a tool from the sidebar to get started!
    """)

st.markdown("---")
st.info("💡 **Tip:** Use the sidebar to switch between tools at any time.")
