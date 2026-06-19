# gemini.md — CV Generator Otomatis (ATS-Friendly)

> **Baca file ini SEBELUM menulis kode apapun. Ikuti semua aturan di sini tanpa pengecualian.**

---

## 🎯 OVERVIEW PROJECT

Aplikasi web untuk generate CV ATS-friendly secara otomatis menggunakan AI. User upload dokumen (ijazah, sertifikat, portofolio, dll) dalam bentuk gambar/PDF, AI mengekstrak informasinya, lalu generate CV profesional berdasarkan template yang dipilih.

**Stack:**
- **Frontend:** HTML5 + Tailwind CSS (CDN) — NO framework JS
- **Backend:** Python (FastAPI)
- **AI Model:** `gemini-2.0-flash` via Google Generative AI API (multimodal)
- **PDF Generation:** WeasyPrint (Python)
- **Template Engine:** Jinja2

---

## 📁 STRUKTUR FOLDER (WAJIB DIIKUTI)

```
cv-generator/
│
├── AGENT.md                        # File ini — baca dulu sebelum coding
│
├── frontend/
│   ├── index.html                  # Halaman utama (upload + pilih template)
│   ├── preview.html                # Halaman preview CV sebelum download
│   ├── assets/
│   │   ├── css/
│   │   │   └── custom.css          # CSS tambahan di luar Tailwind (minimal)
│   │   ├── js/
│   │   │   ├── upload.js           # Logic upload file & drag-drop
│   │   │   ├── template-picker.js  # Logic pilih template CV
│   │   │   ├── preview.js          # Logic preview & edit hasil CV
│   │   │   └── api.js              # Semua fetch/axios call ke backend
│   │   └── img/
│   │       ├── logo.svg
│   │       └── template-thumbs/    # Thumbnail preview template CV
│   │           ├── template-1.png
│   │           ├── template-2.png
│   │           └── template-3.png
│
├── backend/
│   ├── main.py                     # Entry point FastAPI, semua route didefinisikan di sini
│   ├── config.py                   # Konfigurasi (API key, path, settings)
│   ├── requirements.txt            # Semua dependency Python
│   │
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── upload.py               # Route: POST /api/upload
│   │   ├── extract.py              # Route: POST /api/extract
│   │   ├── generate.py             # Route: POST /api/generate
│   │   └── download.py             # Route: GET /api/download/{file_id}
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   ├── ai_extractor.py         # Logic ekstraksi info dari gambar via Gemini API
│   │   ├── cv_generator.py         # Logic render template + inject data CV
│   │   └── pdf_converter.py        # Logic konversi HTML → PDF (WeasyPrint)
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   └── cv_schema.py            # Pydantic schema untuk data CV
│   │
│   ├── templates/                  # Template CV (Jinja2 HTML)
│   │   ├── base.html               # Base template dengan variabel Jinja2
│   │   ├── template_1_classic.html # Template 1: Classic ATS
│   │   ├── template_2_modern.html  # Template 2: Modern ATS
│   │   └── template_3_minimal.html # Template 3: Minimal ATS
│   │
│   └── temp/                       # File temporary (upload & output) — di .gitignore
│       ├── uploads/                # File gambar yang diupload user
│       └── outputs/                # File CV HTML & PDF hasil generate
│
├── .env                            # API key & env vars — JANGAN di-commit
├── .env.example                    # Contoh .env tanpa nilai sensitif
├── .gitignore
└── README.md
```

---

## 🔧 DETAIL SETIAP FILE

### `backend/config.py`
```python
# Harus ada variabel ini:
GEMINI_API_KEY      # dari .env
UPLOAD_DIR          # = "backend/temp/uploads"
OUTPUT_DIR          # = "backend/temp/outputs"
MAX_FILE_SIZE_MB    # = 10
ALLOWED_EXTENSIONS  # = [".jpg", ".jpeg", ".png", ".pdf", ".webp"]
```

### `backend/models/cv_schema.py`
```python
# Pydantic model untuk data CV hasil ekstraksi:
class PersonalInfo(BaseModel):
    name: str
    email: str | None
    phone: str | None
    address: str | None
    linkedin: str | None
    github: str | None
    website: str | None

class Education(BaseModel):
    institution: str
    degree: str
    field: str | None
    start_year: str
    end_year: str | None  # None = "Sekarang"
    gpa: str | None

class WorkExperience(BaseModel):
    company: str
    position: str
    start_date: str
    end_date: str | None
    responsibilities: list[str]

class Certification(BaseModel):
    name: str
    issuer: str | None
    year: str | None

class CVData(BaseModel):
    personal_info: PersonalInfo
    summary: str | None
    education: list[Education]
    work_experience: list[WorkExperience]
    skills: list[str]
    certifications: list[Certification]
    languages: list[str]
    template_id: int  # 1, 2, atau 3
```

