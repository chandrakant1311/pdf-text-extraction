import json
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from src.config import settings
from src.db import CompanyDataModel, ProcessedFileModel, get_session, init_db
from src.extractor import extract_company_data
from src.fetcher import discover_pdfs
from src.models import DemoBackendPayload
from src.pdf_processor import process_pdf
from src.publisher import publish_company_data
from src.utils import compute_file_hash
from src.vector_store import create_store, index_chunks, delete_collection
from src.embeddings import get_embedding_model

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


def process_single_pdf(pdf_path: Path) -> bool:
    filename = pdf_path.name
    file_hash = compute_file_hash(pdf_path)
    logger.info("Processing: %s", filename)

    try:
        embeddings = get_embedding_model()
        store = create_store(embeddings, filename)

        chunks = process_pdf(pdf_path)
        logger.info("Indexed %d chunks for %s", len(chunks), filename)
        index_chunks(store, chunks)

        company_data = extract_company_data(store)

        session = get_session()
        try:
            existing = session.query(CompanyDataModel).filter_by(pdf_filename=filename).first()
            if existing:
                session.delete(existing)
                session.flush()

            db_record = CompanyDataModel(
                pdf_filename=filename,
                company_name=company_data.company_name,
                about_us=company_data.about_us,
                nse_link=company_data.nse_link,
                bse_link=company_data.bse_link,
                official_website=company_data.official_website,
            )
            session.add(db_record)
            session.flush()

            processed = session.query(ProcessedFileModel).filter_by(filename=filename).first()
            if not processed:
                processed = ProcessedFileModel(filename=filename, file_hash=file_hash)
                session.add(processed)
            else:
                processed.file_hash = file_hash
                processed.status = "success"
                processed.error_message = None
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

        payload = DemoBackendPayload(
            company_name=company_data.company_name,
            about_us=company_data.about_us,
            nse_link=company_data.nse_link,
            bse_link=company_data.bse_link,
            official_website=company_data.official_website,
            pdf_filename=filename,
        )
        publish_company_data(payload)

        delete_collection(filename)
        logger.info("Completed: %s", filename)
        return True

    except Exception as e:
        logger.error("Failed to process %s: %s", filename, e, exc_info=True)
        session = get_session()
        try:
            processed = session.query(ProcessedFileModel).filter_by(filename=filename).first()
            if not processed:
                processed = ProcessedFileModel(
                    filename=filename, file_hash=file_hash, status="failed", error_message=str(e)
                )
                session.add(processed)
            else:
                processed.status = "failed"
                processed.error_message = str(e)
            session.commit()
        except Exception:
            session.rollback()
        finally:
            session.close()
        return False


def get_unprocessed_pdfs(pdf_files: list[Path]) -> list[Path]:
    # User requested to NEVER skip PDFs and process all of them every time
    return pdf_files


def run_pipeline():
    init_db()
    pdf_files = discover_pdfs()

    if not pdf_files:
        logger.info("No PDF files found in %s", settings.pdf_dir)
        return

    to_process = get_unprocessed_pdfs(pdf_files)
    if not to_process:
        logger.info("All PDFs already processed. Nothing to do.")
        return

    logger.info("Processing %d new PDF(s) with %d workers...", len(to_process), settings.max_workers)

    with ThreadPoolExecutor(max_workers=settings.max_workers) as executor:
        futures = {executor.submit(process_single_pdf, pdf): pdf for pdf in to_process}
        for future in as_completed(futures):
            pdf = futures[future]
            try:
                success = future.result()
                status = "SUCCESS" if success else "FAILED"
                logger.info("[%s] %s", status, pdf.name)
            except Exception as e:
                logger.error("Unhandled exception for %s: %s", pdf.name, e)

    logger.info("Pipeline finished.")


if __name__ == "__main__":
    logger.info("Starting Demo AI Module 2 Pipeline...")
    run_pipeline()
