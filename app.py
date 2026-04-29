import streamlit as st
import fitz  # PyMuPDF
import pytesseract
from PIL import Image
import io
from deep_translator import GoogleTranslator
import textwrap
import time

# We don't need to specify the Tesseract path for Linux cloud servers!
# pytesseract will automatically find it.

st.set_page_config(page_title="Smart PDF Translator", page_icon="🌍")

st.title("🌍 Smart PDF to Hindi Translator")
st.write("Upload a scanned or standard English PDF. We'll read the images and translate them to Hindi.")

uploaded_file = st.file_uploader("Upload your PDF", type=["pdf"])

if uploaded_file is not None:
    if st.button("Start Translation"):
        # Setup progress bar
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        try:
            status_text.text("Reading PDF...")
            # Open PDF directly from memory
            doc = fitz.open(stream=uploaded_file.read(), filetype="pdf")
            translator = GoogleTranslator(source='en', target='hi')
            
            html_content = "<html><head><meta charset='utf-8'></head><body style='font-family: sans-serif; font-size: 14pt;'>"
            total_pages = len(doc)
            
            for page_num in range(total_pages):
                status_text.text(f"Processing page {page_num + 1} of {total_pages}...")
                progress_bar.progress((page_num) / total_pages)
                
                page = doc.load_page(page_num)
                pix = page.get_pixmap(dpi=300)
                img = Image.open(io.BytesIO(pix.tobytes()))
                
                # Extract text
                text = pytesseract.image_to_string(img)
                
                if text.strip():
                    chunks = textwrap.wrap(text, width=4000, replace_whitespace=False)
                    for chunk in chunks:
                        try:
                            translated = translator.translate(chunk)
                            time.sleep(0.5)
                        except Exception:
                            translated = chunk
                        
                        if translated:
                            translated_html = translated.replace('\n', '<br>')
                            html_content += f"<p>{translated_html}</p>"
                
                html_content += f"<hr><p align='center'>--- Page {page_num + 1} ---</p><hr>"
            
            html_content += "</body></html>"
            progress_bar.progress(1.0)
            status_text.success("Translation Complete!")
            
            # Provide a download button for the result
            st.download_button(
                label="📥 Download Translated HTML",
                data=html_content,
                file_name="Translated_Document.html",
                mime="text/html"
            )
            
        except Exception as e:
            st.error(f"An error occurred: {e}")
