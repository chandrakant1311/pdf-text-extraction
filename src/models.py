from pydantic import BaseModel, HttpUrl
from datetime import datetime
from typing import Optional


class CompanyData(BaseModel):
    company_name: str
    about_us: str
    nse_link: Optional[str] = None
    bse_link: Optional[str] = None
    official_website: Optional[str] = None


class CompanyDataDB(CompanyData):
    id: int
    pdf_filename: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ProcessedFile(BaseModel):
    filename: str
    file_hash: str
    processed_at: datetime
    status: str
    error_message: Optional[str] = None

    model_config = {"from_attributes": True}


class DemoBackendPayload(BaseModel):
    company_name: str
    about_us: str
    nse_link: Optional[str] = None
    bse_link: Optional[str] = None
    official_website: Optional[str] = None
    pdf_filename: str
