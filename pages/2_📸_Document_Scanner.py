import streamlit as st
import PIL.Image
import numpy as np
import os
from deep_translator import GoogleTranslator
from utils import load_css, load_tamil_ocr, load_easyocr_reader

# Page Setup
st.set_page_config(page_title="Document Scanner", page_icon="📸", layout="wide")
load_css()

# Sidebar
st.sidebar.title("🌍 Language Settings")
regional_langs = {"Tamil": "ta", "Hindi": "hi", "Telugu": "te", "Kannada": "kn", "English": "en"}
target_name = st.sidebar.selectbox("Translate Output into:", list(regional_langs.keys()))
target_code = regional_langs[target_name]

st.title("📸 Document Scanner")
st.caption("Scan menus, signs, or documents.")

col1, col2 = st.columns(2)
with col1:
    doc_in = st.selectbox("Document Language:", ["English", "Hindi", "Tamil"])
    file = st.file_uploader("Upload Image", type=['jpg', 'png', 'jpeg'])
    if file: st.image(file, width=300)

if file and st.button("🔍 Run Scan"):
    with st.status("Scanning functionality...") as s:
        img_pil = PIL.Image.open(file)
        img_path = "temp.jpg"
        img_pil.save(img_path)
        
        txt = ""
        if doc_in == "Tamil":
            # Use cached Tamil OCR
            ocr_model = load_tamil_ocr()
            pred = ocr_model.predict(img_path)
            txt = " ".join(pred[0]) if (len(pred)>0 and isinstance(pred[0], list)) else " ".join(pred)
        else:
            # Use cached EasyOCR
            reader = load_easyocr_reader()
            txt = " ".join(reader.readtext(np.array(img_pil), detail=0))
            
        if txt:
            res = GoogleTranslator(source='auto', target=target_code).translate(txt)
            
            st.markdown("---")
            c1, c2 = st.columns(2)
            
            with c1:
                st.markdown("##### 📄 Scanned Text")
                st.info(txt, icon="🔍")
            
            with c2:
                st.markdown(f"##### 🌏 Translated Text ({target_name})")
                st.success(res, icon="✅")
        else:
            st.warning("Could not identify any readable text in the image.")
        
        if os.path.exists(img_path): os.remove(img_path)
        s.update(label="Scan Complete", state="complete")
