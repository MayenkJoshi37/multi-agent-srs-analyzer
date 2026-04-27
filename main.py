import os
import sys

from tools.document_parser import parse_multiple_files
from tools.chunking import chunk_text
from tools.pdf_generator import markdown_to_pdf

from crew.crew_setup import run_pipeline

from dotenv import load_dotenv

load_dotenv()

def main():
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")
    os.environ.setdefault("PYTHONUTF8", "1")
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

    files = [
        "sample_docs/example_srs_brief.txt"
    ]

    company_profile = {
        "company_size": "medium",
        "team_size": 6,
        "developer_skill_level": "intermediate",
        "preferred_languages": ["python", "javascript"],
        "cloud_preference": "aws",
        "budget": "low",
        "project_deadline": "6 months",
        "devops_capability": "basic"
    }

    print("Parsing documents...")

    raw_text = parse_multiple_files(files)

    print("Chunking text...")

    chunks = chunk_text(raw_text)

    print("Running AI pipeline...")

    # Default to Ollama for local runs; Streamlit UI provides a toggle.
    result = run_pipeline(chunks, company_profile, model_provider="ollama")

    os.makedirs("outputs", exist_ok=True)

    report_text = str(result)

    with open("outputs/final_report.txt", "w", encoding="utf-8") as f:
        f.write(report_text)

    markdown_to_pdf(report_text)

    print("Pipeline completed.")
    print("Report saved in outputs/final_report.txt")


if __name__ == "__main__":
    main()