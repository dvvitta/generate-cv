import os
import uuid
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from backend.models.cv_schema import CVData
from backend.services.cv_generator import generate_cv_html, save_cv_html
from backend.services.pdf_converter import html_to_pdf
from backend.config import OUTPUT_DIR

router = APIRouter()

class GenerateRequest(BaseModel):
    cv_data: CVData
    template_id: int

@router.post("/generate")
async def generate_cv(req: GenerateRequest):
    """
    - Route: POST /api/generate
    - Input: { "cv_data": CVData, "template_id": int }
    - Output: { "success": true, "data": { "file_id": "uuid", "preview_url": "/api/download/uuid?format=html" }, "error": null }
    """
    try:
        file_id = str(uuid.uuid4())
        
        # 1. Render Jinja2 to HTML
        html_content = generate_cv_html(req.cv_data, req.template_id)
        
        # 2. Save HTML to outputs folder
        html_path = save_cv_html(html_content, file_id)
        
        # 3. Convert HTML to PDF and save to outputs folder
        pdf_path = os.path.join(OUTPUT_DIR, f"{file_id}.pdf")
        html_to_pdf(html_path, pdf_path)
        
        preview_url = f"/api/download/{file_id}?format=html"
        
        return {
            "success": True,
            "data": {
                "file_id": file_id,
                "preview_url": preview_url
            },
            "error": None
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Gagal memproses pembuatan CV: {str(e)}"
        )
