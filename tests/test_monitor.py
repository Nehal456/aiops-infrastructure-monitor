
from types import SimpleNamespace

import monitor


def setup_mock_system(monkeypatch, cpu=20.0, memory=50.0, disk=40.0):
    """Simulate system resource readings without using real system metrics."""

    monkeypatch.setattr(
        monitor.psutil,
        "cpu_percent",
        lambda interval=None: cpu,
    )

    monkeypatch.setattr(
        monitor.psutil,
        "virtual_memory",
        lambda: SimpleNamespace(percent=memory),
    )

    monkeypatch.setattr(
        monitor.psutil,
        "disk_usage",
        lambda path: SimpleNamespace(percent=disk),
    )

    monkeypatch.setattr(monitor.logging, "info", lambda *args, **kwargs: None)
    monkeypatch.setattr(monitor.logging, "warning", lambda *args, **kwargs: None)
    monkeypatch.setattr(monitor.logging, "critical", lambda *args, **kwargs: None)


def test_monitor_handles_insufficient_baseline(monkeypatch):
    setup_mock_system(monkeypatch)

    monkeypatch.setattr(monitor, "anomaly_active", False, raising=False)

    def unexpected_detection(*args, **kwargs):
        raise AssertionError("Anomaly detection should be skipped.")

    monkeypatch.setattr(
        monitor,
        "detect_cpu_anomaly",
        unexpected_detection,
    )

    monitor.monitor_system(cycle=1, cpu_anomaly_limit=None)


def test_monitor_creates_incident_for_new_anomaly(monkeypatch):
    setup_mock_system(monkeypatch, cpu=45.0)

    monkeypatch.setattr(monitor, "anomaly_active", False, raising=False)

    diagnostics = {"top_processes": []}
    incident = {"incident_id": "TEST-INCIDENT-001"}

    monkeypatch.setattr(
        monitor,
        "capture_cpu_diagnostics",
        lambda: diagnostics,
    )

    created_incidents = []

    def fake_create_incident(**kwargs):
        created_incidents.append(kwargs)
        return "test_incident.json", incident

    monkeypatch.setattr(
        monitor,
        "create_incident",
        fake_create_incident,
    )

    monitor.monitor_system(cycle=1, cpu_anomaly_limit=8.66)

    assert len(created_incidents) == 1
    assert created_incidents[0]["metric"] == "CPU"
    assert created_incidents[0]["observed_value"] == 45.0
    assert monitor.anomaly_active is True


def test_monitor_does_not_create_duplicate_incidents(monkeypatch):
    setup_mock_system(monkeypatch, cpu=45.0)

    monkeypatch.setattr(monitor, "anomaly_active", False, raising=False)

    monkeypatch.setattr(
        monitor,
        "capture_cpu_diagnostics",
        lambda: {},
    )

    created_incidents = []

    def fake_create_incident(**kwargs):
        created_incidents.append(kwargs)
        return "test_incident.json", {
            "incident_id": "TEST-INCIDENT-002"
        }

    monkeypatch.setattr(
        monitor,
        "create_incident",
        fake_create_incident,
    )

    monitor.monitor_system(cycle=1, cpu_anomaly_limit=8.66)
    monitor.monitor_system(cycle=2, cpu_anomaly_limit=8.66)

    assert len(created_incidents) == 1
    assert monitor.anomaly_active is True


def test_monitor_resets_anomaly_state(monkeypatch):
    setup_mock_system(monkeypatch, cpu=6.5)

    monkeypatch.setattr(monitor, "anomaly_active", True, raising=False)

    monitor.monitor_system(cycle=1, cpu_anomaly_limit=8.66)

    assert monitor.anomaly_active is False

def test_anomaly_state_initialized_at_module_level():
    assert monitor.anomaly_active is False

