from __future__ import annotations

from pathlib import Path


def is_likely_nda(filename: str, text: str) -> bool:
    lowered_name = filename.lower()
    if "nda" in lowered_name or "non-disclosure" in lowered_name or "nondisclosure" in lowered_name:
        return True

    lowered_text = text.lower()
    nda_markers = [
        "non-disclosure agreement",
        "nondisclosure agreement",
        "confidential information",
        "receiving party",
        "disclosing party",
    ]
    hits = sum(1 for marker in nda_markers if marker in lowered_text)
    return hits >= 2


def supported_nda_file(path: Path) -> bool:
    return path.suffix.lower() in {".pdf", ".docx", ".txt"}
