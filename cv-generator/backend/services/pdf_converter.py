import os
import logging
from weasyprint import HTML

logger = logging.getLogger(__name__)

def html_to_pdf(html_path: str, output_path: str) -> str:
    """
    - Gunakan WeasyPrint
    - Convert HTML -> PDF
    - Return path PDF
    """
    try:
        output_dir = os.path.dirname(output_path)
        os.makedirs(output_dir, exist_ok=True)
        
        # weasyprint conversion
        HTML(filename=html_path).write_pdf(output_path)
        logger.info(f"Berhasil mengonversi HTML {html_path} ke PDF {output_path}")
        return output_path
    except Exception as e:
        logger.error(f"Gagal mengonversi HTML ke PDF: {e}")
        raise RuntimeError(f"Gagal mengonversi HTML ke PDF: {str(e)}")