def test_monitor_generates_resource_alerts(monkeypatch):
    setup_mock_system(
        monkeypatch,
        cpu=90.0,
        memory=90.0,
        disk=95.0,
    )

    monkeypatch.setattr(monitor, "anomaly_active", False)

    warning_messages = []
    critical_messages = []

    monkeypatch.setattr(
        monitor.logging,
        "warning",
        lambda message, *args, **kwargs: warning_messages.append(message),
    )

    monkeypatch.setattr(
        monitor.logging,
        "critical",
        lambda message, *args, **kwargs: critical_messages.append(message),
    )

    monitor.monitor_system(cycle=1, cpu_anomaly_limit=None)

    assert any("High CPU usage" in message for message in warning_messages)
    assert any("High memory usage" in message for message in warning_messages)
    assert any("Disk space is running low" in message for message in critical_messages)

def test_monitor_does_not_alert_at_exact_thresholds(monkeypatch):
    setup_mock_system(
        monkeypatch,
        cpu=80.0,
        memory=85.0,
        disk=90.0,
    )

    monkeypatch.setattr(monitor, "anomaly_active", False)

    warning_messages = []
    critical_messages = []

    monkeypatch.setattr(
        monitor.logging,
        "warning",
        lambda message, *args, **kwargs: warning_messages.append(message),
    )

    monkeypatch.setattr(
        monitor.logging,
        "critical",
        lambda message, *args, **kwargs: critical_messages.append(message),
    )

    monitor.monitor_system(cycle=1, cpu_anomaly_limit=None)

    assert not any("High CPU usage" in message for message in warning_messages)
    assert not any("High memory usage" in message for message in warning_messages)
    assert not critical_messages

def test_main_handles_missing_historical_log(monkeypatch):
    monkeypatch.setattr(
        monitor,
        "analyze_logs",
        lambda: (_ for _ in ()).throw(
            FileNotFoundError("monitor.log not found")
        ),
    )

    monitored_cycles = []

    def fake_monitor_system(cycle, cpu_anomaly_limit):
        monitored_cycles.append((cycle, cpu_anomaly_limit))
        raise KeyboardInterrupt

    monkeypatch.setattr(
        monitor,
        "monitor_system",
        fake_monitor_system,
    )

    monkeypatch.setattr(
        monitor.logging,
        "error",
        lambda *args, **kwargs: None,
    )

    monkeypatch.setattr(
        monitor.logging,
        "info",
        lambda *args, **kwargs: None,
    )

    monitor.main()

    assert monitored_cycles == [(1, None)]

def test_main_handles_permission_error(monkeypatch):
    def raise_permission_error():
        raise PermissionError("Access denied to monitor.log")

    monkeypatch.setattr(
        monitor,
        "analyze_logs",
        raise_permission_error,
    )

    monitored_cycles = []

    def fake_monitor_system(cycle, cpu_anomaly_limit):
        monitored_cycles.append((cycle, cpu_anomaly_limit))
        raise KeyboardInterrupt

    monkeypatch.setattr(
        monitor,
        "monitor_system",
        fake_monitor_system,
    )

    monkeypatch.setattr(
        monitor.logging,
        "error",
        lambda *args, **kwargs: None,
    )

    monkeypatch.setattr(
        monitor.logging,
        "info",
        lambda *args, **kwargs: None,
    )

    monitor.main()

    assert monitored_cycles == [(1, None)]

def test_main_loads_valid_historical_baseline(monkeypatch):
    monkeypatch.setattr(
        monitor,
        "analyze_logs",
        lambda: {"cpu_values": [5.0, 6.0, 7.0]},
    )

    monkeypatch.setattr(
        monitor,
        "calculate_cpu_upper_limit",
        lambda values: 12.5,
    )

    monitored_cycles = []

    def fake_monitor_system(cycle, cpu_anomaly_limit):
        monitored_cycles.append((cycle, cpu_anomaly_limit))
        raise KeyboardInterrupt

    monkeypatch.setattr(
        monitor,
        "monitor_system",
        fake_monitor_system,
    )

    monkeypatch.setattr(
        monitor.logging,
        "info",
        lambda *args, **kwargs: None,
    )

    monitor.main()

    assert monitored_cycles == [(1, 12.5)]

