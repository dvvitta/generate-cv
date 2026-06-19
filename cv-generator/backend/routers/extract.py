import os
import uuid
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from backend.config import UPLOAD_DIR
from backend.services.ai_extractor import extract_cv_data

router = APIRouter()

class ExtractRequest(BaseModel):
    file_ids: list[str]

@router.post("/extract")
async def extract_cv_information(req: ExtractRequest):
    """
    - Route: POST /api/extract
    - Input: { "file_ids": ["uuid1", "uuid2"] }
    - Output: { "success": true, "data": { "cv_data": {...CVData...}, "session_id": "uuid" }, "error": null }
    """
    if not req.file_ids:
        raise HTTPException(status_code=400, detail="Tidak ada file_ids yang diberikan.")

    image_paths = []
    for file_id in req.file_ids:
        file_path = os.path.join(UPLOAD_DIR, file_id)
        if not os.path.exists(file_path):
            raise HTTPException(
                status_code=404, 
                detail=f"File dengan ID {file_id} tidak ditemukan di server."
            )
        image_paths.append(file_path)

    try:
        cv_data = await extract_cv_data(image_paths)
        session_id = str(uuid.uuid4())
        
        return {
            "success": True,
            "data": {
                "cv_data": cv_data,
                "session_id": session_id
            },
            "error": None
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Gagal melakukan ekstraksi data CV: {str(e)}"
        )
