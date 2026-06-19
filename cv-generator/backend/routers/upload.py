import os
import uuid
from fastapi import APIRouter, UploadFile, File, HTTPException
from backend.config import UPLOAD_DIR, MAX_FILE_SIZE_MB, ALLOWED_EXTENSIONS

router = APIRouter()

@router.post("/upload")
async def upload_files(files: list[UploadFile] = File(...)):
    """
    - Route: POST /api/upload
    - Menerima 1-5 file (gambar/PDF)
    - Validasi tipe file & ukuran file
    - Simpan file ke UPLOAD_DIR
    - Return list of file_ids
    """
    if not files:
        raise HTTPException(status_code=400, detail="Tidak ada file yang diunggah.")
        
    if len(files) > 5:
        raise HTTPException(status_code=400, detail="Maksimal file yang diunggah adalah 5 file.")

    file_ids = []
    
    # Create UPLOAD_DIR if not exists
    os.makedirs(UPLOAD_DIR, exist_ok=True)

    for file in files:
        # Validate extension
        filename = file.filename
        ext = os.path.splitext(filename)[1].lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400, 
                detail=f"Ekstensi file {filename} tidak diizinkan. Hanya diizinkan: {', '.join(ALLOWED_EXTENSIONS)}"
            )

        # Validate size
        try:
            contents = await file.read()
            size_mb = len(contents) / (1024 * 1024)
            if size_mb > MAX_FILE_SIZE_MB:
                raise HTTPException(
                    status_code=400, 
                    detail=f"Ukuran file {filename} melebihi batas maksimal {MAX_FILE_SIZE_MB}MB."
                )
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Gagal membaca file {filename}: {str(e)}"
            )

        # Generate unique file ID
        file_id = f"{uuid.uuid4()}{ext}"
        file_path = os.path.join(UPLOAD_DIR, file_id)

        # Write to disk
        try:
            with open(file_path, "wb") as f:
                f.write(contents)
            file_ids.append(file_id)
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Gagal menyimpan file {filename} ke server: {str(e)}"
            )

    return {
        "success": True,
        "data": file_ids,
        "error": None
    }