def test_main_handles_graceful_shutdown(monkeypatch, capsys):
    monkeypatch.setattr(
        monitor,
        "analyze_logs",
        lambda: {"cpu_values": [5.0, 6.0, 7.0]},
    )

    monkeypatch.setattr(
        monitor,
        "calculate_cpu_upper_limit",
        lambda values: 12.5,
    )

    monkeypatch.setattr(
        monitor,
        "monitor_system",
        lambda cycle, limit: (_ for _ in ()).throw(KeyboardInterrupt),
    )

    logged_messages = []

    monkeypatch.setattr(
        monitor.logging,
        "info",
        lambda message, *args, **kwargs: logged_messages.append(message),
    )

    monitor.main()

    output = capsys.readouterr().out

    assert "Monitoring stopped by user." in output
    assert "AIOps monitor shut down successfully." in output
    assert "Monitoring stopped by user." in logged_messages

def test_monitor_creates_new_incident_after_recovery(monkeypatch):
    setup_mock_system(monkeypatch, cpu=45.0)

    monkeypatch.setattr(monitor, "anomaly_active", False)

    monkeypatch.setattr(
        monitor,
        "capture_cpu_diagnostics",
        lambda: {"top_processes": []},
    )

    created_incidents = []

    def fake_create_incident(**kwargs):
        created_incidents.append(kwargs)
        return "test_incident.json", {
            "incident_id": f"TEST-{len(created_incidents)}"
        }

    monkeypatch.setattr(
        monitor,
        "create_incident",
        fake_create_incident,
    )

    # First anomaly
    monitor.monitor_system(cycle=1, cpu_anomaly_limit=8.66)

    assert len(created_incidents) == 1
    assert monitor.anomaly_active is True

    # CPU returns to normal
    setup_mock_system(monkeypatch, cpu=6.5)

    monitor.monitor_system(cycle=2, cpu_anomaly_limit=8.66)

    assert monitor.anomaly_active is False
    assert len(created_incidents) == 1

    # A new anomaly occurs
    setup_mock_system(monkeypatch, cpu=45.0)

    monitor.monitor_system(cycle=3, cpu_anomaly_limit=8.66)

    assert len(created_incidents) == 2
    assert monitor.anomaly_active is True

def test_monitor_alerts_just_above_cpu_threshold(monkeypatch):
    setup_mock_system(
        monkeypatch,
        cpu=80.1,
        memory=50.0,
        disk=40.0,
    )

    monkeypatch.setattr(monitor, "anomaly_active", False)

    warning_messages = []

    monkeypatch.setattr(
        monitor.logging,
        "warning",
        lambda message, *args, **kwargs: warning_messages.append(message),
    )

    monitor.monitor_system(cycle=1, cpu_anomaly_limit=None)

    assert any(
        "High CPU usage" in message
        for message in warning_messages
    )

def test_monitor_alerts_just_above_memory_threshold(monkeypatch):
    setup_mock_system(
        monkeypatch,
        cpu=20.0,
        memory=85.1,
        disk=40.0,
    )

    monkeypatch.setattr(monitor, "anomaly_active", False)

    warning_messages = []

    monkeypatch.setattr(
        monitor.logging,
        "warning",
        lambda message, *args, **kwargs: warning_messages.append(message),
    )

    monitor.monitor_system(cycle=1, cpu_anomaly_limit=None)

    assert any(
        "High memory usage" in message
        for message in warning_messages
    )

def test_monitor_alerts_just_above_disk_threshold(monkeypatch):
    setup_mock_system(
        monkeypatch,
        cpu=20.0,
        memory=50.0,
        disk=90.1,
    )

    monkeypatch.setattr(monitor, "anomaly_active", False)

    critical_messages = []

    monkeypatch.setattr(
        monitor.logging,
        "critical",
        lambda message, *args, **kwargs: critical_messages.append(message),
    )

    monitor.monitor_system(cycle=1, cpu_anomaly_limit=None)

    assert any(
        "Disk space is running low" in message
        for message in critical_messages
    )
