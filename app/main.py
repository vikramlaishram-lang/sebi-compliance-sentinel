from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from enum import Enum
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field


PRODUCT_NAME = "Compliance Sentinel"
PRODUCT_SUBTITLE = "Agentic AI for Regulatory Text-to-Operational Compliance in Securities Markets"
TRACK = "Agentic Compliance - From Regulatory Text to Operational Action"

MODEL_BOUNDARY_NOTE = (
    "The model extracts and explains. "
    "The policy/reviewer decides. "
    "The evidence verifies. "
    "The receipt proves."
)

CLAIM_BOUNDARY = (
    "This MVP does not determine legal compliance autonomously, does not replace legal or compliance judgment, "
    "does not activate obligations without review, and does not submit anything to SEBI. "
    "It uses selected public-style IA clause fixtures and mock compliance files for demonstration."
)

RECEIPTS: dict[str, dict[str, Any]] = {}


class ComplianceDecision(str, Enum):
    NO_OBLIGATION = "NO_OBLIGATION"
    CANDIDATE_OBLIGATION = "CANDIDATE_OBLIGATION"
    NEEDS_COMPLIANCE_REVIEW = "NEEDS_COMPLIANCE_REVIEW"
    COMPLIANCE_GAP = "COMPLIANCE_GAP"
    REMEDIATION_REQUIRED = "REMEDIATION_REQUIRED"
    AUDIT_READY = "AUDIT_READY"


class ComplianceRequest(BaseModel):
    request_id: str = Field(default="REQ-IA-0001")
    clause_id: str = Field(default="ia_client_onboarding_suitability_gap")
    message: str = Field(default="Assess selected IA clause against the mock client compliance file.")


DEMO_CASES: dict[str, dict[str, Any]] = {
    "ia_client_onboarding_suitability_gap": {
        "title": "Investment Adviser Client Onboarding Gap",
        "receipt_id": "CS-IA-0001",
        "source_type": "regulatory_text",
        "source_document": "Selected SEBI Investment Adviser regulatory corpus",
        "regulated_entity": "Investment Adviser",
        "scenario": "client_onboarding_risk_profile_suitability",
        "clause_text": (
            "For demonstration purposes, this selected Investment Adviser clause requires that client onboarding "
            "and advice records maintain KYC evidence, client risk profile, client consent, suitability basis, "
            "and advice record evidence before advice is treated as complete."
        ),
        "candidate_obligation": (
            "Maintain client risk profile and suitability evidence before advice is treated as complete."
        ),
        "operational_process": "client_onboarding",
        "operational_control": (
            "Do not mark onboarding or advice record as complete until risk profile questionnaire and suitability note are present."
        ),
        "required_evidence": [
            "kyc_record",
            "risk_profile_questionnaire",
            "client_consent",
            "suitability_note",
            "advice_record",
        ],
        "mock_compliance_file": {
            "kyc_record": "present",
            "risk_profile_questionnaire": "missing",
            "client_consent": "present",
            "suitability_note": "missing",
            "advice_record": "present",
        },
        "expected_decision": ComplianceDecision.COMPLIANCE_GAP.value,
        "expected_missing_evidence": [
            "risk_profile_questionnaire",
            "suitability_note",
        ],
    }
}


def canonical_hash(payload: dict[str, Any]) -> str:
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str)
    return "sha256:" + hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def segment_clause(case: dict[str, Any]) -> list[dict[str, str]]:
    return [
        {
            "segment_id": "SEG-001",
            "text": case["clause_text"],
            "purpose": "client onboarding and advice record evidence requirement",
        }
    ]


def extract_candidate_obligation(case: dict[str, Any]) -> dict[str, Any]:
    return {
        "status": ComplianceDecision.CANDIDATE_OBLIGATION.value,
        "obligation": case["candidate_obligation"],
        "regulated_entity": case["regulated_entity"],
        "operational_process": case["operational_process"],
        "review_gate": "compliance_officer_review_required",
    }


