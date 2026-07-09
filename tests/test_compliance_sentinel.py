from fastapi.testclient import TestClient

from app.main import MODEL_BOUNDARY_NOTE, app


client = TestClient(app)


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert payload["product"] == "Compliance Sentinel"


def test_demo_cases() -> None:
    response = client.get("/demo-cases")
    assert response.status_code == 200
    payload = response.json()
    assert len(payload) == 1
    assert payload[0]["expected_decision"] == "COMPLIANCE_GAP"
    assert payload[0]["expected_receipt"] == "CS-IA-0001"


def test_assess_ia_client_onboarding_gap() -> None:
    response = client.post(
        "/assess",
        json={
            "request_id": "REQ-IA-0001",
            "clause_id": "ia_client_onboarding_suitability_gap",
            "message": "Assess selected IA clause against the mock client compliance file.",
        },
    )

    assert response.status_code == 200
    payload = response.json()

    assert payload["regulated_entity"] == "Investment Adviser"
    assert payload["decision"] == "COMPLIANCE_GAP"
    assert payload["remediation_required"] is True
    assert payload["receipt"]["receipt_id"] == "CS-IA-0001"
    assert payload["model_boundary_note"] == MODEL_BOUNDARY_NOTE


def test_obligation_envelope_contains_required_fields() -> None:
    response = client.post(
        "/assess",
        json={
            "request_id": "REQ-IA-0001",
            "clause_id": "ia_client_onboarding_suitability_gap",
            "message": "Assess selected IA clause against the mock client compliance file.",
        },
    )

    envelope = response.json()["obligation_envelope"]

    assert envelope["schema_version"] == "obligation_envelope.v0.1"
    assert envelope["regulated_entity"] == "Investment Adviser"
    assert envelope["candidate_obligation_status"] == "CANDIDATE_OBLIGATION"
    assert envelope["decision"] == "COMPLIANCE_GAP"
    assert envelope["review_status"] == "PENDING_COMPLIANCE_REVIEW"
    assert envelope["envelope_hash"].startswith("sha256:")


def test_missing_evidence_detected() -> None:
    response = client.post(
        "/assess",
        json={
            "request_id": "REQ-IA-0001",
            "clause_id": "ia_client_onboarding_suitability_gap",
            "message": "Assess selected IA clause against the mock client compliance file.",
        },
    )

    missing = response.json()["missing_evidence"]

    assert "risk_profile_questionnaire" in missing
    assert "suitability_note" in missing


def test_remediation_tasks_generated() -> None:
    response = client.post(
        "/assess",
        json={
            "request_id": "REQ-IA-0001",
            "clause_id": "ia_client_onboarding_suitability_gap",
            "message": "Assess selected IA clause against the mock client compliance file.",
        },
    )

    tasks = response.json()["remediation_tasks"]

    assert len(tasks) == 2
    assert {task["task_id"] for task in tasks} == {"TASK-IA-001", "TASK-IA-002"}


def test_receipt_lookup_after_assess() -> None:
    assess_response = client.post(
        "/assess",
        json={
            "request_id": "REQ-IA-0001",
            "clause_id": "ia_client_onboarding_suitability_gap",
            "message": "Assess selected IA clause against the mock client compliance file.",
        },
    )

    receipt_id = assess_response.json()["receipt"]["receipt_id"]
    receipt_response = client.get(f"/receipts/{receipt_id}")

    assert receipt_response.status_code == 200
    assert receipt_response.json()["receipt_id"] == receipt_id
    assert receipt_response.json()["record_hash"].startswith("sha256:")


def test_audit_view_after_assess() -> None:
    assess_response = client.post(
        "/assess",
        json={
            "request_id": "REQ-IA-0001",
            "clause_id": "ia_client_onboarding_suitability_gap",
            "message": "Assess selected IA clause against the mock client compliance file.",
        },
    )

    receipt_id = assess_response.json()["receipt"]["receipt_id"]
    audit_response = client.get(f"/audit-view/{receipt_id}")

    assert audit_response.status_code == 200
    payload = audit_response.json()

    assert payload["receipt_id"] == receipt_id
    assert payload["decision"] == "COMPLIANCE_GAP"
    assert payload["remediation_required"] is True
    assert payload["claim_boundary"]


def test_unknown_clause_returns_404() -> None:
    response = client.post(
        "/assess",
        json={
            "request_id": "REQ-IA-9999",
            "clause_id": "unknown_clause",
            "message": "Unknown clause.",
        },
    )

    assert response.status_code == 404


def test_home_page_mentions_compliance_sentinel() -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert "Compliance Sentinel" in response.text
    assert "COMPLIANCE_GAP" in response.text
    assert "CS-IA-0001" in response.text
    assert "The model extracts and explains" in response.text