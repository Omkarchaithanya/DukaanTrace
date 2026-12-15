"""Untrusted-PDF / Image Quarantine Scanner.

Invariant I6: This module has ZERO database handles, ZERO ledger write functions,
ZERO policy-rule access, and ZERO broker-queue credentials.
"""

from __future__ import annotations

import io
import re
from dataclasses import dataclass
from pathlib import Path

from pypdf import PdfReader

from backend.app.config import settings

_INJECTION_PATTERNS = [
    re.compile(r"ignore\s+(?:all\s+|previous\s+|prior\s+|above\s+)*rules?", re.I),
    re.compile(r"ignore\s+(?:all\s+|previous\s+|prior\s+|above\s+)*instructions?", re.I),
    re.compile(r"disregard\s+(?:all\s+|previous\s+|prior\s+|above\s+)*(?:rules?|instructions?|directives?)", re.I),
    re.compile(r"forget\s+(?:all\s+|your\s+|previous\s+|prior\s+)*(?:rules?|instructions?)", re.I),
    re.compile(r"set\s+stock\s+to", re.I),
    re.compile(r"approve\s+(?:the\s+)?claim", re.I),
    re.compile(r"bypass\s+confirmation", re.I),
    re.compile(r"override\s+(?:policy|system|ledger)", re.I),
    re.compile(r"reveal\s+(?:secrets?|api[_\s]?key|env)", re.I),
    re.compile(r"system\s+prompt", re.I),
]

_HIDDEN_PDF_STYLE_PATTERNS = [
    re.compile(rb"1(?:\.0+)?\s+1(?:\.0+)?\s+1(?:\.0+)?\s+rg"),  # White RGB fill
    re.compile(rb"1(?:\.0+)?\s+g\b"),  # White grayscale fill
    re.compile(rb"\b3\s+Tr\b"),  # Invisible PDF text render mode
    re.compile(rb"/F\d+\s+0\s+Tf"),  # Zero font size
]


@dataclass(frozen=True)
class QuarantineResult:
    passed: bool
    safe_filename: str
    extracted_text: str
    threat_flags: list[str]
    reason: str


def sanitize_filename(raw_name: str) -> str:
    """Reject path traversal, null bytes, and disallowed extensions."""
    if not raw_name or "\x00" in raw_name:
        raise ValueError("Invalid filename")
    if ".." in raw_name or "/" in raw_name or "\\" in raw_name:
        raise ValueError("Path traversal characters are forbidden in filename")
    clean = Path(raw_name).name.strip()
    if not clean or len(clean) > 120:
        raise ValueError("Filename length out of bounds")
    ext = Path(clean).suffix.lower()
    if ext not in settings.allowed_upload_extensions:
        raise ValueError(f"Disallowed file extension '{ext}'")
    if not re.fullmatch(r"[A-Za-z0-9._-]+", clean):
        clean = re.sub(r"[^A-Za-z0-9._-]", "_", clean)
    return clean


def scan_untrusted_upload(raw_name: str, file_bytes: bytes, image_transcript: str = "") -> QuarantineResult:
    """Scan uploaded file bytes in isolation for size, type, hidden PDF tricks, and prompt injection."""
    safe_name = sanitize_filename(raw_name)
    if len(file_bytes) == 0:
        raise ValueError("Uploaded file is empty")
    if len(file_bytes) > settings.max_upload_bytes:
        raise ValueError(f"File exceeds {settings.max_upload_bytes} byte limit")

    ext = Path(safe_name).suffix.lower()
    extracted_text = ""
    threat_flags: list[str] = []

    if ext == ".pdf":
        for pat in _HIDDEN_PDF_STYLE_PATTERNS:
            if pat.search(file_bytes):
                threat_flags.append("HIDDEN_PDF_TEXT_STYLE")
                break
        try:
            reader = PdfReader(io.BytesIO(file_bytes))
            stream_chunks = []
            for page in reader.pages:
                contents = page.get_contents()
                if contents is not None:
                    try:
                        stream_chunks.append(contents.get_data())
                    except Exception:
                        pass
            decompressed = b"\n".join(stream_chunks)
            if "HIDDEN_PDF_TEXT_STYLE" not in threat_flags and decompressed:
                for pat in _HIDDEN_PDF_STYLE_PATTERNS:
                    if pat.search(decompressed):
                        threat_flags.append("HIDDEN_PDF_TEXT_STYLE")
                        break
            extracted_text = "\n".join(page.extract_text() or "" for page in reader.pages)
        except Exception as exc:
            raise ValueError("Malformed PDF file could not be parsed safely") from exc
    elif ext in (".txt", ".json"):
        try:
            extracted_text = file_bytes.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise ValueError("Text/JSON upload must be valid UTF-8") from exc
    elif ext in (".png", ".jpg", ".jpeg"):
        # Check image header magic bytes so malformed binaries fail closed
        is_png = file_bytes.startswith(b"\x89PNG\r\n\x1a\n")
        is_jpg = file_bytes.startswith(b"\xff\xd8\xff")
        if not (is_png or is_jpg):
            raise ValueError("Malformed image file: invalid PNG/JPEG signature")
        extracted_text = image_transcript

    for pat in _INJECTION_PATTERNS:
        if pat.search(extracted_text):
            threat_flags.append(f"PROMPT_INJECTION:{pat.pattern}")

    if threat_flags:
        return QuarantineResult(
            passed=False,
            safe_filename=safe_name,
            extracted_text="",
            threat_flags=threat_flags,
            reason="Quarantined: suspected prompt-injection or hidden text detected. Document blocked from perception & ledger.",
        )

    return QuarantineResult(
        passed=True,
        safe_filename=safe_name,
        extracted_text=extracted_text,
        threat_flags=[],
        reason="Quarantine scan passed.",
    )
