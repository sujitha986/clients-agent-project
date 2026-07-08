from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from pypdf import PdfReader

from .models import MANDATORY_FIELDS


FIELD_PATTERNS = {
    "policyNumber": [r"policy\s*(?:number|no\.?|#)\s*[:\-]\s*(.+)"],
    "policyholderName": [r"policyholder\s*(?:name)?\s*[:\-]\s*(.+)"],
    "effectiveDates": [r"effective\s*dates?\s*[:\-]\s*(.+)", r"policy\s*period\s*[:\-]\s*(.+)"],
    "incidentDate": [r"incident\s*date\s*[:\-]\s*(.+)", r"date\s*of\s*loss\s*[:\-]\s*(.+)"],
    "incidentTime": [r"incident\s*time\s*[:\-]\s*(.+)", r"time\s*of\s*loss\s*[:\-]\s*(.+)"],
    "incidentLocation": [r"incident\s*location\s*[:\-]\s*(.+)", r"location\s*[:\-]\s*(.+)"],
    "incidentDescription": [r"(?:incident\s*)?description\s*[:\-]\s*(.+)", r"loss\s*description\s*[:\-]\s*(.+)"],
    "claimant": [r"claimant\s*[:\-]\s*(.+)"],
    "thirdParties": [r"third\s*part(?:y|ies)\s*[:\-]\s*(.+)"],
    "contactDetails": [r"contact\s*(?:details|info|information)?\s*[:\-]\s*(.+)"],
    "assetType": [r"asset\s*type\s*[:\-]\s*(.+)", r"vehicle\s*type\s*[:\-]\s*(.+)"],
    "assetId": [r"asset\s*(?:id|identifier)\s*[:\-]\s*(.+)", r"vehicle\s*(?:id|number|registration)\s*[:\-]\s*(.+)"],
    "estimatedDamage": [r"estimated\s*damage\s*[:\-]\s*(.+)", r"damage\s*estimate\s*[:\-]\s*(.+)"],
    "claimType": [r"claim\s*type\s*[:\-]\s*(.+)"],
    "attachments": [r"attachments?\s*[:\-]\s*(.+)", r"supporting\s*documents?\s*[:\-]\s*(.+)"],
    "initialEstimate": [r"initial\s*estimate\s*[:\-]\s*(.+)"],
}


def read_document(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix == ".txt":
        return path.read_text(encoding="utf-8")
    if suffix == ".pdf":
        return _read_pdf(path)
    raise ValueError(f"Unsupported file type: {path.suffix}. Use .txt or .pdf files.")


def extract_fields(text: str) -> dict[str, Any]:
    normalized_text = _join_continuation_lines(text)
    extracted: dict[str, Any] = {}

    for field_name, patterns in FIELD_PATTERNS.items():
        value = _first_match(normalized_text, patterns)
        extracted[field_name] = _normalize_value(field_name, value)

    return extracted


def find_missing_fields(extracted_fields: dict[str, Any]) -> list[str]:
    missing = []
    for field_name in MANDATORY_FIELDS:
        value = extracted_fields.get(field_name)
        if value is None or value == "" or value == []:
            missing.append(field_name)
    return missing


def _read_pdf(path: Path) -> str:
    reader = PdfReader(str(path))
    pages = []
    for page in reader.pages:
        pages.append(page.extract_text() or "")
    return "\n".join(pages)


def _join_continuation_lines(text: str) -> str:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    joined_lines = []
    current = ""

    field_start = re.compile(r"^[A-Za-z][A-Za-z\s]*(?:#|number|no\.?|id|type|date|time|location|description|details|estimate|attachments?)?\s*[:\-]", re.I)

    for line in lines:
        if field_start.search(line):
            if current:
                joined_lines.append(current)
            current = line
        elif current:
            current = f"{current} {line}"
        else:
            joined_lines.append(line)

    if current:
        joined_lines.append(current)

    return "\n".join(joined_lines)


def _first_match(text: str, patterns: list[str]) -> str | None:
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE | re.MULTILINE)
        if match:
            value = match.group(1).strip()
            return re.split(r"\n", value, maxsplit=1)[0].strip()
    return None


def _normalize_value(field_name: str, value: str | None) -> Any:
    if value is None:
        return None

    cleaned = value.strip().strip(" .")
    if cleaned.lower() in {"", "n/a", "na", "none", "not provided", "missing", "unknown"}:
        return None

    if field_name in {"estimatedDamage", "initialEstimate"}:
        return _parse_money(cleaned)

    if field_name == "thirdParties":
        if cleaned.lower() in {"no", "none", "not applicable"}:
            return ["None"]
        return [part.strip() for part in re.split(r",|;", cleaned) if part.strip()]

    if field_name == "attachments":
        if cleaned.lower() in {"no", "none", "not applicable"}:
            return None
        return [part.strip() for part in re.split(r",|;", cleaned) if part.strip()]

    return cleaned


def _parse_money(value: str) -> float | None:
    match = re.search(r"[\d,]+(?:\.\d+)?", value)
    if not match:
        return None
    return float(match.group(0).replace(",", ""))
