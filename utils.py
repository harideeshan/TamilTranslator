import streamlit as st
from model_loader import get_whisper_model, get_tamil_ocr, get_easyocr_reader
import os

# FIX: Allow multiple OpenMP runtimes (fixes crash on Mac)
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

def load_css():
    st.markdown("""
    <style>
    /* VARIABLES (Dark Mode) */
    :root {
        --primary-color: #3282B8; /* Bright Blue */
        --accent-color: #00B4D8;  /* Cyan Accent */
        --background-color: #1B262C; /* Dark Slate */
        --card-bg: #0F4C75; /* Navy */
        --text-color: #E1E8ED; /* Off-white */
    }

    /* Main Background */
    .stApp {
        background-color: var(--background-color);
        color: var(--text-color);
        font-family: 'Inter', sans-serif;
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #0F4C75;
        border-right: 1px solid #3282B8;
    }
    [data-testid="stSidebar"] h1 {
        color: #FFFFFF !important;
    }
    
    /* Headers */
    h1, h2, h3 {
        color: #FFFFFF !important;
        font-family: 'Inter', sans-serif;
        font-weight: 700;
        letter-spacing: 0.5px;
    }
    
    /* Buttons */
    .stButton>button { 
        width: 100%; 
        border-radius: 8px;
        height: 3em; 
        background-color: var(--primary-color);
        color: white; 
        font-weight: 600; 
        border: none;
        box-shadow: 0 2px 4px rgba(0,0,0,0.2);
        transition: all 0.2s ease;
    }
    .stButton>button:hover {
        background-color: var(--accent-color);
        transform: translateY(-2px);
    }
    
    /* Cards (Dark Navy) */
    .stInfo, .stSuccess, .stWarning, .stError, .streamlit-expanderContent, [data-testid="stExpander"] {
        background-color: var(--card-bg);
        border-radius: 10px;
        border: 1px solid #3282B8;
        color: #FFFFFF;
        padding: 16px;
    }
    
    .stInfo { border-left: 4px solid #3282B8; }
    .stSuccess { border-left: 4px solid #2ECC71; }
    .stWarning { border-left: 4px solid #F1C40F; }
    .stError { border-left: 4px solid #E74C3C; }

    /* Inputs */
    .stTextInput>div>div>input, .stSelectbox>div>div>div {
        border-radius: 8px;
        border: 1px solid #3282B8;
        background-color: #1B262C;
        color: #FFFFFF;
    }
    </style>
    """, unsafe_allow_html=True)

# --- CACHED MODEL LOADERS ---
@st.cache_resource(show_spinner=False)
def load_whisper_model(model_size="base"):
    print("Loading Whisper Model...")
    return get_whisper_model(model_size)

@st.cache_resource(show_spinner=False)
def load_tamil_ocr():
    print("Loading Tamil OCR...")
    return get_tamil_ocr()

@st.cache_resource(show_spinner=False)
def load_easyocr_reader():
    print("Loading EasyOCR...")
    return get_easyocr_reader()
