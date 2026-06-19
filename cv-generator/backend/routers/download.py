import os
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import FileResponse
from backend.config import OUTPUT_DIR

router = APIRouter()

@router.get("/download/{file_id}")
async def download_file(file_id: str, format: str = Query("pdf", regex="^(pdf|html)$")):
    """
    - Route: GET /api/download/{file_id}?format=pdf|html
    - Output: FileResponse (PDF atau HTML)
    """
    if format == "html":
        file_name = f"{file_id}.html"
        media_type = "text/html"
        content_disposition = "inline"
    else:
        file_name = f"{file_id}.pdf"
        media_type = "application/pdf"
        content_disposition = "attachment"

    file_path = os.path.join(OUTPUT_DIR, file_name)

    if not os.path.exists(file_path):
        raise HTTPException(
            status_code=404, 
            detail=f"File {format.upper()} dengan ID {file_id} tidak ditemukan."
        )

    # Set content disposition to attachment for download, or inline for HTML preview
    headers = {}
    if content_disposition == "attachment":
        headers["Content-Disposition"] = f'attachment; filename="CV_{file_id[:8]}.pdf"'
    else:
        headers["Content-Disposition"] = "inline"

    return FileResponse(
        path=file_path,
        media_type=media_type,
        headers=headers
    )
