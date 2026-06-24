import os
import uuid
import logging
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from backend.config import UPLOAD_DIR
from backend.services.ai_extractor import extract_cv_data

router = APIRouter()

logger = logging.getLogger(__name__)


class ExtractRequest(BaseModel):
    file_ids: list[str]


@router.post("/extract")
async def extract_cv_information(req: ExtractRequest):
    """
    Route:
        POST /api/extract

    Request:
    {
        "file_ids": [
            "uuid1.jpg",
            "uuid2.pdf"
        ]
    }

    Response:
    {
        "success": true,
        "data": {
            "cv_data": {...},
            "session_id": "uuid"
        },
        "error": null
    }
    """

    # Validasi file_ids
    if not req.file_ids:
        raise HTTPException(
            status_code=400,
            detail="Tidak ada file_ids yang diberikan."
        )

    image_paths = []

    # Cek apakah file ada
    for file_id in req.file_ids:
        file_path = os.path.join(UPLOAD_DIR, file_id)

        if not os.path.exists(file_path):
            raise HTTPException(
                status_code=404,
                detail=f"File dengan ID {file_id} tidak ditemukan di server."
            )

        image_paths.append(file_path)

    try:
        # Ekstraksi data menggunakan Gemini
        cv_data = await extract_cv_data(image_paths)

        logger.info(f"Hasil ekstraksi CV: {cv_data}")

        session_id = str(uuid.uuid4())

        return {
            "success": True,
            "data": {
                "cv_data": cv_data.model_dump(),
                "session_id": session_id
            },
            "error": None
        }

    except Exception as e:

        logger.exception("Terjadi error saat ekstraksi CV")

        error_message = str(e)

        # Error quota Gemini
        if "Kuota Gemini API habis" in error_message:
            raise HTTPException(
                status_code=503,
                detail=error_message
            )

        # Error rate limit
        if (
            "429" in error_message or
            "quota" in error_message.lower()
        ):
            raise HTTPException(
                status_code=503,
                detail="Gemini API sedang sibuk atau quota habis."
            )

        # Error lainnya
        raise HTTPException(
            status_code=500,
            detail=error_message
        )