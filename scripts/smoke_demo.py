from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def main() -> None:
    health = client.get("/health")
    health_ok = health.status_code == 200 and health.json()["status"] == "ok"

    response = client.post(
        "/assess",
        json={
            "request_id": "REQ-IA-0001",
            "clause_id": "ia_client_onboarding_suitability_gap",
            "message": "Assess selected IA clause against the mock client compliance file.",
        },
    )

    payload = response.json()
    decision = payload["decision"]
    receipt = payload["receipt"]
    missing = payload["missing_evidence"]

    smoke_pass = (
        health_ok
        and response.status_code == 200
        and decision == "COMPLIANCE_GAP"
        and payload["remediation_required"] is True
        and receipt["receipt_id"] == "CS-IA-0001"
        and "risk_profile_questionnaire" in missing
        and "suitability_note" in missing
        and bool(receipt.get("model_boundary_note"))
    )

    print(f"SMOKE_DEMO_PASS: {str(smoke_pass).lower()}")
    print(f"HEALTH_OK: {str(health_ok).lower()}")
    print(f"IA_GAP_DECISION: {decision}")
    print(f"REMEDIATION_REQUIRED: {str(payload['remediation_required']).lower()}")
    print(f"RECEIPT_ID: {receipt['receipt_id']}")
    print(f"RECEIPTS_INCLUDE_MODEL_BOUNDARY: {str(bool(receipt.get('model_boundary_note'))).lower()}")

    if not smoke_pass:
        raise SystemExit(1)


if __name__ == "__main__":
    main()