### `backend/services/ai_extractor.py`
```python
# Fungsi utama yang harus ada:
async def extract_cv_data(image_paths: list[str]) -> CVData:
    """
    - Terima list path gambar (bisa multi-file)
    - Convert setiap gambar ke base64
    - Kirim ke Gemini API dengan prompt ekstraksi
    - Parse response JSON → CVData
    - Return CVData object
    """

# Prompt ke Gemini:
EXTRACTION_PROMPT = """
Kamu adalah AI ekstraksi dokumen CV profesional.
Ekstrak semua informasi relevan dari dokumen berikut (bisa ijazah, sertifikat, CV lama, dll).
Return HANYA JSON valid tanpa markdown/backtick, dengan struktur:
{
  "personal_info": {...},
  "summary": "...",
  "education": [...],
  "work_experience": [...],
  "skills": [...],
  "certifications": [...],
  "languages": [...]
}
Jika data tidak ditemukan di dokumen, isi dengan null atau array kosong [].
Jangan mengarang data yang tidak ada di dokumen.
"""
```

### `backend/services/cv_generator.py`
```python
# Fungsi utama yang harus ada:
def generate_cv_html(cv_data: CVData, template_id: int) -> str:
    """
    - Load template Jinja2 berdasarkan template_id
    - Inject cv_data ke template
    - Return string HTML final
    """

def save_cv_html(html_content: str, file_id: str) -> str:
    """
    - Simpan HTML ke backend/temp/outputs/{file_id}.html
    - Return path file
    """
```

### `backend/services/pdf_converter.py`
```python
# Fungsi utama:
def html_to_pdf(html_path: str, output_path: str) -> str:
    """
    - Gunakan WeasyPrint
    - Convert HTML → PDF
    - Return path PDF
    """
```

### `backend/routers/extract.py`
```python
# Route: POST /api/extract
# Input: { "file_ids": ["uuid1", "uuid2"] }
# Output: { "cv_data": {...CVData...}, "session_id": "uuid" }
```

### `backend/routers/generate.py`
```python
# Route: POST /api/generate
# Input: { "cv_data": {...}, "template_id": 1 }
# Output: { "file_id": "uuid", "preview_url": "/api/preview/uuid" }
```

### `backend/routers/download.py`
```python
# Route: GET /api/download/{file_id}?format=pdf|html
# Output: FileResponse (PDF atau HTML)
```

---

## 🎨 ATURAN FRONTEND

### Wajib digunakan:
- **Tailwind CSS via CDN** — `<script src="https://cdn.tailwindcss.com"></script>`
- **Vanilla JS** — TIDAK boleh pakai React/Vue/Angular
- **Fetch API** — untuk komunikasi ke backend (tidak perlu axios)

### `frontend/index.html` harus punya section:
1. **Hero/Header** — Judul app + deskripsi singkat
2. **Upload Zone** — Drag & drop area untuk upload multi-file (gambar/PDF)
3. **File Preview List** — Thumbnail file yang sudah diupload
4. **Template Picker** — 3 card template dengan preview thumbnail
5. **Generate Button** — Tombol "Generate CV Saya"
6. **Loading State** — Spinner + pesan progress saat AI memproses

### `frontend/preview.html` harus punya:
1. **CV Preview** — Tampilan CV hasil generate (iframe atau div)
2. **Edit Mode** — User bisa edit field hasil ekstraksi AI sebelum download
3. **Download Button** — Download sebagai PDF
4. **Regenerate Button** — Kembali & pilih template lain

### Warna & Design System:
```
Primary:   #2563EB (blue-600)
Secondary: #64748B (slate-500)
Success:   #16A34A (green-600)
Error:     #DC2626 (red-600)
BG:        #F8FAFC (slate-50)
Card:      #FFFFFF
Border:    #E2E8F0 (slate-200)
Font:      Inter (Google Fonts)
```

---

## 🤖 ATURAN AI / GEMINI API

### Model yang digunakan:
```
gemini-2.0-flash
```
**TIDAK BOLEH** menggunakan model lain kecuali ada instruksi eksplisit.

### Library yang digunakan:
```python
import google.generativeai as genai
# Install: google-generativeai
```

### Format request ke Gemini:
```python
import google.generativeai as genai
import PIL.Image

genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-2.0-flash")

# Untuk setiap gambar:
images = [PIL.Image.open(path) for path in image_paths]

response = model.generate_content(
    [EXTRACTION_PROMPT] + images,
    generation_config=genai.types.GenerationConfig(
        max_output_tokens=4096,
        temperature=0.1,  # rendah agar output konsisten
    )
)

result_text = response.text
```

### Error handling Gemini API:
- Jika response bukan valid JSON → retry 1x dengan prompt yang meminta JSON lebih ketat
- Jika retry gagal → return error ke user dengan pesan jelas
- Timeout: 60 detik per request
- Jangan expose API key di log atau response

---

## 📋 TEMPLATE CV ATS

