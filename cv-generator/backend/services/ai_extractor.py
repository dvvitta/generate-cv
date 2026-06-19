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
Ekstrak semua informasi relevan dari dokumen berikut (bisa ijazah, sertifikat, CV lama, dll).
Kembalikan HANYA JSON valid dengan struktur berikut (jangan gunakan markdown block, jangan gunakan ```json atau ```):
{
  "personal_info": {
    "name": "Nama Lengkap",
    "email": "Email atau null",
    "phone": "Nomor Telepon atau null",
    "address": "Alamat Lengkap atau null",
    "linkedin": "Username/Link LinkedIn atau null",
    "github": "Username/Link GitHub atau null",
    "website": "Link Website/Portofolio atau null"
  },
  "summary": "Deskripsi singkat profil profesional atau null",
  "education": [
    {
      "institution": "Nama Sekolah/Universitas",
      "degree": "Jenjang (S1/D3/SMA/dll)",
      "field": "Jurusan/Bidang Studi atau null",
      "start_year": "Tahun Mulai (YYYY)",
      "end_year": "Tahun Selesai (YYYY) atau null jika masih menempuh pendidikan atau Sekarang",
      "gpa": "IPK atau Nilai Ujian Akhir atau null"
    }
  ],
  "work_experience": [
    {
      "company": "Nama Perusahaan/Instansi",
      "position": "Jabatan/Posisi",
      "start_date": "Bulan Tahun Mulai (MM/YYYY atau YYYY)",
      "end_date": "Bulan Tahun Selesai (MM/YYYY atau YYYY) atau null jika masih bekerja",
      "responsibilities": [
        "Tanggung jawab atau pencapaian 1",
        "Tanggung jawab atau pencapaian 2"
      ]
    }
  ],
  "skills": ["Skill 1", "Skill 2"],
  "certifications": [
    {
      "name": "Nama Sertifikasi",
      "issuer": "Lembaga Penerbit atau null",
      "year": "Tahun Penerbitan atau null"
    }
  ],
  "languages": ["Bahasa 1", "Bahasa 2"]
}

Jika data tidak ditemukan di dokumen, isi dengan null atau array kosong [].
Jangan mengarang data yang tidak ada di dokumen.
"""

def clean_json_response(text: str) -> dict:
    text = text.strip()
    if text.startswith("```"):
        lines = text.split("\n")
        if lines[0].startswith("```"):
            lines = lines[1:]
        if lines[-1].startswith("```"):
            lines = lines[:-1]
        text = "\n".join(lines).strip()
    return json.loads(text)

async def extract_cv_data(image_paths: list[str]) -> CVData:
    """
    - Terima list path gambar/PDF (bisa multi-file)
    - Convert setiap gambar & PDF ke PIL Image
    - Kirim ke Gemini API dengan prompt ekstraksi
    - Parse response JSON -> CVData
    - Return CVData object
    """
    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY tidak ditemukan di environment.")

    # Configure Gemini API
    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel("gemini-2.5-flash")

    # Load images (convert PDF pages to images if needed)
    images = []
    for path in image_paths:
        if not os.path.exists(path):
            logger.warning(f"File tidak ditemukan: {path}")
            continue

        ext = os.path.splitext(path)[1].lower()
        if ext == ".pdf":
            try:
                pages = convert_from_path(path)
                images.extend(pages)
            except Exception as e:
                logger.error(f"Gagal mengonversi PDF {path} ke gambar: {e}")
                raise RuntimeError(f"Gagal memproses file PDF: {os.path.basename(path)}")
        else:
            try:
                img = Image.open(path)
                # Force loading of image data to prevent issues later
                img.load()
                images.append(img)
            except Exception as e:
                logger.error(f"Gagal membuka gambar {path}: {e}")
                raise RuntimeError(f"Gagal memproses file gambar: {os.path.basename(path)}")

    if not images:
        raise ValueError("Tidak ada dokumen/gambar valid yang berhasil diproses.")

    # Call Gemini API
    try:
        response = model.generate_content(
            [EXTRACTION_PROMPT] + images,
            generation_config=genai.types.GenerationConfig(
                max_output_tokens=4096,
                temperature=0.1,
            )
        )
        result_text = response.text
        logger.info(f"Gemini API Response: {result_text}")
        data_dict = clean_json_response(result_text)
    except Exception as e:
        logger.warning(f"Gagal parsing/ekstraksi pertama: {e}. Mencoba retry...")
        # Retry with stricter JSON constraint prompt
        try:
            retry_prompt = EXTRACTION_PROMPT + "\n\n⚠️ PERINGATAN: Response sebelumnya gagal di-parse. Pastikan Anda mengembalikan HANYA valid JSON. Dilarang menambahkan teks pengantar, penutup, atau tanda markdown ```json."
            response = model.generate_content(
                [retry_prompt] + images,
                generation_config=genai.types.GenerationConfig(
                    max_output_tokens=4096,
                    temperature=0.1,
                )
            )
            result_text = response.text
            data_dict = clean_json_response(result_text)
        except Exception as retry_e:
            logger.error(f"Retry parsing/ekstraksi juga gagal: {retry_e}")
            raise RuntimeError("Gagal mengekstrak data dari dokumen. AI tidak mengembalikan format JSON yang valid.")

    # Map parsed dict to Pydantic model CVData
    try:
        # Default template_id to 1 if not present in the extraction
        if "template_id" not in data_dict:
            data_dict["template_id"] = 1
        return CVData(**data_dict)
    except Exception as parse_error:
        logger.error(f"Gagal memetakan JSON ke CVData schema: {parse_error}")
        raise RuntimeError("Struktur data hasil ekstraksi tidak sesuai dengan skema CV.")