def check_evidence(case: dict[str, Any]) -> dict[str, Any]:
    evidence_status = case["mock_compliance_file"]
    missing = [
        evidence_name
        for evidence_name in case["required_evidence"]
        if evidence_status.get(evidence_name) != "present"
    ]

    return {
        "evidence_status": evidence_status,
        "missing_evidence": missing,
        "present_evidence": [
            evidence_name
            for evidence_name in case["required_evidence"]
            if evidence_status.get(evidence_name) == "present"
        ],
    }


def decide_compliance(evidence_check: dict[str, Any]) -> ComplianceDecision:
    if evidence_check["missing_evidence"]:
        return ComplianceDecision.COMPLIANCE_GAP
    return ComplianceDecision.AUDIT_READY


def build_remediation_tasks(case: dict[str, Any], missing_evidence: list[str]) -> list[dict[str, str]]:
    tasks: list[dict[str, str]] = []

    for evidence_name in missing_evidence:
        if evidence_name == "risk_profile_questionnaire":
            tasks.append(
                {
                    "task_id": "TASK-IA-001",
                    "missing_evidence": evidence_name,
                    "action": "Collect or update the client risk profile questionnaire.",
                    "owner": "compliance_officer",
                    "status": "OPEN",
                }
            )
        elif evidence_name == "suitability_note":
            tasks.append(
                {
                    "task_id": "TASK-IA-002",
                    "missing_evidence": evidence_name,
                    "action": "Prepare and attach the suitability note before advice record closure.",
                    "owner": "investment_adviser_compliance_team",
                    "status": "OPEN",
                }
            )
        else:
            tasks.append(
                {
                    "task_id": f"TASK-{evidence_name.upper()}",
                    "missing_evidence": evidence_name,
                    "action": f"Collect required evidence: {evidence_name}.",
                    "owner": "compliance_team",
                    "status": "OPEN",
                }
            )

    return tasks


def build_obligation_envelope(
    request: ComplianceRequest,
    case: dict[str, Any],
    candidate_obligation: dict[str, Any],
    evidence_check: dict[str, Any],
    decision: ComplianceDecision,
) -> dict[str, Any]:
    envelope = {
        "schema_version": "obligation_envelope.v0.1",
        "source_type": case["source_type"],
        "source_document": case["source_document"],
        "source_clause_id": request.clause_id,
        "regulated_entity": case["regulated_entity"],
        "scenario": case["scenario"],
        "candidate_obligation_status": candidate_obligation["status"],
        "obligation": candidate_obligation["obligation"],
        "operational_process": case["operational_process"],
        "operational_control": case["operational_control"],
        "required_evidence": case["required_evidence"],
        "evidence_status": evidence_check["evidence_status"],
        "missing_evidence": evidence_check["missing_evidence"],
        "decision": decision.value,
        "review_status": "PENDING_COMPLIANCE_REVIEW",
        "review_gate": "compliance_officer_review_required",
    }
    envelope["envelope_hash"] = canonical_hash(envelope)
    return envelope


def build_compliance_receipt(
    request: ComplianceRequest,
    case: dict[str, Any],
    obligation_envelope: dict[str, Any],
    remediation_tasks: list[dict[str, str]],
) -> dict[str, Any]:
    receipt = {
        "schema_version": "compliance_receipt.v0.1",
        "receipt_id": case["receipt_id"],
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "product": PRODUCT_NAME,
        "track": TRACK,
        "request_id": request.request_id,
        "source_clause_id": request.clause_id,
        "regulated_entity": case["regulated_entity"],
        "operational_process": case["operational_process"],
        "obligation": case["candidate_obligation"],
        "required_evidence": case["required_evidence"],
        "missing_evidence": obligation_envelope["missing_evidence"],
        "decision": obligation_envelope["decision"],
        "remediation_required": bool(remediation_tasks),
        "remediation_tasks": remediation_tasks,
        "review_status": obligation_envelope["review_status"],
        "obligation_envelope_hash": obligation_envelope["envelope_hash"],
        "model_boundary_note": MODEL_BOUNDARY_NOTE,
        "claim_boundary": CLAIM_BOUNDARY,
    }
    receipt["record_hash"] = canonical_hash(receipt)
    return receipt