Ketiga template harus memenuhi syarat ATS:
- ✅ Font tunggal (Arial atau Helvetica)
- ✅ Heading hierarchy jelas (H1 nama, H2 section)
- ✅ Bullet points untuk responsibilities
- ✅ Tanggal konsisten (MM/YYYY)
- ✅ TIDAK ADA tabel kompleks, kolom 2, atau text box
- ✅ Urutan section: Personal → Summary → Experience → Education → Skills → Certifications
- ✅ Warna minimal (hitam + 1 accent warna)

### Template 1 — Classic ATS:
- Accent: `#1E3A5F` (navy)
- Nama besar di atas, garis bawah section
- Paling "safe" untuk ATS scanner

### Template 2 — Modern ATS:
- Accent: `#2563EB` (blue)
- Sidebar kiri untuk info kontak (tapi tetap single column untuk ATS)
- Ikon kecil untuk kontak info

### Template 3 — Minimal ATS:
- Accent: `#374151` (gray)
- Tipografi bersih, whitespace luas
- Cocok untuk industri kreatif & tech

---

## 🔄 FLOW APLIKASI (END-TO-END)

```
1. User buka index.html
        ↓
2. User drag-drop / upload 1-5 file (gambar/PDF)
        ↓
3. Frontend POST /api/upload → backend simpan file, return file_ids[]
        ↓
4. Frontend POST /api/extract dengan file_ids[]
        ↓
5. Backend kirim gambar ke Gemini API → extract → return CVData JSON
        ↓
6. Frontend tampilkan form edit dengan data hasil ekstraksi (pre-filled)
        ↓
7. User pilih template (1/2/3) + edit data jika perlu
        ↓
8. Frontend POST /api/generate dengan CVData + template_id
        ↓
9. Backend render Jinja2 → HTML → PDF → return file_id
        ↓
10. Frontend redirect ke preview.html?id={file_id}
        ↓
11. User review CV → klik Download PDF
        ↓
12. Frontend GET /api/download/{file_id}?format=pdf
```

---

## ⚙️ DEPENDENCY (requirements.txt)

```
fastapi==0.115.0
uvicorn[standard]==0.30.0
google-generativeai==0.8.3
python-multipart==0.0.12
jinja2==3.1.4
weasyprint==62.3
python-dotenv==1.0.1
pydantic==2.9.0
aiofiles==23.2.1
Pillow==10.4.0
pdf2image==1.17.0
python-jose==3.3.0
```

---

## 🚫 LARANGAN (JANGAN DILAKUKAN)

1. **JANGAN** install atau import library yang tidak ada di `requirements.txt` tanpa menambahkannya dulu
2. **JANGAN** hardcode API key — selalu dari `.env`
3. **JANGAN** pakai `os.system()` untuk konversi PDF — gunakan WeasyPrint
4. **JANGAN** simpan file upload permanen — hapus setelah 1 jam (gunakan background task)
5. **JANGAN** return data sensitif di response error (stack trace, path file, dll)
6. **JANGAN** pakai model AI selain `gemini-2.0-flash`
7. **JANGAN** buat endpoint tanpa validasi input Pydantic
8. **JANGAN** pakai framework JS (React/Vue) — murni Vanilla JS
9. **JANGAN** ubah struktur folder tanpa update AGENT.md ini
10. **JANGAN** skip error handling — setiap try harus ada except yang meaningful

---

## ✅ CHECKLIST SEBELUM SELESAI CODING

Setiap kali selesai mengerjakan 1 fitur, pastikan:

- [ ] File ada di path yang sesuai struktur folder
- [ ] Import tidak ada yang broken
- [ ] Variabel env diambil dari `config.py`, bukan hardcode
- [ ] Ada error handling di setiap fungsi async
- [ ] Response API konsisten `{ "success": bool, "data": ..., "error": str | null }`
- [ ] CORS sudah dikonfigurasi di FastAPI untuk localhost
- [ ] File temporary di-cleanup setelah selesai dipakai

---

## 🚀 CARA MENJALANKAN PROJECT

```bash
# 1. Clone & masuk folder
cd cv-generator

# 2. Buat virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Install dependency
pip install -r backend/requirements.txt

# 4. Setup env
cp .env.example .env
# Edit .env → isi GEMINI_API_KEY

# 5. Jalankan backend
uvicorn backend.main:app --reload --port 8000

# 6. Buka frontend
# Cukup buka frontend/index.html di browser
# atau gunakan Live Server di VS Code
```

---

## 📌 CATATAN TAMBAHAN UNTUK AI CODING AGENT

- Saat diminta membuat file baru, **selalu cek dulu** apakah file itu sudah ada di struktur folder di atas
- Saat ada bug, **trace dari flow aplikasi** di section "FLOW APLIKASI" untuk menemukan sumbernya
- Jika user minta fitur baru, **tanya dulu** apakah perlu update AGENT.md sebelum implementasi
- Semua perubahan struktur folder **wajib direfleksikan** di section "STRUKTUR FOLDER" di file ini
- Prioritas urutan pengerjaan: `models → services → routers → main.py → frontend`