from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from src.db import get_session, CompanyDataModel

app = FastAPI()

@app.get("/api/companies")
def get_companies():
    session = get_session()
    try:
        companies = session.query(CompanyDataModel).all()
        result = []
        for c in companies:
            result.append({
                "id": c.id,
                "company_name": c.company_name,
                "about_us": c.about_us,
                "nse_link": c.nse_link,
                "bse_link": c.bse_link,
                "official_website": c.official_website,
                "pdf_filename": c.pdf_filename
            })
        return {"companies": result}
    finally:
        session.close()

app.mount("/", StaticFiles(directory="public", html=True), name="static")
