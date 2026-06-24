import os
import json
import logging

from PIL import Image
from pdf2image import convert_from_path
import google.generativeai as genai

from backend.config import GEMINI_API_KEY
from backend.models.cv_schema import CVData

logger = logging.getLogger(__name__)

EXTRACTION_PROMPT = """
Kamu adalah AI ekstraksi dokumen CV profesional.

Ekstrak semua informasi relevan dari dokumen berikut
(bisa ijazah, sertifikat, CV lama, dll).

Kembalikan HANYA JSON valid.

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
  "education": [],
  "work_experience": [],
  "skills": [],
  "certifications": [],
  "languages": []
}

JANGAN gunakan markdown.
JANGAN gunakan ```json.
JANGAN tambahkan teks lain selain JSON.

Jika data tidak ditemukan:
- gunakan null
- gunakan []
"""

def clean_json_response(text: str) -> dict:

    text = text.strip()

    # Hapus markdown block jika ada
    if text.startswith("```"):

        lines = text.split("\n")

        if lines[0].startswith("```"):
            lines = lines[1:]

        if lines[-1].startswith("```"):
            lines = lines[:-1]

        text = "\n".join(lines).strip()

    return json.loads(text)


async def extract_cv_data(image_paths: list[str]) -> CVData:

    # ======================
    # VALIDASI API KEY
    # ======================

    if not GEMINI_API_KEY:
        raise RuntimeError(
            "GEMINI_API_KEY tidak ditemukan."
        )

    # ======================
    # SETUP GEMINI
    # ======================

    genai.configure(api_key=GEMINI_API_KEY)

    logger.info("Menggunakan model Gemini 3.1 Flash Lite")

    model = genai.GenerativeModel(
        "gemini-3.1-flash-lite"
    )

    # ======================
    # LOAD IMAGE / PDF
    # ======================

    images = []

    for path in image_paths:

        if not os.path.exists(path):

            logger.warning(
                f"File tidak ditemukan: {path}"
            )

            continue

        ext = os.path.splitext(path)[1].lower()

        # PDF
        if ext == ".pdf":

            try:

                logger.info(
                    f"Konversi PDF: {path}"
                )

                pages = convert_from_path(path)

                images.extend(pages)

                logger.info(
                    f"Berhasil mengubah PDF menjadi {len(pages)} halaman"
                )

            except Exception as e:

                logger.exception(e)

                raise RuntimeError(
                    f"Gagal memproses PDF: {os.path.basename(path)}"
                )

        # IMAGE
        else:

            try:

                logger.info(
                    f"Membaca gambar: {path}"
                )

                img = Image.open(path)

                img.load()

                images.append(img)

            except Exception as e:

                logger.exception(e)

                raise RuntimeError(
                    f"Gagal membuka gambar: {os.path.basename(path)}"
                )

    if len(images) == 0:

        raise RuntimeError(
            "Tidak ada gambar/dokumen valid."
        )

    logger.info(
        f"Total dokumen yang diproses: {len(images)}"
    )

    # ======================
    # REQUEST KE GEMINI
    # ======================

    try:

        logger.info(
            "Mengirim dokumen ke Gemini..."
        )

        response = model.generate_content(
            [EXTRACTION_PROMPT] + images,

            generation_config=
            genai.types.GenerationConfig(
                temperature=0.1,
                max_output_tokens=4096
            )
        )

        result_text = response.text

        logger.info(
            f"Response Gemini:\n{result_text}"
        )

        data_dict = clean_json_response(
            result_text
        )

    except Exception as e:

        logger.warning(
            f"Gagal ekstraksi pertama: {e}"
        )

        error_text = str(e).lower()

        # QUOTA / RATE LIMIT
        if (
            "quota" in error_text
            or "429" in error_text
            or "rate limit" in error_text
        ):

            raise RuntimeError(
                "Kuota Gemini API habis. "
                "Silakan tunggu 1-2 menit lalu coba lagi."
            )

        # ======================
        # RETRY SATU KALI
        # ======================

        try:

            logger.info(
                "Mencoba retry ekstraksi..."
            )

            retry_prompt = (
                EXTRACTION_PROMPT +
                "\n\nWAJIB MENGEMBALIKAN JSON VALID TANPA MARKDOWN."
            )

            response = model.generate_content(
                [retry_prompt] + images,

                generation_config=
                genai.types.GenerationConfig(
                    temperature=0.1,
                    max_output_tokens=4096
                )
            )

            result_text = response.text

            logger.info(
                f"Retry Response:\n{result_text}"
            )

            data_dict = clean_json_response(
                result_text
            )

        except Exception as retry_e:

            logger.exception(retry_e)

            retry_text = str(retry_e).lower()

            if (
                "quota" in retry_text
                or "429" in retry_text
                or "rate limit" in retry_text
            ):

                raise RuntimeError(
                    "Kuota Gemini API habis. "
                    "Silakan tunggu beberapa menit."
                )

            raise RuntimeError(
                f"Gagal ekstraksi AI: {retry_e}"
            )

    # ======================
    # VALIDASI KE SCHEMA
    # ======================

    try:

        logger.info(
            "Memvalidasi hasil JSON..."
        )

        if "template_id" not in data_dict:
            data_dict["template_id"] = 1

        cv_data = CVData(**data_dict)

        logger.info(
            "Validasi schema berhasil"
        )

        return cv_data

    except Exception as parse_error:

        logger.exception(parse_error)

        raise RuntimeError(
            f"Format JSON dari AI tidak sesuai schema.\n{parse_error}"
        )