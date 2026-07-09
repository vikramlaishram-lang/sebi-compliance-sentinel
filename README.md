# Compliance Sentinel

Agentic AI for Regulatory Text-to-Operational Compliance in Securities Markets.

## Track

Agentic Compliance - From Regulatory Text to Operational Action

## Core product line

Compliance Sentinel does not turn SEBI regulations into chatbot answers. It turns regulatory text into governed, reviewable, evidence-linked compliance controls with receipts for every obligation, evidence gap, remediation action, and audit decision.

## Core idea

Compliance Sentinel is a bounded agentic AI compliance workflow engine that converts selected SEBI regulatory text into structured, reviewable, evidence-linked compliance actions for securities-market intermediaries.

The MVP focuses on Investment Advisers and a selected clause fixture around client onboarding, risk profiling, suitability evidence, consent, and advice record maintenance.

## Core mechanism

SEBI Regulatory Text
-> Candidate Obligation Extraction
-> Operational Control Mapping
-> Evidence Requirement Mapping
-> Mock Compliance File Check
-> Policy / Reviewer Decision
-> Remediation Task
-> Compliance Receipt

Short version:

Regulatory Text
-> Obligation
-> Control
-> Evidence
-> Gap Check
-> Decision
-> Remediation
-> Receipt

## MVP scope

Regulated entity:
Investment Adviser

Corpus:
Selected SEBI Investment Adviser regulatory clause fixture

Scenario:
Client onboarding, risk profiling, suitability evidence, consent, and advice record maintenance

Primary artifacts:
Obligation Envelope
Compliance Receipt

Demo decision:
COMPLIANCE_GAP

Demo receipt:
CS-IA-0001

## Proof demo scenario

Input:
Selected Investment Adviser clause fixture related to client onboarding, risk profiling, suitability, consent, and record maintenance.

System extracts:
Investment Adviser must maintain client risk profile and suitability evidence before advice is treated as complete.

Operational process:
client_onboarding

Required evidence:
- kyc_record
- risk_profile_questionnaire
- client_consent
- suitability_note
- advice_record

Mock compliance file:
- kyc_record: present
- risk_profile_questionnaire: missing
- client_consent: present
- suitability_note: missing
- advice_record: present

Decision:
COMPLIANCE_GAP

Reason:
Required risk-profile and suitability evidence are missing.

Action:
Create remediation tasks and route to compliance officer review.

Receipt:
CS-IA-0001

## Boundary

The model extracts and explains.
The policy/reviewer decides.
The evidence verifies.
The receipt proves.

## What AI may do

- Clause interpretation
- Candidate obligation extraction
- Plain-language explanation
- Mapping suggestion
- Receipt summarisation

## What AI must not do

- Determine legal compliance autonomously
- Replace compliance officer judgment
- Activate obligations without review
- Approve final compliance status alone
- Submit anything to SEBI

## Technology stack

Backend:
Python FastAPI

Demo interface:
Browser-based HTML interface served through FastAPI

Decision logic:
Deterministic evidence gap checker and compliance decision engine

Data:
Selected IA clause fixture and mock client compliance file

Governance artifacts:
Obligation Envelope
Compliance Receipt
Hash-linked record fields

Testing:
Pytest test suite and smoke-demo script

## API endpoints

- GET /health
- GET /demo-cases
- POST /assess
- GET /receipts/{receipt_id}
- GET /audit-view/{receipt_id}

## Windows quickstart without activation

Run from the repository root:

python -m venv .venv

.\.venv\Scripts\python.exe -m pip install -e ".[dev]"

.\.venv\Scripts\python.exe -m pytest -q

.\.venv\Scripts\python.exe scripts\smoke_demo.py

.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload

Then open:

http://127.0.0.1:8000/

## Expected smoke output

SMOKE_DEMO_PASS: true
HEALTH_OK: true
IA_GAP_DECISION: COMPLIANCE_GAP
REMEDIATION_REQUIRED: true
RECEIPT_ID: CS-IA-0001
RECEIPTS_INCLUDE_MODEL_BOUNDARY: true

## Claim boundary

This MVP does not determine legal compliance autonomously, does not replace legal or compliance judgment, does not activate obligations without review, and does not submit anything to SEBI.

It uses selected public-style IA clause fixtures and mock compliance files for demonstration.

## Product status

COMPLIANCE_SENTINEL_MVP_BOOTSTRAP_TARGET