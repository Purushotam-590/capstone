# AI Text Translator & Voice Synthesizer

A full-stack Streamlit web application built with Google's Gemini API and Google Text-to-Speech (`gTTS`).

## Features
- **Multi-Format Document Parsing:** Extract text from `.txt`, `.pdf`, `.csv`, and `.xlsx` files.
- **AI Translation:** Powered by Google's `gemini-3.5-flash` model for contextual, accurate translation across multiple languages.
- **Voice Synthesis:** Synthesize translation into MP3 speech using `gTTS` with automatic long-text chunking.
- **Interactive UI:** Play audio directly in the browser and download `.mp3` output.

## Installation & Setup

1. **Clone/Extract Project**
   Extract the zip contents to your working directory.

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set API Key (Optional)**
   ```bash
   export GEMINI_API_KEY="your_api_key" 
   or 
   set GEMINI_API_KEY="your_api_key" 
   ```

4. **Run Streamlit App**
   ```bash
   streamlit run text_to_speech.py
   ```

## Deployment
- **Streamlit Community Cloud:** Connect repository, configure `GEMINI_API_KEY` under Secrets, and deploy.
