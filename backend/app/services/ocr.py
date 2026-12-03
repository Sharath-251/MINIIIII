import cv2
import fitz
import numpy as np
import pytesseract

from app.services.preprocess import preprocess_image


def _bytes_to_cv2(image_bytes: bytes) -> np.ndarray:
    arr = np.frombuffer(image_bytes, dtype=np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError("Could not decode image bytes.")
    return img


def extract_text_from_image_bytes(image_bytes: bytes) -> str:
    """Preprocess image in memory and extract text via Tesseract."""
    img = _bytes_to_cv2(image_bytes)
    processed = preprocess_image(img)
    return pytesseract.image_to_string(processed).strip()


def extract_text_from_pdf_bytes(pdf_bytes: bytes) -> str:
    """Render each PDF page to an in-memory image and run OCR."""
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    pages_text: list[str] = []
    try:
        for page in doc:
            pix = page.get_pixmap(dpi=200)
            img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.h, pix.w, pix.n)
            if pix.n == 4:
                img = cv2.cvtColor(img, cv2.COLOR_RGBA2BGR)
            elif pix.n == 3:
                img = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)
            processed = preprocess_image(img)
            text = pytesseract.image_to_string(processed).strip()
            if text:
                pages_text.append(text)
    finally:
        doc.close()
    return "\n\n".join(pages_text)


def extract_text(file_bytes: bytes, content_type: str) -> str:
    """Extract text from JPG, PNG, or PDF bytes in memory."""
    if content_type == "application/pdf":
        return extract_text_from_pdf_bytes(file_bytes)
    return extract_text_from_image_bytes(file_bytes)
