import os
import json
import logging
import time

from PIL import Image
from pdf2image import convert_from_path
import google.generativeai as genai

from backend.config import GEMINI_API_KEY
from backend.models.cv_schema import CVData

logger = logging.getLogger(__name__)

CANDIDATE_MODELS = [
    "gemini-3.1-flash-lite",
    "gemini-2.5-flash-lite",
    "gemini-3.5-flash",
    "gemini-2.5-flash",
]

EXTRACTION_PROMPT = """
Kamu adalah AI ekstraksi dokumen CV profesional.

Ekstrak semua informasi relevan dari dokumen berikut
(bisa ijazah, sertifikat, CV lama, dll).

Kembalikan HANYA JSON valid dengan format berikut:

{
  "personal_info": {
    "name": "Nama Lengkap",
    "email": null,
    "phone": null,
    "address": null,
    "linkedin": null,
    "github": null,
    "website": null
  },
  "summary": null,
  "education": [
    {
      "institution": "Nama Sekolah/Universitas",
      "degree": "S1/SMA/D3/dll",
      "field": "Jurusan",
      "start_year": "2020",
      "end_year": "2024",
      "gpa": null
    }
  ],
  "work_experience": [
    {
      "company": "Nama Perusahaan",
      "position": "Jabatan",
      "start_date": "01/2020",
      "end_date": null,
      "responsibilities": ["Tanggung jawab 1", "Tanggung jawab 2"]
    }
  ],
  "skills": [],
  "certifications": [
    {
      "name": "Nama Sertifikasi",
      "issuer": "Penerbit",
      "year": "2023"
    }
  ],
  "languages": []
}

ATURAN PENTING:
- JANGAN gunakan markdown atau ```json
- JANGAN tambahkan teks lain selain JSON
- Jika data tidak ditemukan, gunakan null atau []
- Pastikan JSON valid dan bisa di-parse
"""


def clean_json_response(text: str) -> dict:
    """Clean and parse JSON from model response."""
    text = text.strip()

    # Hapus markdown block jika ada
    if text.startswith("```"):
        lines = text.split("\n")
        if lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].startswith("```"):
            lines = lines[:-1]
        text = "\n".join(lines).strip()

    # Coba cari JSON object jika ada teks sebelumnya
    if not text.startswith("{"):
        start = text.find("{")
        if start != -1:
            text = text[start:]

    return json.loads(text)


def _is_quota_error(error_text: str) -> bool:
    """Check if error is a quota/rate limit error."""
    keywords = ["quota", "429", "rate limit", "resource_exhausted", "exceeded"]
    return any(k in error_text.lower() for k in keywords)


def _try_model(model_name: str, prompt: str, images: list) -> str:
    """Try a specific model and return response text. Raises on failure."""
    logger.info(f"Mencoba model: {model_name}")
    model = genai.GenerativeModel(model_name)
    response = model.generate_content(
        [prompt] + images,
        generation_config=genai.types.GenerationConfig(
            temperature=0.1,
            max_output_tokens=4096,
        ),
    )
    return response.text


