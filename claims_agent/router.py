from __future__ import annotations

from .extractor import extract_fields, find_missing_fields, read_document
from .models import ClaimAnalysis


SUSPICIOUS_TERMS = ("fraud", "inconsistent", "staged")


def analyze_text(text: str) -> ClaimAnalysis:
    extracted_fields = extract_fields(text)
    missing_fields = find_missing_fields(extracted_fields)
    route, reasoning = route_claim(extracted_fields, missing_fields)

    return ClaimAnalysis(
        extracted_fields=extracted_fields,
        missing_fields=missing_fields,
        recommended_route=route,
        reasoning=reasoning,
    )


def analyze_file(path):
    return analyze_text(read_document(path))


def route_claim(extracted_fields: dict, missing_fields: list[str]) -> tuple[str, str]:
    description = str(extracted_fields.get("incidentDescription") or "").lower()
    claim_type = str(extracted_fields.get("claimType") or "").lower()
    estimated_damage = extracted_fields.get("estimatedDamage")

    if missing_fields:
        return (
            "Manual review",
            "One or more mandatory fields are missing, so the claim requires human review before routing.",
        )

    matched_terms = [term for term in SUSPICIOUS_TERMS if term in description]
    if matched_terms:
        return (
            "Investigation Flag",
            f"The incident description contains suspicious keyword(s): {', '.join(matched_terms)}.",
        )

    if claim_type == "injury":
        return (
            "Specialist Queue",
            "The claim type is injury, which requires handling by a specialist queue.",
        )

    if isinstance(estimated_damage, (int, float)) and estimated_damage < 25000:
        return (
            "Fast-track",
            "Estimated damage is below 25000 and all mandatory fields are present.",
        )

    return (
        "Standard Review",
        "All mandatory fields are present, but the claim does not qualify for fast-track or specialist routing.",
    )
