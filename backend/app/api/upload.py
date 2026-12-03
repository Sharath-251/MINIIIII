from fastapi import APIRouter, File, HTTPException, UploadFile

router = APIRouter()

ALLOWED_TYPES = {"image/jpeg", "image/png", "application/pdf"}


@router.post("/upload")
async def upload_report(file: UploadFile = File(...)):
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file type. Please upload a JPG, PNG, or PDF.",
        )
    contents = await file.read()
    return {
        "filename": file.filename,
        "content_type": file.content_type,
        "size_bytes": len(contents),
    }
