"""Server-side configuration for Paytm Bahi-Sakshi (demo-only)."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

from backend.app.policy_z3.rules import POLICY_VERSION

BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env", override=False)
DATA_DIR = BASE_DIR / "data"
DEMO_ASSETS_DIR = BASE_DIR / "demo_assets"


@dataclass(frozen=True)
class Settings:
    app_name: str = "DukaanTrace (Merchant Evidence Demo)"
    app_version: str = "0.1.0-demo"
    db_path: Path = Path(os.getenv("BAHI_DB_PATH", str(DATA_DIR / "bahi_sakshi.db")))
    max_upload_bytes: int = 5 * 1024 * 1024  # 5 MB
    allowed_upload_extensions: tuple[str, ...] = (".pdf", ".png", ".jpg", ".jpeg", ".json", ".txt")
    policy_version: str = POLICY_VERSION
    verification_origin: str = os.getenv("BAHI_VERIFICATION_ORIGIN", "").rstrip("/")
    # Server-side dossier approval permits expire quickly; the browser never holds a
    # reusable public approval hash.
    approval_permit_ttl_seconds: int = int(os.getenv("BAHI_APPROVAL_TTL_SECONDS", "600"))
    # Hard ceiling on what any third-party model may receive, after PII redaction.
    external_inference_max_chars: int = int(os.getenv("BAHI_EXTERNAL_INFERENCE_MAX_CHARS", "1600"))
    demo_mode: bool = True
    # Optional external provider keys (server-side only; offline demo adapters used when unset)
    gemini_api_key_configured: bool = bool(os.getenv("GEMINI_API_KEY"))
    sarvam_api_key_configured: bool = bool(os.getenv("SARVAM_API_KEY"))


settings = Settings()
