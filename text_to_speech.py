import os
import io
import streamlit as st
from google import genai
from google.genai import types
from google.genai.errors import APIError
from gtts import gTTS
import PyPDF2
import pandas as pd

st.set_page_config(
    page_title="AI Text Translator & Voice Generator",
    layout="wide"
)

st.title("AI Text Translator & Voice Synthesizer")
st.markdown("""
Translate text or uploaded documents into multiple languages using **Google Gemini**, 
convert the translated text into speech via **gTTS**, and listen or download the audio file.
""")

LANGUAGES = {
    "Hindi": ("Hindi", "hi"),
    "Arabic": ("Arabic", "ar"),
    "Dutch": ("Dutch", "nl"),
    "French": ("French", "fr"),
    "German": ("German", "de"),
    "Italian": ("Italian", "it"),
    "Japanese": ("Japanese", "ja"),
    "Korean": ("Korean", "ko"),
    "Portuguese": ("Portuguese", "pt"),
    "Russian": ("Russian", "ru"),
    "Spanish": ("Spanish", "es"),
    "Turkish": ("Turkish", "tr")
}

def extract_text_from_file(uploaded_file) -> str:
    #"""Extracts raw text content from TXT, PDF, CSV, or Excel files safely."""
    file_type = uploaded_file.name.split('.')[-1].lower()
    
    try:
        if file_type == 'txt':
            content = uploaded_file.getvalue()
            try:
                return content.decode("utf-8")
            except UnicodeDecodeError:
                return content.decode("latin-1")
        
        elif file_type == 'pdf':
            pdf_reader = PyPDF2.PdfReader(uploaded_file)
            extracted_text = []
            for page in pdf_reader.pages:
                text = page.extract_text()
                if text:
                    extracted_text.append(text)
            full_text = "\n".join(extracted_text).strip()
            if not full_text:
                st.warning("The uploaded PDF file is empty or not a readable text.")
            return full_text
        
        elif file_type == 'csv':
            df = pd.read_csv(uploaded_file)
            if df.empty:
                st.warning("The uploaded CSV file contains no data.")
                return ""
            return df.to_string(index=False)
        
        elif file_type in ['xlsx', 'xls']:
            df = pd.read_excel(uploaded_file)
            if df.empty:
                st.warning("The uploaded Excel file contains no data.")
                return ""
            return df.to_string(index=False)
        
        else:
            st.error("Unsupported file format.")
            return ""
            
    except Exception as e:
        st.error(f"Error reading a file `{uploaded_file.name}`: {str(e)}")
        return ""

def translate_text_with_gemini(text: str, target_language: str, api_key: str) -> str:
    #"""Translates text into the target language using Google GenAI SDK."""
    try:
        client = genai.Client(api_key=api_key)
        
        prompt = (
            f"You are a professional translator. Translate the following text into {target_language}. "
            "Maintain tone, nuance, and structural formatting where appropriate. "
            "Provide ONLY the translated text without introductory phrases, quotes, or notes.\n\n"
            f"Text to translate:\n{text}"
        )
        
        response = client.models.generate_content(
            model='gemini-3.5-flash',
            contents=prompt,
        )
        
        if response.text:
            return response.text.strip()
        else:
            st.error("Gemini API returned an empty response.")
            return ""
            
    except APIError as e:
        st.error(f"Gemini API Error: {e.message}")
        return ""
    except Exception as e:
        st.error(f"Unexpected translation error: {str(e)}")
        return ""

def convert_text_to_speech(text: str, lang_code: str) -> io.BytesIO:
    """Converts input text to an MP3 audio stream using gTTS with chunking for long texts."""
    try:
        max_chars = 4000
        if len(text) > max_chars:
            st.warning("Text is long. Processing speech synthesis in chunks...")
            chunks = [text[i:i+max_chars] for i in range(0, len(text), max_chars)]
            combined_fp = io.BytesIO()
            for chunk in chunks:
                tts = gTTS(text=chunk, lang=lang_code, slow=False)
                tts.write_to_fp(combined_fp)
            combined_fp.seek(0)
            return combined_fp
        else:
            tts = gTTS(text=text, lang=lang_code, slow=False)
            fp = io.BytesIO()
            tts.write_to_fp(fp)
            fp.seek(0)
            return fp
            
    except Exception as e:
        st.error(f"Text-to-Speech Generation Error: {str(e)}")
        return None

api_key_env = 'AQ.Ab8RN6Lr8weuuBhHp4HM0F0_kVzWNBojzw7Bxxg6HDe7ng22Lw' # os.environ.get("GEMINI_API_KEY", "")
try:
    if not api_key_env and "GEMINI_API_KEY" in st.secrets:
        api_key_env = st.secrets["GEMINI_API_KEY"]
except Exception:
    pass

st.subheader("1. Select Options")
input_method = st.radio(
    "Choose how you want to provide input text:",
    options=["Raw Text", "Upload Document"],
    horizontal=True
)

source_text = ""

if input_method == "Raw Text":
    source_text = st.text_area(
        "Enter text to translate:",
        height=180
    )
else:
    uploaded_file = st.file_uploader(
        "Upload a document (PDF, TXT, CSV, or XLSX)",
        type=["txt", "pdf", "csv", "xlsx", "xls"]
    )
    if uploaded_file is not None:
        source_text = extract_text_from_file(uploaded_file)
        if source_text:
            st.success(f"Successfully loaded content from **{uploaded_file.name}** ({len(source_text)} characters).")
            with st.expander("Preview Extracted Text"):
                st.text(source_text[:1000] + ("..." if len(source_text) > 1000 else ""))

st.markdown("---")
st.subheader("2. Translate and Generate Results")

target_lang_name = st.selectbox(
    "Target Language:",
    options=list(LANGUAGES.keys()),
    index=0
)

gemini_lang_name, gtts_lang_code = LANGUAGES[target_lang_name]


if st.button("Translate & Generate Audio", type="primary"):
    if not source_text.strip():
        st.warning("Please enter text or upload a valid file before processing.")
    else:
        with st.spinner(f"Translating into {target_lang_name} using Gemini API..."):
            translated_text = translate_text_with_gemini(
                text=source_text,
                target_language=gemini_lang_name,
                api_key=api_key_env
            )

        if translated_text:
            st.success("Translation Complete!")
            
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("**Original Text:**")
                st.text_area("Original", value=source_text, height=200, disabled=True, label_visibility="collapsed")
            with col2:
                st.markdown(f"**Translated Text ({target_lang_name}):**")
                st.text_area("Translation", value=translated_text, height=200, disabled=True, label_visibility="collapsed")

            with st.spinner("Synthesizing audio file via gTTS..."):
                audio_fp = convert_text_to_speech(translated_text, gtts_lang_code)

            if audio_fp:
                st.markdown("Audio Playback & Download")
                st.audio(audio_fp, format="audio/mp3")
                st.download_button(
                    label="Download Audio File (MP3)",
                    data=audio_fp,
                    file_name=f"Output_translated_{gtts_lang_code}.mp3",
                    mime="audio/mp3"
                )
