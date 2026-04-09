from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from pathlib import Path
import os

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    gmail_query: str
    gmail_poll_seconds: int
    credentials_path: Path
    token_path: Path
    red_flag_config_path: Path
    downloads_dir: Path
    autofilled_dir: Path
    reports_dir: Path
    company_name: str
    signer_name: str
    signer_title: str
    effective_date: str


def load_settings() -> Settings:
    load_dotenv()

    effective_date = os.getenv("NDA_EFFECTIVE_DATE", "").strip() or date.today().isoformat()

    return Settings(
        gmail_query=os.getenv("GMAIL_QUERY", "is:unread has:attachment"),
        gmail_poll_seconds=int(os.getenv("GMAIL_POLL_SECONDS", "60")),
        credentials_path=Path("credentials.json"),
        token_path=Path("token.json"),
        red_flag_config_path=Path("config/red_flags.yaml"),
        downloads_dir=Path("data/downloads"),
        autofilled_dir=Path("data/autofilled"),
        reports_dir=Path("data/reports"),
        company_name=os.getenv("NDA_COMPANY_NAME", ""),
        signer_name=os.getenv("NDA_SIGNER_NAME", ""),
        signer_title=os.getenv("NDA_SIGNER_TITLE", ""),
        effective_date=effective_date,
    )
