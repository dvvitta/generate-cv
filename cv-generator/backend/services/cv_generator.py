import os
from jinja2 import Environment, FileSystemLoader
from backend.config import BASE_DIR, OUTPUT_DIR
from backend.models.cv_schema import CVData

TEMPLATES_DIR = os.path.join(BASE_DIR, "backend", "templates")
env = Environment(loader=FileSystemLoader(TEMPLATES_DIR))

def generate_cv_html(cv_data: CVData, template_id: int) -> str:
    """
    - Load template Jinja2 berdasarkan template_id
    - Inject cv_data ke template
    - Return string HTML final
    """
    # Map template_id to file name
    template_files = {
        1: "template_1_classic.html",
        2: "template_2_modern.html",
        3: "template_3_minimal.html"
    }
    
    file_name = template_files.get(template_id, "template_1_classic.html")
    template = env.get_template(file_name)
    
    # We convert CVData schema to dict for Jinja2 rendering
    cv_data_dict = cv_data.model_dump()
    
    # Render the template
    html_content = template.render(**cv_data_dict)
    return html_content

def save_cv_html(html_content: str, file_id: str) -> str:
    """
    - Simpan HTML ke backend/temp/outputs/{file_id}.html
    - Return path file
    """
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    file_path = os.path.join(OUTPUT_DIR, f"{file_id}.html")
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(html_content)
    return file_path
