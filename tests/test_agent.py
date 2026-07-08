from pathlib import Path

from claims_agent.router import analyze_file, analyze_text


ROOT = Path(__file__).resolve().parents[1]


def test_fast_track_sample():
    result = analyze_file(ROOT / "samples" / "auto_fast_track.txt")
    payload = result.to_assessment_json()

    assert payload["recommendedRoute"] == "Fast-track"
    assert payload["missingFields"] == []
    assert payload["extractedFields"]["estimatedDamage"] == 18000


def test_injury_claim_routes_to_specialist():
    result = analyze_file(ROOT / "samples" / "injury_claim.txt")

    assert result.recommended_route == "Specialist Queue"


def test_missing_fields_route_to_manual_review():
    result = analyze_file(ROOT / "samples" / "missing_fields.txt")

    assert result.recommended_route == "Manual review"
    assert "incidentTime" in result.missing_fields
    assert "initialEstimate" in result.missing_fields
    assert "thirdParties" not in result.missing_fields


def test_suspicious_description_routes_to_investigation():
    result = analyze_file(ROOT / "samples" / "suspicious_claim.txt")

    assert result.recommended_route == "Investigation Flag"


def test_output_shape_matches_assessment():
    result = analyze_text(
        """
        Policy Number: P-1
        Policyholder Name: Test User
        Effective Dates: 2026-01-01 to 2026-12-31
        Incident Date: 2026-07-01
        Incident Time: 10:00 AM
        Incident Location: Hyderabad
        Description: Small glass damage.
        Claimant: Test User
        Third Parties: Repair vendor
        Contact Details: test@example.com
        Asset Type: Car
        Asset ID: TS01AA0001
        Estimated Damage: 5000
        Claim Type: Auto
        Attachments: photo.jpg
        Initial Estimate: 5000
        """
    ).to_assessment_json()

    assert set(result) == {
        "extractedFields",
        "missingFields",
        "recommendedRoute",
        "reasoning",
    }
