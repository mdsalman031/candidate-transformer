from pathlib import Path

import pdfplumber
from docx import Document


class ResumeParser:
    """
    Parses PDF/DOCX resumes and returns raw text.
    """

    def parse(self, file_path: str | Path) -> str:
        file_path = Path(file_path)

        suffix = file_path.suffix.lower()

        if suffix == ".pdf":
            return self._parse_pdf(file_path)

        if suffix == ".docx":
            return self._parse_docx(file_path)

        raise ValueError(f"Unsupported file type: {suffix}")

    def _parse_pdf(self, file_path: Path) -> str:
        text = []

        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text.append(page_text)

        return "\n".join(text)

    def _parse_docx(self, file_path: Path) -> str:
        document = Document(file_path)

        text = [
            paragraph.text
            for paragraph in document.paragraphs
            if paragraph.text.strip()
        ]

        return "\n".join(text)