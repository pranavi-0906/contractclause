import os
import re
from typing import Optional

import fitz
from docx import Document


def normalize_contract_text(text: str) -> str:
    text = text.replace("\r", "\n")
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n +", "\n", text)
    text = re.sub(r"\s+\n", "\n", text)
    text = re.sub(r"\n+", "\n\n", text)
    return text.strip()


def read_pdf_text(path: str) -> str:
    document = fitz.open(path)
    pages = []
    for page in document:
        pages.append(page.get_text("text"))
    return normalize_contract_text("\n\n".join(pages))


def read_docx_text(path: str) -> str:
    document = Document(path)
    paragraphs = [p.text.strip() for p in document.paragraphs if p.text.strip()]
    return normalize_contract_text("\n\n".join(paragraphs))


def extract_text(path: str) -> str:
    ext = os.path.splitext(path)[1].lower()
    if ext == ".pdf":
        return read_pdf_text(path)
    if ext in {".doc", ".docx"}:
        return read_docx_text(path)
    raise ValueError(f"Unsupported file type: {ext}")