def assess_clause(request: ComplianceRequest) -> dict[str, Any]:
    case = DEMO_CASES.get(request.clause_id)

    if case is None:
        raise HTTPException(status_code=404, detail="Unknown clause_id")

    segments = segment_clause(case)
    candidate_obligation = extract_candidate_obligation(case)
    evidence_check = check_evidence(case)
    decision = decide_compliance(evidence_check)
    remediation_tasks = build_remediation_tasks(case, evidence_check["missing_evidence"])

    obligation_envelope = build_obligation_envelope(
        request=request,
        case=case,
        candidate_obligation=candidate_obligation,
        evidence_check=evidence_check,
        decision=decision,
    )

    receipt = build_compliance_receipt(
        request=request,
        case=case,
        obligation_envelope=obligation_envelope,
        remediation_tasks=remediation_tasks,
    )

    RECEIPTS[receipt["receipt_id"]] = receipt

    return {
        "product": PRODUCT_NAME,
        "subtitle": PRODUCT_SUBTITLE,
        "track": TRACK,
        "request_id": request.request_id,
        "source_clause_id": request.clause_id,
        "regulated_entity": case["regulated_entity"],
        "scenario": case["scenario"],
        "clause_segments": segments,
        "candidate_obligation": candidate_obligation,
        "operational_control": case["operational_control"],
        "required_evidence": case["required_evidence"],
        "evidence_status": evidence_check["evidence_status"],
        "missing_evidence": evidence_check["missing_evidence"],
        "decision": decision.value,
        "reason": explain_decision(decision, evidence_check["missing_evidence"]),
        "remediation_required": bool(remediation_tasks),
        "remediation_tasks": remediation_tasks,
        "obligation_envelope": obligation_envelope,
        "receipt": receipt,
        "model_boundary_note": MODEL_BOUNDARY_NOTE,
    }


def explain_decision(decision: ComplianceDecision, missing_evidence: list[str]) -> str:
    if decision == ComplianceDecision.COMPLIANCE_GAP:
        return (
            "Required evidence is missing from the mock compliance file: "
            + ", ".join(missing_evidence)
            + ". The case must be remediated and reviewed by a compliance officer before being treated as audit-ready."
        )

    if decision == ComplianceDecision.AUDIT_READY:
        return "All required evidence is present in the mock compliance file. The case may proceed to compliance officer review."

    return "The clause requires compliance review before operational activation."


app = FastAPI(title=PRODUCT_NAME)


@app.get("/health")
def health() -> dict[str, str]:
    return {
        "status": "ok",
        "product": PRODUCT_NAME,
        "track": TRACK,
    }


@app.get("/demo-cases")
def demo_cases() -> list[dict[str, Any]]:
    return [
        {
            "clause_id": clause_id,
            "title": case["title"],
            "regulated_entity": case["regulated_entity"],
            "scenario": case["scenario"],
            "expected_decision": case["expected_decision"],
            "expected_receipt": case["receipt_id"],
        }
        for clause_id, case in DEMO_CASES.items()
    ]


@app.post("/assess")
def assess(request: ComplianceRequest) -> dict[str, Any]:
    return assess_clause(request)


@app.get("/receipts/{receipt_id}")
def get_receipt(receipt_id: str) -> dict[str, Any]:
    receipt = RECEIPTS.get(receipt_id)
    if receipt is None:
        raise HTTPException(status_code=404, detail="Receipt not found. Run /assess first.")
    return receipt


