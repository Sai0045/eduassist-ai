"""Script to ingest sample documents and populate the FAISS vector index."""

import sys
from pathlib import Path

# Add project root to sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from app.config import settings
from app.core.logging_config import logger
from app.ingestion.indexer import indexer
from app.rag.retriever import retriever


def create_sample_docx_and_pdf_if_missing():
    """Generate a sample DOCX and PDF file to demonstrate multi-format support."""
    sample_dir = settings.DOCUMENTS_DIR
    sample_dir.mkdir(parents=True, exist_ok=True)

    docx_path = sample_dir / "campus_code_of_conduct.docx"
    if not docx_path.exists():
        try:
            import docx
            doc = docx.Document()
            doc.add_heading("CAMPUS CODE OF CONDUCT & DISCIPLINARY MANUAL", level=1)
            doc.add_paragraph(
                "NOTICE: These are synthetic demonstration documents and are not official institutional policies."
            )
            doc.add_heading("1. Student Conduct in Academic Zones", level=2)
            doc.add_paragraph(
                "Students are expected to maintain the highest standards of integrity, academic honesty, and mutual respect. "
                "Disruptive behavior in lecture halls, laboratories, or seminar halls is subject to formal inquiry by the Proctorial Board."
            )
            doc.add_heading("2. Noise and Quiet Hours", level=2)
            doc.add_paragraph(
                "Quiet hours are enforced across all academic blocks and residential hostels between 10:00 PM and 06:00 AM. "
                "Playing loud music or causing public disturbances during quiet hours carries a minimum disciplinary penalty of 1000 INR."
            )
            doc.save(docx_path)
            logger.info("Generated sample DOCX: %s", docx_path.name)
        except Exception as e:
            logger.warning("Could not generate sample DOCX: %s", e)

    pdf_path = sample_dir / "hostel_regulations_handbook.pdf"
    if not pdf_path.exists():
        try:
            import pymupdf as fitz
            pdf_doc = fitz.open()
            page = pdf_doc.new_page()
            rect = fitz.Rect(50, 50, 550, 800)
            text = (
                "HOSTEL REGULATIONS HANDBOOK\n\n"
                "NOTICE: These are synthetic demonstration documents and are not official institutional policies.\n\n"
                "1. ROOM ALLOCATION AND MAINTENANCE\n"
                "Rooms are allotted at the beginning of the academic year on a twin-sharing basis. "
                "Students are responsible for the upkeep of furniture, fixtures, and electrical appliances.\n\n"
                "2. VISITOR AND GUEST POLICY\n"
                "Day scholars and non-resident guests are strictly prohibited from entering residential blocks after 07:00 PM. "
                "Overnight guest stays require written authorization from the Chief Warden at least 48 hours in advance.\n\n"
                "3. MESS TIMINGS AND DIETARY OPTIONS\n"
                "Breakfast: 07:30 AM - 09:15 AM\n"
                "Lunch: 12:00 PM - 02:00 PM\n"
                "Evening Snacks: 04:45 PM - 05:45 PM\n"
                "Dinner: 07:30 PM - 09:30 PM\n"
            )
            page.insert_textbox(rect, text, fontsize=11)
            pdf_doc.save(pdf_path)
            pdf_doc.close()
            logger.info("Generated sample PDF: %s", pdf_path.name)
        except Exception as e:
            logger.warning("Could not generate sample PDF: %s", e)


def run_ingestion():
    """Ingest all documents from sample_documents directory and build FAISS index."""
    logger.info("Starting sample document ingestion...")
    create_sample_docx_and_pdf_if_missing()

    result = indexer.build_index_from_directory(settings.DOCUMENTS_DIR)
    logger.info("Ingestion completed with status: %s", result["status"])
    logger.info("Total Documents Indexed: %d", result["total_documents"])
    logger.info("Total Chunks Created: %d", result["total_chunks"])

    retriever.load_index(force_reload=True)
    return result


if __name__ == "__main__":
    run_ingestion()
