import os
from fastapi import APIRouter, File, HTTPException, UploadFile

from app.services.extractor import extract_lab_items
from app.services.ocr import extract_text
from app.services.range_checker import evaluate_lab_items

router = APIRouter()

ALLOWED_TYPES = {"image/jpeg", "image/png", "application/pdf"}
MAX_UPLOAD_BYTES = int(os.getenv("MAX_UPLOAD_MB", "10")) * 1024 * 1024


@router.post("/upload")
async def upload_report(file: UploadFile = File(...)):
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file type. Please upload a JPG, PNG, or PDF.",
        )
    contents = await file.read()
    if len(contents) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    if len(contents) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f"File too large. Maximum size is {MAX_UPLOAD_BYTES // (1024 * 1024)} MB.",
        )
    try:
        ocr_text = extract_text(contents, file.content_type)
    except Exception as exc:
        raise HTTPException(
            status_code=422,
            detail=f"Could not process file for OCR: {exc}",
        ) from exc

    extracted_items = evaluate_lab_items(extract_lab_items(ocr_text))

    return {
        "filename": file.filename,
        "content_type": file.content_type,
        "size_bytes": len(contents),
        "ocr_text": ocr_text,
        "extracted_items": extracted_items,
    }
