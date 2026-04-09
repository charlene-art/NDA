from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
import json

from app.autofill import autofill_document
from app.config import Settings
from app.gmail_client import GmailClient
from app.nda_detector import is_likely_nda, supported_nda_file
from app.red_flag_scanner import load_rules, scan_for_red_flags
from app.text_extract import extract_text


@dataclass
class NdaResult:
    message_id: str
    subject: str
    sender: str
    attachment: str
    detected_as_nda: bool
    red_flags: list[dict]
    autofill_performed: bool
    output_file: str | None
    processed_at: str


class NdaWorkflow:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.gmail = GmailClient(settings.credentials_path, settings.token_path)
        self.rules = load_rules(settings.red_flag_config_path)
        self.profile_values = {
            "company_name": settings.company_name,
            "signer_name": settings.signer_name,
            "signer_title": settings.signer_title,
            "effective_date": settings.effective_date,
        }

        settings.downloads_dir.mkdir(parents=True, exist_ok=True)
        settings.autofilled_dir.mkdir(parents=True, exist_ok=True)
        settings.reports_dir.mkdir(parents=True, exist_ok=True)

    def run_once(self) -> list[NdaResult]:
        results: list[NdaResult] = []

        message_ids = self.gmail.list_unread_messages(self.settings.gmail_query)
        for message_id in message_ids:
            message = self.gmail.get_message_with_attachments(message_id)

            for attachment in message.attachments:
                saved_path = self._save_attachment(message_id, attachment.filename, attachment.data)
                if not supported_nda_file(saved_path):
                    continue

                text = extract_text(saved_path)
                detected_as_nda = is_likely_nda(attachment.filename, text)
                if not detected_as_nda:
                    continue

                red_flags = scan_for_red_flags(text, self.rules)
                output_file = None
                autofilled = False

                if not red_flags:
                    autofill_name = f"{saved_path.stem}.autofilled{saved_path.suffix}"
                    output_path = self.settings.autofilled_dir / autofill_name
                    autofilled = autofill_document(saved_path, output_path, self.profile_values)
                    if autofilled:
                        output_file = str(output_path)

                result = NdaResult(
                    message_id=message_id,
                    subject=message.subject,
                    sender=message.from_header,
                    attachment=attachment.filename,
                    detected_as_nda=detected_as_nda,
                    red_flags=[asdict(flag) for flag in red_flags],
                    autofill_performed=autofilled,
                    output_file=output_file,
                    processed_at=datetime.now(timezone.utc).isoformat(),
                )
                self._write_report(result)
                results.append(result)

            self.gmail.mark_message_read(message_id)

        return results

    def _save_attachment(self, message_id: str, filename: str, data: bytes) -> Path:
        safe_name = filename.replace("/", "_").replace("\\", "_")
        path = self.settings.downloads_dir / f"{message_id}_{safe_name}"
        path.write_bytes(data)
        return path

    def _write_report(self, result: NdaResult) -> None:
        report_path = self.settings.reports_dir / f"{result.message_id}_{_safe_stem(result.attachment)}.json"
        report_path.write_text(json.dumps(asdict(result), indent=2), encoding="utf-8")


def _safe_stem(filename: str) -> str:
    return filename.replace("/", "_").replace("\\", "_").replace(" ", "_")
