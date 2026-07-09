# Compliance Sentinel Demo Walkthrough

## Demo goal

Show that Compliance Sentinel converts selected SEBI Investment Adviser regulatory text into:

Candidate obligation
-> required evidence
-> mock compliance file check
-> compliance gap decision
-> remediation task
-> Compliance Receipt

## Demo case

Case ID:
ia_client_onboarding_suitability_gap

Regulated entity:
Investment Adviser

Scenario:
client_onboarding_risk_profile_suitability

Expected decision:
COMPLIANCE_GAP

Expected receipt:
CS-IA-0001

## Demo flow

1. Open the browser demo at http://127.0.0.1:8000/

2. Click the demo card:
Investment Adviser Client Onboarding Gap

3. Click:
Generate Compliance Receipt

4. Confirm output shows:

- Decision: COMPLIANCE_GAP
- Missing evidence: risk_profile_questionnaire, suitability_note
- Remediation tasks: TASK-IA-001, TASK-IA-002
- Receipt: CS-IA-0001
- Obligation Envelope hash
- Compliance Receipt record hash
- Model boundary note
- Claim boundary

## Explanation script

Compliance Sentinel is not a chatbot for SEBI regulations. It is a governed compliance workflow engine.

The system starts with a selected Investment Adviser clause fixture. It extracts a candidate obligation, maps the obligation to client onboarding, identifies required evidence, checks a mock client compliance file, detects missing risk profile and suitability evidence, generates remediation tasks, and creates a Compliance Receipt.

The model extracts and explains.
The policy/reviewer decides.
The evidence verifies.
The receipt proves.

## Do not say

- This replaces compliance officers.
- This determines SEBI compliance autonomously.
- This fully interprets SEBI law.
- This submits anything to SEBI.
- This uses real client records.

## Say instead

- Candidate obligation
- Compliance officer review
- Mock compliance file
- Evidence gap detection
- Remediation task
- Compliance Receipt
- Audit-friendly review