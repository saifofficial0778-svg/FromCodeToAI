from pathlib import Path

from pypdf import PdfReader


def read_pdf(file_path: Path) -> str:
    """Keep section boundaries and normalize the bullet encoded as DEL by this PDF."""
    pages = []
    with file_path.open("rb") as source:
        for page in PdfReader(source).pages:
            text = (page.extract_text() or "").replace("\x7f", "-").replace("\x00", "")
            pages.append("\n".join(line.strip() for line in text.splitlines() if line.strip()))
    return "\n".join(pages).strip()
