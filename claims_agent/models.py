from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


MANDATORY_FIELDS = [
    "policyNumber",
    "policyholderName",
    "effectiveDates",
    "incidentDate",
    "incidentTime",
    "incidentLocation",
    "incidentDescription",
    "claimant",
    "thirdParties",
    "contactDetails",
    "assetType",
    "assetId",
    "estimatedDamage",
    "claimType",
    "attachments",
    "initialEstimate",
]


@dataclass
class ClaimAnalysis:
    extracted_fields: dict[str, Any] = field(default_factory=dict)
    missing_fields: list[str] = field(default_factory=list)
    recommended_route: str = ""
    reasoning: str = ""

    def to_assessment_json(self) -> dict[str, Any]:
        return {
            "extractedFields": self.extracted_fields,
            "missingFields": self.missing_fields,
            "recommendedRoute": self.recommended_route,
            "reasoning": self.reasoning,
        }
