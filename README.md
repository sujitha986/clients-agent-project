# Autonomous Insurance Claims Processing Agent

Lightweight FNOL processing agent for extracting claim details, validating mandatory fields, and routing claims to the correct workflow.

## Features

- Reads `.txt` and `.pdf` FNOL documents.
- Extracts policy, incident, involved party, asset, claim, attachment, and estimate details.
- Detects missing mandatory fields.
- Flags suspicious descriptions containing terms such as `fraud`, `inconsistent`, or `staged`.
- Routes claims using the assessment rules.
- Outputs JSON in the requested format.

## Routing Rules

- Estimated damage below 25000: `Fast-track`
- Any mandatory field missing: `Manual review`
- Suspicious description keywords: `Investigation Flag`
- Claim type is injury: `Specialist Queue`

Priority order is:

1. `Manual review`
2. `Investigation Flag`
3. `Specialist Queue`
4. `Fast-track`
5. `Standard Review`

Manual review is highest priority because incomplete claims should not be automatically processed.

## Project Structure

```text
claims_agent/
  claims_agent/
    __init__.py
    cli.py
    extractor.py
    models.py
    router.py
  samples/
    auto_fast_track.txt
    injury_claim.txt
    missing_fields.txt
    suspicious_claim.txt
  tests/
    test_agent.py
  README.md
  requirements.txt
```

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Run

Process one FNOL document:

```bash
python -m claims_agent.cli samples/auto_fast_track.txt
```

Process all sample documents:

```bash
python -m claims_agent.cli samples
```

Save output to a JSON file:

```bash
python -m claims_agent.cli samples --output results.json
```

## Run Tests

```bash
python -m pytest
```

## Output Format

```json
{
  "extractedFields": {},
  "missingFields": [],
  "recommendedRoute": "",
  "reasoning": ""
}
```

## Approach

The agent uses deterministic parsing rules and normalization so that the output is explainable and easy to review. It searches for common FNOL labels such as `Policy Number`, `Incident Date`, `Claim Type`, and `Initial Estimate`, then validates all mandatory fields before applying the routing logic.

PDF support is included through `pypdf`. If a PDF cannot be read, the agent returns a clear error instead of silently producing unreliable output.
