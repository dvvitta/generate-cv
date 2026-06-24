import os
import time
import shutil
import logging
import threading
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from backend.config import UPLOAD_DIR, OUTPUT_DIR, BASE_DIR
from backend.routers import upload, extract, generate, download

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")

def cleanup_old_files_loop():
    """
    Looping background thread untuk menghapus file di UPLOAD_DIR dan OUTPUT_DIR
    yang usianya lebih dari 1 jam (3600 detik). Berjalan setiap 15 menit.
    """
    logger.info("Background cleanup thread started.")
    while True:
        try:
            now = time.time()
            cutoff = now - 3600  # 1 jam yang lalu
            
            # Bersihkan UPLOAD_DIR
            if os.path.exists(UPLOAD_DIR):
                for filename in os.listdir(UPLOAD_DIR):
                    file_path = os.path.join(UPLOAD_DIR, filename)
                    if os.path.getmtime(file_path) < cutoff:
                        if os.path.isdir(file_path):
                            shutil.rmtree(file_path)
                        else:
                            os.remove(file_path)
                        logger.info(f"Cleanup: Menghapus file upload lama {filename}")
            
            # Bersihkan OUTPUT_DIR
            if os.path.exists(OUTPUT_DIR):
                for filename in os.listdir(OUTPUT_DIR):
                    file_path = os.path.join(OUTPUT_DIR, filename)
                    if os.path.getmtime(file_path) < cutoff:
                        if os.path.isdir(file_path):
                            shutil.rmtree(file_path)
                        else:
                            os.remove(file_path)
                        logger.info(f"Cleanup: Menghapus file output lama {filename}")
                        
        except Exception as e:
            logger.error(f"Error dalam loop cleanup: {e}")
            
        time.sleep(900)  # Sleep 15 menit

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Jalankan background cleanup thread
    cleanup_thread = threading.Thread(target=cleanup_old_files_loop, daemon=True)
    cleanup_thread.start()
    yield
    # Shutdown: No specific action needed

app = FastAPI(
    title="CV Generator API",
    description="Backend API untuk mengekstrak informasi dan membuat CV ATS-Friendly dengan Gemini AI",
    version="1.0.0",
    lifespan=lifespan
)

# Konfigurasi CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── API Routes ────────────────────────────────────────────────────────────────
app.include_router(upload.router, prefix="/api", tags=["Upload"])
app.include_router(extract.router, prefix="/api", tags=["Extract"])
app.include_router(generate.router, prefix="/api", tags=["Generate"])
app.include_router(download.router, prefix="/api", tags=["Download"])

# ─── Frontend HTML Routes ──────────────────────────────────────────────────────
@app.get("/")
async def serve_index():
    """Serve halaman utama frontend."""
    return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))

@app.get("/preview.html")
async def serve_preview():
    """Serve halaman preview CV."""
    return FileResponse(os.path.join(FRONTEND_DIR, "preview.html"))

@app.get("/index.html")
async def serve_index_alt():
    """Redirect /index.html → / (untuk kompatibilitas link lama)."""
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/")

@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {"success": True, "message": "CV Generator API is running."}

# ─── Frontend Static Assets (JS, CSS, IMG) ────────────────────────────────────
app.mount("/assets", StaticFiles(directory=os.path.join(FRONTEND_DIR, "assets")), name="assets")
