import pdfplumber
from PIL import Image
import pytesseract



def extract_text(uploaded_file):
    """
    uploaded_file = the object Streamlit's file_uploader gives you.
    Decides HOW to read it based on its file type, then returns plain text.
    """

    if uploaded_file.type == "application/pdf":
        # ---- PDF branch: uses pdfplumber ----
        extracted_text = ""
        with pdfplumber.open(uploaded_file) as pdf_document:
            for page in pdf_document.pages:
                page_text = page.extract_text()
                if page_text:
                    extracted_text += page_text + "\n"
        return extracted_text

    else:
        # ---- Image branch (jpg/png): uses pytesseract ----
        image = Image.open(uploaded_file)                    # open the uploaded image
        extracted_text = pytesseract.image_to_string(image)  # OCR: image -> text
        return extracted_text