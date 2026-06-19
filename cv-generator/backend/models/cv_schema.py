from pydantic import BaseModel

class PersonalInfo(BaseModel):
    name: str | None = ""
    email: str | None = None
    phone: str | None = None
    address: str | None = None
    linkedin: str | None = None
    github: str | None = None
    website: str | None = None

class Education(BaseModel):
    institution: str | None = ""
    degree: str | None = None
    field: str | None = None
    start_year: str | None = None
    end_year: str | None = None  # None = "Sekarang"
    gpa: str | None = None

class WorkExperience(BaseModel):
    company: str | None = ""
    position: str | None = None
    start_date: str | None = None
    end_date: str | None = None
    responsibilities: list[str] = []

class Certification(BaseModel):
    name: str | None = ""
    issuer: str | None = None
    year: str | None = None

class CVData(BaseModel):
    personal_info: PersonalInfo
    summary: str | None = None
    education: list[Education] = []
    work_experience: list[WorkExperience] = []
    skills: list[str] = []
    certifications: list[Certification] = []
    languages: list[str] = []
    template_id: int = 1  # 1, 2, atau 3