async def extract_cv_data(image_paths: list[str]) -> CVData:
    """
    Extract CV data from images/PDFs using Gemini AI.
    Tries multiple models as fallback if quota is exceeded.
    """

    # VALIDASI API KEY

    if not GEMINI_API_KEY:
        raise RuntimeError(
            "GEMINI_API_KEY tidak ditemukan di .env. "
            "Silakan tambahkan GEMINI_API_KEY ke file .env."
        )


    # SETUP GEMINI
   
    genai.configure(api_key=GEMINI_API_KEY)

  
    # LOAD IMAGE / PDF
  
    images = []

    for path in image_paths:
        if not os.path.exists(path):
            logger.warning(f"File tidak ditemukan: {path}")
            continue

        ext = os.path.splitext(path)[1].lower()

        if ext == ".pdf":
            try:
                logger.info(f"Konversi PDF ke gambar: {path}")
                pages = convert_from_path(path, dpi=150)
                # Batasi maksimal 5 halaman pertama untuk efisiensi
                pages = pages[:5]
                images.extend(pages)
                logger.info(f"PDF berhasil dikonversi: {len(pages)} halaman")
            except Exception as e:
                logger.exception(e)
                raise RuntimeError(
                    f"Gagal memproses PDF '{os.path.basename(path)}': {e}"
                )
        else:
            try:
                logger.info(f"Membaca gambar: {path}")
                img = Image.open(path)
                img.load()
                images.append(img)
            except Exception as e:
                logger.exception(e)
                raise RuntimeError(
                    f"Gagal membuka gambar '{os.path.basename(path)}': {e}"
                )

    if not images:
        raise RuntimeError(
            "Tidak ada gambar/dokumen valid yang bisa diproses. "
            "Pastikan file yang diupload tidak rusak."
        )

    logger.info(f"Total dokumen diproses: {len(images)} halaman/gambar")

  
    # REQUEST KE GEMINI (dengan fallback model)
   
    result_text = None
    last_error = None
    tried_models = []

    for model_name in CANDIDATE_MODELS:
        tried_models.append(model_name)
        try:
            logger.info(f"Mengirim ke Gemini model '{model_name}'...")
            result_text = _try_model(model_name, EXTRACTION_PROMPT, images)
            logger.info(f"Berhasil dengan model: {model_name}")
            logger.debug(f"Response:\n{result_text[:500]}")
            break  # sukses, keluar dari loop

        except Exception as e:
            last_error = e
            err_str = str(e)
            logger.warning(f"Model '{model_name}' gagal: {err_str[:120]}")

            if _is_quota_error(err_str):
                logger.info(f"Quota habis untuk '{model_name}', coba model berikutnya...")
                # Tunggu sebentar sebelum retry ke model berikutnya
                time.sleep(1)
                continue
            else:
                # Error lain (bukan quota), langsung raise
                raise RuntimeError(
                    f"Gagal ekstraksi AI dengan model '{model_name}': {e}"
                )

    if result_text is None:
        # Semua model gagal karena quota
        models_str = ", ".join(tried_models)
        raise RuntimeError(
            f"Semua model Gemini ({models_str}) sedang melebihi kuota free tier. "
            "Silakan tunggu beberapa menit lalu coba lagi. "
            "Atau dapatkan API key baru di https://aistudio.google.com"
        )

   
    # RETRY JIKA JSON TIDAK VALID
   
    data_dict = None
    try:
        data_dict = clean_json_response(result_text)
    except json.JSONDecodeError as json_err:
        logger.warning(f"JSON tidak valid, mencoba retry: {json_err}")

        # Retry satu kali dengan prompt yang lebih eksplisit
        retry_prompt = (
            EXTRACTION_PROMPT
            + "\n\nPERINGATAN: Response sebelumnya bukan JSON valid. "
            "WAJIB kembalikan HANYA JSON tanpa teks lain sama sekali."
        )
        for model_name in CANDIDATE_MODELS:
            try:
                result_text = _try_model(model_name, retry_prompt, images)
                data_dict = clean_json_response(result_text)
                logger.info(f"Retry berhasil dengan model: {model_name}")
                break
            except Exception as retry_e:
                if _is_quota_error(str(retry_e)):
                    continue
                raise RuntimeError(f"Retry gagal: {retry_e}")

        if data_dict is None:
            raise RuntimeError(
                "AI tidak dapat menghasilkan JSON valid. "
                f"Response terakhir: {result_text[:200]}"
            )


    # VALIDASI KE SCHEMA
    try:
        logger.info("Memvalidasi hasil JSON ke schema CVData...")

        # Set default template_id jika tidak ada
        if "template_id" not in data_dict:
            data_dict["template_id"] = 1

        cv_data = CVData(**data_dict)
        logger.info("Validasi schema berhasil!")
        return cv_data

    except Exception as parse_error:
        logger.exception(parse_error)
        raise RuntimeError(
            f"Format JSON dari AI tidak sesuai schema CV. Detail: {parse_error}"
        )