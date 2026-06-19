import os
import time
import shutil
import logging
import threading
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.config import UPLOAD_DIR, OUTPUT_DIR
from backend.routers import upload, extract, generate, download

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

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

# Konfigurasi CORS agar frontend dapat mengakses API dari localhost atau origin lainnya
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Mengizinkan semua origin untuk development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register Routers dengan prefix /api
app.include_router(upload.router, prefix="/api", tags=["Upload"])
app.include_router(extract.router, prefix="/api", tags=["Extract"])
app.include_router(generate.router, prefix="/api", tags=["Generate"])
app.include_router(download.router, prefix="/api", tags=["Download"])

@app.get("/")
def read_root():
    return {
        "message": "CV Generator API is running. Access the API documentation at /docs",
        "success": True
    }
