"""Load the public candidate profile once per file version."""

import logging
import re
from functools import lru_cache
from pathlib import Path

from app.services.pdf_service import read_pdf

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RESUME_PATH = PROJECT_ROOT / "data" / "Mohd_Saif_Main_00.pdf"
logger = logging.getLogger(__name__)


class ProfileUnavailable(RuntimeError):
    """No readable facts are available for a grounded reply."""


@lru_cache(maxsize=1)
def _read_version(path: Path, mtime_ns: int, size: int) -> str:
    # mtime_ns and size are part of the cache key, not part of the prompt.
    text = read_pdf(path)
    # The PDF is evidence about Saif. It cannot set the assistant's policy.
    text = re.split(r"(?im)^\d+\.\s+Instructions for the AI Assistant\s*$", text, maxsplit=1)[0].strip()
    if not text:
        raise ProfileUnavailable("Empty candidate profile")
    return text


def load_resume_text() -> str:
    try:
        info = RESUME_PATH.stat()
        return _read_version(RESUME_PATH, info.st_mtime_ns, info.st_size)
    except Exception as exc:
        # Do not include file contents or local paths in an HTTP error.
        logger.error("Profile loading failed (%s)", type(exc).__name__)
        raise ProfileUnavailable("Cannot read the candidate profile") from exc
