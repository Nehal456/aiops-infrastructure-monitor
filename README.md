# AIOps Infrastructure Monitor

A Python-based infrastructure monitoring project that collects system resource metrics, detects unusual CPU activity, captures process diagnostics, and generates structured incident reports.

## Project Overview

The AIOps Infrastructure Monitor demonstrates how monitoring, statistical anomaly detection, diagnostic collection, and incident management can work together in a local environment.

The application continuously monitors CPU, memory, and disk utilization. It also analyzes historical CPU readings to establish an experimental anomaly threshold.

When unusual CPU activity is detected, the application captures process diagnostics and creates a structured JSON incident report for human review.

## Features

- **System Resource Monitoring:** Tracks CPU, memory, and disk utilization using psutil.
- **Threshold-Based Alerting:** Generates warnings when resource utilization exceeds configured thresholds.
- **Historical Log Analysis:** Calculates average resource usage and analyzes historical monitoring records.
- **Statistical Anomaly Detection:** Uses the historical CPU average and sample standard deviation to calculate an upper anomaly limit.
- **Process Diagnostics:** Captures information about the top CPU-consuming processes.
- **Incident Management:** Creates structured JSON incident reports with unique identifiers.
- **Human Approval Workflow:** Records remediation approval or rejection decisions.
- **Continuous Monitoring:** Runs monitoring cycles at a configurable interval.
- **Automated Testing:** Includes pytest-based tests for the application's core components.

## Technology Stack

- Python
- psutil
- pytest
- Linux / WSL2
- Git and GitHub
- JSON and Python logging

## Project Structure

```text
aiops-infrastructure-monitor/
│
├── monitor.py
├── analyze_logs.py
├── diagnostics.py
├── incident_manager.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── tests/
│   ├── test_monitor.py
│   ├── test_analyze_logs.py
│   ├── test_diagnostics.py
│   └── test_incident_manager.py
│
└── incidents/
    └── Generated incident reports
```

## Monitoring Thresholds

| Resource | Threshold |
|---|---:|
| CPU | 80% |
| Memory | 85% |
| Disk | 90% |

These values are configurable in `monitor.py`.

The statistical CPU anomaly threshold is calculated separately using historical monitoring data.

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/Nehal456/aiops-infrastructure-monitor.git
cd aiops-infrastructure-monitor
```

### 2. Create a virtual environment

```bash
python3 -m venv venv
```

### 3. Activate the environment

```bash
source venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

## Running the Application

Start the monitoring application:

```bash
python monitor.py
```

The application will:

1. Load historical monitoring records.
2. Calculate the CPU anomaly threshold when sufficient historical readings are available.
3. Begin continuous resource monitoring.
4. Display resource utilization and alerts.
5. Capture diagnostics and generate an incident report when a new CPU anomaly is detected.

Press `Ctrl + C` to stop monitoring gracefully.

## Historical Log Analysis

To analyze previously collected monitoring records, run:

```bash
python analyze_logs.py
```

The report includes:

- Average CPU utilization
- Average memory utilization
- Average disk utilization
- Warning and critical event counts
- CPU standard deviation
- Historical CPU anomaly information

The application uses `monitor.log` as its historical log file. If no valid historical data is available, statistical anomaly detection is unavailable until sufficient records are collected.

## Incident Management

When a new CPU anomaly is detected, the application:

1. Collects process diagnostics.
2. Generates a unique incident ID.
3. Records the observed CPU usage and anomaly threshold.
4. Assigns an incident severity and status.
5. Saves the incident report as JSON.
6. Marks remediation as pending human approval.

The incident manager also provides functions to record human approval or rejection decisions.

**Note:** Approval and rejection currently update the incident record only. No automated system remediation is performed.

## Running Tests

Install pytest if it is not already installed:

```bash
pip install pytest
```

Run the complete test suite:

```bash
pytest -v
```

The current development test suite contains **45 passing tests**.

## Project Limitations

- The statistical anomaly threshold depends on available historical data.
- The mean-plus-two-standard-deviations method is experimental and is not a production-grade anomaly detection model.
- Historical monitoring data may influence the calculated baseline.
- Incident remediation requires human review; the application does not execute corrective system actions.
- The project has been developed and tested locally under Linux/WSL2.

## Future Improvements

- Add configurable monitoring thresholds.
- Introduce more advanced anomaly detection methods.
- Add incident severity classification.
- Develop a monitoring dashboard.
- Add notification integrations.
- Introduce controlled and auditable remediation workflows.

## Author

**Nehal Akhtar**

- LinkedIn: https://linkedin.com/in/nehal-akhtar-205802173
- GitHub: https://github.com/Nehal456

---

*This project is developed for learning and demonstrating infrastructure monitoring, Python automation, basic AIOps concepts, and incident management workflows.*
