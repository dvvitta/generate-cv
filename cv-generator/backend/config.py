import os
from dotenv import load_dotenv

# Load env variables from .env
load_dotenv()

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
UPLOAD_DIR = os.path.join(BASE_DIR, "temp", "uploads")
OUTPUT_DIR = os.path.join(BASE_DIR, "temp", "outputs")
MAX_FILE_SIZE_MB = 10
ALLOWED_EXTENSIONS = [".jpg", ".jpeg", ".png", ".pdf", ".webp"]

# Make sure directories exist
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)
