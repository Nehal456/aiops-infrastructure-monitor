
import json
import os
import uuid
from datetime import datetime


INCIDENT_DIRECTORY = "incidents"


def create_incident(metric, observed_value, threshold, diagnostics):
    """Create and save a structured incident report with a unique ID."""

    os.makedirs(INCIDENT_DIRECTORY, exist_ok=True)

    timestamp = datetime.now()

    # Generate a unique incident identifier
    unique_id = uuid.uuid4().hex[:8]

    incident = {
        "incident_id": (
            f"{timestamp.strftime('INC-%Y%m%d-%H%M%S')}-{unique_id}"
        ),
        "timestamp": timestamp.isoformat(timespec="seconds"),
        "metric": metric,
        "observed_value": observed_value,
        "threshold": threshold,
        "severity": "HIGH",
        "status": "ACTION_REQUIRED",
        "recommended_action": (
            "Review diagnostic evidence and investigate "
            "the processes contributing to abnormal resource usage."
        ),
        "remediation_status": "PENDING_HUMAN_APPROVAL",
        "diagnostics": diagnostics,
    }

    filename = os.path.join(
        INCIDENT_DIRECTORY,
        f"{incident['incident_id']}.json"
    )

    with open(filename, "w") as report_file:
        json.dump(incident, report_file, indent=4)

    return filename, incident


def approve_remediation(filename, approved=False):
    """Record a human approval decision for an incident."""

    with open(filename, "r") as report_file:
        incident = json.load(report_file)

    if not approved:
        incident["remediation_status"] = "REJECTED"
        incident["approval_decision"] = "Human approval denied"
        incident["approval_timestamp"] = datetime.now().isoformat(
            timespec="seconds"
        )

        with open(filename, "w") as report_file:
            json.dump(incident, report_file, indent=4)

        return "Remediation rejected. No system changes performed."

    incident["remediation_status"] = "APPROVED"
    incident["approval_decision"] = "Human approval granted"
    incident["approval_timestamp"] = datetime.now().isoformat(
        timespec="seconds"
    )

    with open(filename, "w") as report_file:
        json.dump(incident, report_file, indent=4)

    return "Remediation approved. No system changes performed."

