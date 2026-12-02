
import json

from incident_manager import create_incident, approve_remediation


def test_create_incident(tmp_path, monkeypatch):
    monkeypatch.setattr(
        "incident_manager.INCIDENT_DIRECTORY",
        str(tmp_path),
    )

    diagnostics = {
        "top_processes": [
            {"name": "python", "cpu_percent": 45.0}
        ]
    }

    filename, incident = create_incident(
        metric="CPU",
        observed_value=45.0,
        threshold=8.66,
        diagnostics=diagnostics,
    )

    assert incident["metric"] == "CPU"
    assert incident["observed_value"] == 45.0
    assert incident["threshold"] == 8.66
    assert incident["remediation_status"] == "PENDING_HUMAN_APPROVAL"

    with open(filename, "r") as report_file:
        saved_incident = json.load(report_file)

    assert saved_incident["incident_id"] == incident["incident_id"]


def test_incident_ids_are_unique(tmp_path, monkeypatch):
    monkeypatch.setattr(
        "incident_manager.INCIDENT_DIRECTORY",
        str(tmp_path),
    )

    first = create_incident("CPU", 45.0, 8.66, {})
    second = create_incident("CPU", 46.0, 8.66, {})

    assert first[1]["incident_id"] != second[1]["incident_id"]


def test_approve_remediation(tmp_path, monkeypatch):
    monkeypatch.setattr(
        "incident_manager.INCIDENT_DIRECTORY",
        str(tmp_path),
    )

    filename, _ = create_incident("CPU", 45.0, 8.66, {})

    result = approve_remediation(filename, approved=True)

    with open(filename, "r") as report_file:
        incident = json.load(report_file)

    assert incident["remediation_status"] == "APPROVED"
    assert incident["approval_decision"] == "Human approval granted"
    assert "Remediation approved" in result
    assert "No system changes performed" in result


def test_reject_remediation(tmp_path, monkeypatch):
    monkeypatch.setattr(
        "incident_manager.INCIDENT_DIRECTORY",
        str(tmp_path),
    )

    filename, _ = create_incident("CPU", 45.0, 8.66, {})

    result = approve_remediation(filename, approved=False)

    with open(filename, "r") as report_file:
        incident = json.load(report_file)

    assert incident["remediation_status"] == "REJECTED"
    assert incident["approval_decision"] == "Human approval denied"
    assert "Remediation rejected" in result
    assert "No system changes performed" in result

def test_create_incident_contains_required_fields(tmp_path, monkeypatch):
    import json
    from incident_manager import create_incident

    monkeypatch.setattr(
        "incident_manager.INCIDENT_DIRECTORY",
        str(tmp_path),
    )

    diagnostics = {
        "top_processes": [],
    }

    filename, incident = create_incident(
        metric="CPU",
        observed_value=95.0,
        threshold=80.0,
        diagnostics=diagnostics,
    )

    required_fields = [
        "incident_id",
        "timestamp",
        "metric",
        "observed_value",
        "threshold",
        "severity",
        "status",
        "recommended_action",
        "remediation_status",
        "diagnostics",
    ]

    for field in required_fields:
        assert field in incident

    with open(filename, "r") as report_file:
        saved_incident = json.load(report_file)

    assert saved_incident == incident

def test_create_incident_has_correct_initial_status(tmp_path, monkeypatch):
    from incident_manager import create_incident

    monkeypatch.setattr(
        "incident_manager.INCIDENT_DIRECTORY",
        str(tmp_path),
    )

    _, incident = create_incident(
        metric="CPU",
        observed_value=95.0,
        threshold=80.0,
        diagnostics={"top_processes": []},
    )

    assert incident["severity"] == "HIGH"
    assert incident["status"] == "ACTION_REQUIRED"
    assert incident["remediation_status"] == "PENDING_HUMAN_APPROVAL"

def test_rejected_remediation_is_saved_to_file(tmp_path, monkeypatch):
    import json
    from incident_manager import create_incident, approve_remediation

    monkeypatch.setattr(
        "incident_manager.INCIDENT_DIRECTORY",
        str(tmp_path),
    )

    filename, _ = create_incident(
        metric="CPU",
        observed_value=95.0,
        threshold=80.0,
        diagnostics={"top_processes": []},
    )

    approve_remediation(filename, approved=False)

    with open(filename, "r") as report_file:
        saved_incident = json.load(report_file)

    assert saved_incident["remediation_status"] == "REJECTED"
    assert saved_incident["approval_decision"] == "Human approval denied"
    assert "approval_timestamp" in saved_incident

def test_approved_remediation_is_saved_to_file(tmp_path, monkeypatch):
    import json
    from incident_manager import create_incident, approve_remediation

    monkeypatch.setattr(
        "incident_manager.INCIDENT_DIRECTORY",
        str(tmp_path),
    )

    filename, _ = create_incident(
        metric="CPU",
        observed_value=95.0,
        threshold=80.0,
        diagnostics={"top_processes": []},
    )

    approve_remediation(filename, approved=True)

    with open(filename, "r") as report_file:
        saved_incident = json.load(report_file)

    assert saved_incident["remediation_status"] == "APPROVED"
    assert saved_incident["approval_decision"] == "Human approval granted"
    assert "approval_timestamp" in saved_incident

def test_approved_remediation_does_not_claim_system_changes(
    tmp_path, monkeypatch
):
    from incident_manager import create_incident, approve_remediation

    monkeypatch.setattr(
        "incident_manager.INCIDENT_DIRECTORY",
        str(tmp_path),
    )

    filename, _ = create_incident(
        metric="CPU",
        observed_value=95.0,
        threshold=80.0,
        diagnostics={"top_processes": []},
    )

    result = approve_remediation(filename, approved=True)

    assert result == (
        "Remediation approved. No system changes performed."
    )

def test_rejected_remediation_does_not_claim_system_changes(
    tmp_path, monkeypatch
):
    from incident_manager import create_incident, approve_remediation

    monkeypatch.setattr(
        "incident_manager.INCIDENT_DIRECTORY",
        str(tmp_path),
    )

    filename, _ = create_incident(
        metric="CPU",
        observed_value=95.0,
        threshold=80.0,
        diagnostics={"top_processes": []},
    )

    result = approve_remediation(filename, approved=False)

    assert result == (
        "Remediation rejected. No system changes performed."
    )
