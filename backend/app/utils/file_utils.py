import os
import uuid
import mimetypes
from fastapi import UploadFile, HTTPException, status
from app.config import settings

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".pdf"}
ALLOWED_MIME_TYPES = {"image/jpeg", "image/png", "application/pdf"}


def validate_file(file: UploadFile, max_size_mb: int = settings.MAX_UPLOAD_SIZE_MB) -> None:
    """Validate uploaded file type and size."""
    # Check MIME type
    if file.content_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"Unsupported file type '{file.content_type}'. Allowed types: JPG, PNG, PDF.",
        )

    # Check extension
    _, ext = os.path.splitext(file.filename or "")
    if ext.lower() not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid file extension '{ext}'. Allowed: {ALLOWED_EXTENSIONS}",
        )


def save_upload_file(file: UploadFile, user_id: int, doc_type: str) -> str:
    """Save an uploaded file securely outside web root and return its relative path."""
    validate_file(file)

    # User-specific directory: e.g., uploads/42/
    user_upload_dir = os.path.join(settings.UPLOAD_DIR, str(user_id))
    os.makedirs(user_upload_dir, exist_ok=True)

    # Sanitized filename: {user_id}_{doc_type}_{uuid}.{ext}
    _, ext = os.path.splitext(file.filename or "")
    unique_filename = f"{user_id}_{doc_type}_{uuid.uuid4().hex[:8]}{ext.lower()}"
    file_path = os.path.join(user_upload_dir, unique_filename)

    file_size = 0
    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024

    with open(file_path, "wb") as buffer:
        while chunk := file.file.read(1024 * 64):  # 64 KB chunks
            file_size += len(chunk)
            if file_size > max_bytes:
                # Remove partially written file if exceeds size
                buffer.close()
                if os.path.exists(file_path):
                    os.remove(file_path)
                raise HTTPException(
                    status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                    detail=f"File exceeds maximum allowed size of {settings.MAX_UPLOAD_SIZE_MB}MB.",
                )
            buffer.write(chunk)

    return file_path
