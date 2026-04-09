from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import base64

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/gmail.modify"]


@dataclass(frozen=True)
class GmailAttachment:
    filename: str
    data: bytes


@dataclass(frozen=True)
class GmailMessage:
    message_id: str
    subject: str
    from_header: str
    attachments: list[GmailAttachment]


class GmailClient:
    def __init__(self, credentials_path: Path, token_path: Path) -> None:
        self._credentials_path = credentials_path
        self._token_path = token_path
        self._service = self._build_service()

    def list_unread_messages(self, query: str) -> list[str]:
        response = (
            self._service.users()
            .messages()
            .list(userId="me", q=query)
            .execute()
        )
        messages = response.get("messages", [])
        return [m["id"] for m in messages]

    def get_message_with_attachments(self, message_id: str) -> GmailMessage:
        payload = (
            self._service.users()
            .messages()
            .get(userId="me", id=message_id, format="full")
            .execute()
        )

        headers = payload.get("payload", {}).get("headers", [])
        subject = _header_value(headers, "Subject")
        from_header = _header_value(headers, "From")

        parts = payload.get("payload", {}).get("parts", [])
        attachments = self._extract_attachments(message_id, parts)

        return GmailMessage(
            message_id=message_id,
            subject=subject,
            from_header=from_header,
            attachments=attachments,
        )

    def mark_message_read(self, message_id: str) -> None:
        (
            self._service.users()
            .messages()
            .modify(
                userId="me",
                id=message_id,
                body={"removeLabelIds": ["UNREAD"]},
            )
            .execute()
        )

    def _extract_attachments(self, message_id: str, parts: list[dict]) -> list[GmailAttachment]:
        collected: list[GmailAttachment] = []

        for part in parts:
            filename = part.get("filename") or ""
            body = part.get("body", {})

            if filename and body.get("attachmentId"):
                attachment_id = body["attachmentId"]
                attachment = (
                    self._service.users()
                    .messages()
                    .attachments()
                    .get(userId="me", messageId=message_id, id=attachment_id)
                    .execute()
                )
                data = base64.urlsafe_b64decode(attachment["data"].encode("utf-8"))
                collected.append(GmailAttachment(filename=filename, data=data))

            nested_parts = part.get("parts", [])
            if nested_parts:
                collected.extend(self._extract_attachments(message_id, nested_parts))

        return collected

    def _build_service(self):
        creds = None
        if self._token_path.exists():
            creds = Credentials.from_authorized_user_file(str(self._token_path), SCOPES)

        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(str(self._credentials_path), SCOPES)
                creds = flow.run_local_server(port=0)

            self._token_path.write_text(creds.to_json(), encoding="utf-8")

        return build("gmail", "v1", credentials=creds)


def _header_value(headers: list[dict], key: str) -> str:
    key_lower = key.lower()
    for header in headers:
        if (header.get("name") or "").lower() == key_lower:
            return header.get("value", "")
    return ""
