import argparse
import json
import logging
import os
from pathlib import Path
import sys

from dotenv import load_dotenv

from crew.crew_setup import run_pipeline
from tools.chunking import chunk_text
from tools.diagram_generator import generate_architecture_diagram
from tools.document_parser import parse_multiple_files
from tools.pdf_generator import markdown_to_pdf

load_dotenv()

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

DEFAULT_COMPANY_PROFILE = {
    "company_size": "medium",
    "team_size": 6,
    "developer_skill_level": "intermediate",
    "preferred_languages": ["python", "javascript"],
    "cloud_preference": "aws",
    "budget": "low",
    "project_deadline": "6 months",
    "devops_capability": "basic",
}


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Analyze SRS documents using a 4-agent CrewAI pipeline.")
    parser.add_argument(
        "-i",
        "--input",
        nargs="+",
        default=["sample_docs/example_srs_brief.txt"],
        help="Input SRS file path(s) (.txt, .pdf, .docx)",
    )
    parser.add_argument(
        "-p",
        "--provider",
        choices=["ollama", "groq"],
        default="ollama",
        help="LLM provider to use (default: ollama)",
    )
    parser.add_argument(
        "-o",
        "--output-dir",
        default="outputs",
        help="Directory for generated report and diagram outputs",
    )
    parser.add_argument(
        "--profile",
        default=None,
        help="Optional JSON file overriding the default company profile",
    )
    parser.add_argument(
        "--no-diagram",
        action="store_true",
        help="Skip Graphviz architecture diagram generation",
    )
    return parser.parse_args(argv)


def _configure_stdio():
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")
    os.environ.setdefault("PYTHONUTF8", "1")
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8")
            except Exception:
                pass


def main(argv=None):
    _configure_stdio()
    args = parse_args(argv)

    company_profile = dict(DEFAULT_COMPANY_PROFILE)
    if args.profile:
        with open(args.profile, "r", encoding="utf-8") as f:
            company_profile.update(json.load(f))

    logger.info("Parsing %d input file(s)...", len(args.input))
    raw_text = parse_multiple_files(args.input)

    logger.info("Chunking text...")
    chunks = chunk_text(raw_text)

    logger.info("Running pipeline with provider=%s...", args.provider)
    result = run_pipeline(chunks, company_profile, model_provider=args.provider)

    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    report_text = str(result.get("report", ""))
    md_path = out_dir / "final_report.md"
    pdf_path = out_dir / "final_report.pdf"

    md_path.write_text(report_text, encoding="utf-8")

    if not args.no_diagram and isinstance(result.get("decision"), dict):
        try:
            generate_architecture_diagram(result["decision"], output_dir=str(out_dir / "diagrams"))
        except Exception as exc:
            logger.warning("Diagram generation skipped: %s", exc)

    markdown_to_pdf(report_text, output_file=str(pdf_path))
    logger.info("Saved outputs to %s and %s", md_path, pdf_path)


if __name__ == "__main__":
    main()
