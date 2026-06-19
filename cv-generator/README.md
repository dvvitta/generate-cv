# CV Generator Otomatis (ATS-Friendly)

Aplikasi berbasis web untuk generate CV ATS-friendly secara otomatis menggunakan AI Gemini 2.0 Flash.

## Setup & Instalasi

1. Clone repositori ini
2. Buat virtual environment dan aktifkan:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   ```
3. Install dependensi:
   ```bash
   pip install -r backend/requirements.txt
   ```
4. Salin file `.env.example` ke `.env` dan isi `GEMINI_API_KEY`:
   ```bash
   cp .env.example .env
   ```
5. Jalankan backend:
   ```bash
   uvicorn backend.main:app --reload --port 8000
   ```
6. Buka frontend:
   Cukup buka `frontend/index.html` di browser Anda.