@app.get("/audit-view/{receipt_id}")
def audit_view(receipt_id: str) -> dict[str, Any]:
    receipt = RECEIPTS.get(receipt_id)
    if receipt is None:
        raise HTTPException(status_code=404, detail="Receipt not found. Run /assess first.")

    return {
        "receipt_id": receipt["receipt_id"],
        "regulated_entity": receipt["regulated_entity"],
        "operational_process": receipt["operational_process"],
        "obligation": receipt["obligation"],
        "decision": receipt["decision"],
        "missing_evidence": receipt["missing_evidence"],
        "remediation_required": receipt["remediation_required"],
        "remediation_tasks": receipt["remediation_tasks"],
        "review_status": receipt["review_status"],
        "obligation_envelope_hash": receipt["obligation_envelope_hash"],
        "record_hash": receipt["record_hash"],
        "model_boundary_note": receipt["model_boundary_note"],
        "claim_boundary": receipt["claim_boundary"],
    }


@app.get("/", response_class=HTMLResponse)
def home() -> str:
    return """
<!doctype html>
<html>
<head>
  <title>Compliance Sentinel</title>
  <style>
    body { font-family: Arial, sans-serif; max-width: 1150px; margin: 32px auto; line-height: 1.45; color: #222; }
    .hero { padding: 20px; border: 1px solid #ddd; border-radius: 12px; background: #fafafa; }
    .card { border: 1px solid #ccc; border-radius: 12px; padding: 16px; cursor: pointer; background: white; margin-top: 16px; }
    .card:hover { background: #f3f6ff; }
    textarea, select, input { width: 100%; padding: 10px; margin-top: 6px; margin-bottom: 12px; box-sizing: border-box; }
    button { padding: 10px 16px; cursor: pointer; border-radius: 8px; border: 1px solid #333; background: #fff; }
    pre { background: #111; color: #eee; padding: 16px; border-radius: 12px; overflow: auto; }
    .summary { margin-top: 20px; padding: 18px; border: 1px solid #ddd; border-radius: 12px; background: #fff; }
    .topline { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin: 14px 0; }
    .metric { border: 1px solid #ddd; border-radius: 10px; padding: 12px; background: #fafafa; }
    .metric .label { font-size: 0.85rem; color: #555; }
    .metric .value { font-size: 1.05rem; font-weight: bold; margin-top: 4px; }
    .panel { border: 1px solid #e0e0e0; border-radius: 10px; padding: 14px; background: #fcfcfc; margin-top: 14px; }
    .section-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-top: 16px; }
    .receipt-line { font-family: Consolas, monospace; font-size: 0.95rem; }
    .boundary { margin-top: 16px; padding: 12px; border-left: 4px solid #333; background: #f7f7f7; }
    .small { font-size: 0.9rem; color: #555; }
  </style>
</head>
<body>
  <div class="hero">
    <h1>Compliance Sentinel</h1>
    <p><strong>Subtitle:</strong> Agentic AI for Regulatory Text-to-Operational Compliance in Securities Markets</p>
    <p><strong>Track:</strong> Agentic Compliance - From Regulatory Text to Operational Action</p>
    <p>
      Compliance Sentinel does not turn SEBI regulations into chatbot answers. It turns regulatory text into
      governed, reviewable, evidence-linked compliance controls with receipts for obligation, evidence gap,
      remediation, and audit review.
    </p>
    <p><strong>Boundary:</strong> The model extracts and explains. The policy/reviewer decides. The evidence verifies. The receipt proves.</p>
  </div>

  <h2>Proof demo scenario</h2>
  <div class="card" onclick="selectCase()">
    <h3>Investment Adviser Client Onboarding Gap</h3>
    <p><strong>Clause:</strong> selected IA onboarding / risk profile / suitability evidence requirement</p>
    <p><strong>Expected decision:</strong> COMPLIANCE_GAP</p>
    <p><strong>Expected receipt:</strong> CS-IA-0001</p>
    <p><strong>Missing evidence:</strong> risk_profile_questionnaire, suitability_note</p>
  </div>

  <h2>Run assessment</h2>
  <label>Request ID</label>
  <input id="requestId" value="REQ-IA-0001" />

  <label>Clause ID</label>
  <select id="clauseId">
    <option value="ia_client_onboarding_suitability_gap">ia_client_onboarding_suitability_gap</option>
  </select>

  <label>Assessment message</label>
  <textarea id="message" rows="3">Assess selected IA clause against the mock client compliance file.</textarea>

  <button onclick="runAssess()">Generate Compliance Receipt</button>

  <div id="summary" class="summary" style="display:none;"></div>

  <h2>Raw JSON output</h2>
  <p class="small">Kept for technical reviewers. The summary above is the judge-facing view.</p>
  <pre id="output">Click the demo card, then generate the Compliance Receipt.</pre>

<script>
function selectCase() {
  document.getElementById("clauseId").value = "ia_client_onboarding_suitability_gap";
  document.getElementById("message").value = "Assess selected IA clause against the mock client compliance file.";
}

function labelize(text) {
  return String(text).replaceAll("_", " ").replace(/\\b\\w/g, c => c.toUpperCase());
}

function listItems(items) {
  if (!items || items.length === 0) {
    return "<li>None</li>";
  }
  return items.map(item => `<li>${item}</li>`).join("");
}

function taskItems(tasks) {
  if (!tasks || tasks.length === 0) {
    return "<li>No remediation task required</li>";
  }
  return tasks.map(task => `<li><strong>${task.task_id}</strong>: ${task.action} (${task.status})</li>`).join("");
}

function renderSummary(data) {
  const receipt = data.receipt || {};
  const envelope = data.obligation_envelope || {};

  const summaryHtml = `
    <h2>Compliance Assessment Summary</h2>

    <div class="topline">
      <div class="metric">
        <div class="label">Decision</div>
        <div class="value">${data.decision}</div>
      </div>
      <div class="metric">
        <div class="label">Regulated Entity</div>
        <div class="value">${data.regulated_entity}</div>
      </div>
      <div class="metric">
        <div class="label">Process</div>
        <div class="value">${labelize(envelope.operational_process)}</div>
      </div>
      <div class="metric">
        <div class="label">Receipt ID</div>
        <div class="value">${receipt.receipt_id}</div>
      </div>
    </div>

    <div class="panel">
      <h3>Candidate obligation</h3>
      <p>${data.candidate_obligation.obligation}</p>
      <p><strong>Operational control:</strong> ${data.operational_control}</p>
      <p><strong>Reason:</strong> ${data.reason}</p>
    </div>

    <div class="section-grid">
      <div class="panel">
        <h3>Required evidence</h3>
        <ul>${listItems(data.required_evidence)}</ul>
      </div>

      <div class="panel">
        <h3>Missing evidence</h3>
        <ul>${listItems(data.missing_evidence)}</ul>
      </div>
    </div>

    <div class="panel">
      <h3>Remediation tasks</h3>
      <ul>${taskItems(data.remediation_tasks)}</ul>
    </div>

    <div class="section-grid">
      <div class="panel">
        <h3>Obligation Envelope</h3>
        <p class="receipt-line"><strong>Envelope hash:</strong></p>
        <p class="receipt-line">${envelope.envelope_hash}</p>
      </div>

      <div class="panel">
        <h3>Compliance Receipt</h3>
        <p class="receipt-line"><strong>Receipt:</strong> ${receipt.receipt_id}</p>
        <p><strong>Review status:</strong> ${receipt.review_status}</p>
        <p class="receipt-line"><strong>Record hash:</strong></p>
        <p class="receipt-line">${receipt.record_hash}</p>
      </div>
    </div>

    <div class="boundary">
      <p><strong>Model boundary:</strong> ${data.model_boundary_note}</p>
      <p><strong>Claim boundary:</strong> ${receipt.claim_boundary}</p>
    </div>
  `;

  const summary = document.getElementById("summary");
  summary.innerHTML = summaryHtml;
  summary.style.display = "block";
}

async function runAssess() {
  const payload = {
    request_id: document.getElementById("requestId").value,
    clause_id: document.getElementById("clauseId").value,
    message: document.getElementById("message").value
  };

  const response = await fetch("/assess", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify(payload)
  });

  const data = await response.json();
  renderSummary(data);
  document.getElementById("output").textContent = JSON.stringify(data, null, 2);
}
</script>
</body>
</html>
"""


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)