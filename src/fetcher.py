from pathlib import Path
from typing import List

from src.config import settings


def discover_pdfs() -> List[Path]:
    pdf_dir = Path(settings.pdf_dir)
    if not pdf_dir.exists():
        pdf_dir.mkdir(parents=True, exist_ok=True)
        return []
    return sorted(pdf_dir.glob("*.pdf"))
