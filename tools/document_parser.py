import os
from typing import List
import pdfplumber
from docx import Document


def read_pdf(file_path: str) -> str:
    text = ""
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text


def read_docx(file_path: str) -> str:
    doc = Document(file_path)
    text = "\n".join([para.text for para in doc.paragraphs])
    return text


def read_txt(file_path: str) -> str:
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


def parse_file(file_path: str) -> str:
    ext = os.path.splitext(file_path)[1].lower()

    if ext == ".pdf":
        return read_pdf(file_path)

    elif ext == ".docx":
        return read_docx(file_path)

    elif ext == ".txt":
        return read_txt(file_path)

    else:
        raise ValueError(f"Unsupported file type: {ext}")


def parse_multiple_files(file_paths: List[str]) -> str:
    combined_text = ""

    for file_path in file_paths:
        text = parse_file(file_path)
        combined_text += "\n" + text

    return combined_text