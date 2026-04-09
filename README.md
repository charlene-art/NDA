# Gmail NDA Auto-Review and Auto-Fill

This repository provides a practical starter system that:

1. Connects to Gmail using OAuth.
2. Watches unread emails with attachments.
3. Detects likely NDA files.
4. Scans NDA content for configurable red flags.
5. Auto-fills NDA fields when no red flags are found.

## What this system does

- **Ingestion**: pulls unread Gmail messages with attachments.
- **Detection**: treats PDF/DOCX/TXT attachments with NDA-like names/content as NDA candidates.
- **Red flag scan**: checks extracted text against rules in `config/red_flags.yaml`.
- **Auto-fill**:
  - **DOCX**: replaces placeholders like `{{COMPANY_NAME}}`.
  - **PDF form**: fills AcroForm fields (if present), e.g. `company_name`, `signer_name`.
- **Outputs**:
  - Copies all downloaded attachments into `data/downloads/`.
  - Writes auto-filled files to `data/autofilled/`.
  - Writes a JSON report for each processed NDA to `data/reports/`.

## Important legal note

This tool is an automation helper, **not legal advice**. Red-flag checks are pattern-based and can miss nuanced legal issues. You should have counsel review templates and final agreements.

## Quick start

### 1) Install dependencies

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2) Configure environment

```bash
cp .env.example .env
```

Edit `.env` with your values.

### 3) Set up Gmail API credentials

1. Open Google Cloud Console and create/select a project.
2. Enable **Gmail API**.
3. Create OAuth client credentials (Desktop app).
4. Download JSON and save as `credentials.json` in repo root.

On first run, a browser flow will ask you to authorize Gmail access. A token file `token.json` will be saved for reuse.

### 4) Set NDA profile data

Set these in `.env`:

- `NDA_COMPANY_NAME`
- `NDA_SIGNER_NAME`
- `NDA_SIGNER_TITLE`
- `NDA_EFFECTIVE_DATE` (optional; defaults to today if empty)

### 5) Run once (recommended first)

```bash
python -m app.main --run-once
```

### 6) Run continuously

```bash
python -m app.main --poll-seconds 60
```

## How placeholder filling works

### DOCX placeholders

In your NDA template, include placeholders like:

- `{{COMPANY_NAME}}`
- `{{SIGNER_NAME}}`
- `{{SIGNER_TITLE}}`
- `{{EFFECTIVE_DATE}}`

The script replaces these with your configured values.

### PDF forms

If the PDF has fillable form fields, the script maps these names:

- `company_name`
- `signer_name`
- `signer_title`
- `effective_date`

If your field names differ, update `app/autofill.py`.

## Red-flag rules

Rules are in `config/red_flags.yaml`.

Each rule has:

- `id`: stable identifier
- `description`: human-friendly explanation
- `pattern`: case-insensitive regex pattern

If any rule matches, the NDA is flagged and not auto-filled.

## Gmail query behavior

By default, query is:

```text
is:unread has:attachment
```

You can customize in `.env` via `GMAIL_QUERY` (for example: `label:nda is:unread has:attachment`).

## Project structure

```text
app/
  main.py
  workflow.py
  gmail_client.py
  nda_detector.py
  text_extract.py
  red_flag_scanner.py
  autofill.py
  config.py
config/
  red_flags.yaml
tests/
  test_red_flag_scanner.py
```

## Running tests

```bash
pytest -q
```

## Future improvements

- Add LLM-assisted legal clause classification.
- Send Slack/Teams notifications for flagged NDAs.
- Add signature workflow integration (DocuSign, Dropbox Sign).
- Add human-in-the-loop approval before sending filled documents.
