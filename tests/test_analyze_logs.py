
import pytest

from analyze_logs import (
    calculate_cpu_upper_limit,
    detect_cpu_anomaly,
)


def test_calculate_cpu_upper_limit():
    cpu_values = [10, 12, 14, 16, 18]

    upper_limit = calculate_cpu_upper_limit(cpu_values)

    assert upper_limit == pytest.approx(20.3249, abs=0.001)


def test_detect_normal_cpu_reading():
    result = detect_cpu_anomaly(6.5, 8.66)

    assert result is False


def test_detect_abnormal_cpu_reading():
    result = detect_cpu_anomaly(45.0, 8.66)

    assert result is True


def test_detect_cpu_anomaly_without_baseline():
    result = detect_cpu_anomaly(45.0, None)

    assert result is False


def test_calculate_cpu_upper_limit_with_insufficient_data():
    result = calculate_cpu_upper_limit([10])

    assert result is None

def test_analyze_logs_with_empty_file(tmp_path, monkeypatch):
    from analyze_logs import analyze_logs

    empty_log = tmp_path / "monitor.log"
    empty_log.write_text("")

    monkeypatch.setattr(
        "analyze_logs.LOG_FILE",
        str(empty_log),
    )

    result = analyze_logs()

    assert result["cpu_values"] == []
    assert result["memory_values"] == []
    assert result["disk_values"] == []
    assert result["warning_count"] == 0
    assert result["critical_count"] == 0
    assert result["anomaly_records"] == []

def test_analyze_logs_ignores_malformed_cycle_entries(tmp_path, monkeypatch):
    from analyze_logs import analyze_logs

    log_content = (
        "2026-12-02 10:00:00 - INFO - Cycle 1 | "
        "CPU: 25.0% | Memory: 50.0% | Disk: 40.0%\n"
        "2026-12-02 10:00:05 - INFO - Cycle 2 | "
        "CPU: INVALID | Memory: 55.0% | Disk: 45.0%\n"
        "2026-12-02 10:00:10 - INFO - Cycle 3 | "
        "CPU: 30.0% | Memory: 60.0%\n"
        "Malformed log entry\n"
    )

    test_log = tmp_path / "monitor.log"
    test_log.write_text(log_content)

    monkeypatch.setattr(
        "analyze_logs.LOG_FILE",
        str(test_log),
    )

    result = analyze_logs()

    assert result["cpu_values"] == [25.0]
    assert result["memory_values"] == [50.0]
    assert result["disk_values"] == [40.0]
    assert len(result["anomaly_records"]) == 1

def test_analyze_logs_with_one_valid_cycle(tmp_path, monkeypatch):
    from analyze_logs import analyze_logs, calculate_cpu_upper_limit

    test_log = tmp_path / "monitor.log"

    test_log.write_text(
        "2026-12-02 10:00:00 - INFO - Cycle 1 | "
        "CPU: 25.0% | Memory: 50.0% | Disk: 40.0%\n"
    )

    monkeypatch.setattr(
        "analyze_logs.LOG_FILE",
        str(test_log),
    )

    result = analyze_logs()

    upper_limit = calculate_cpu_upper_limit(result["cpu_values"])

    assert result["cpu_values"] == [25.0]
    assert upper_limit is None

def test_analyze_logs_counts_warning_and_critical_events(
    tmp_path, monkeypatch
):
    from analyze_logs import analyze_logs

    log_content = (
        "2026-12-02 10:00:00 - WARNING - High CPU usage\n"
        "2026-12-02 10:00:05 - WARNING - High memory usage\n"
        "2026-12-02 10:00:10 - CRITICAL - Disk space is low\n"
        "2026-12-02 10:00:15 - INFO - Monitoring cycle completed\n"
    )

    test_log = tmp_path / "monitor.log"
    test_log.write_text(log_content)

    monkeypatch.setattr(
        "analyze_logs.LOG_FILE",
        str(test_log),
    )

    result = analyze_logs()

    assert result["warning_count"] == 2
    assert result["critical_count"] == 1

def test_find_cpu_anomalies():
    from analyze_logs import find_cpu_anomalies

    records = [
        ("10:00:00", 5.0),
        ("10:00:05", 7.0),
        ("10:00:10", 15.0),
        ("10:00:15", 20.0),
    ]

    result = find_cpu_anomalies(records, upper_limit=10.0)

    assert result == [
        ("10:00:10", 15.0),
        ("10:00:15", 20.0),
    ]

def test_find_cpu_anomalies_without_baseline():
    from analyze_logs import find_cpu_anomalies

    records = [
        ("10:00:00", 5.0),
        ("10:00:05", 15.0),
    ]

    result = find_cpu_anomalies(records, upper_limit=None)

    assert result == []

def test_display_report_with_no_valid_records(capsys):
    from analyze_logs import display_report

    data = {
        "cpu_values": [],
        "memory_values": [],
        "disk_values": [],
        "warning_count": 0,
        "critical_count": 0,
        "anomaly_records": [],
    }

    display_report(data)

    captured = capsys.readouterr()

    assert "No valid monitoring records found." in captured.out

def test_display_report_with_no_valid_records(capsys):
    from analyze_logs import display_report

    data = {
        "cpu_values": [],
        "memory_values": [],
        "disk_values": [],
        "warning_count": 0,
        "critical_count": 0,
        "anomaly_records": [],
    }

    display_report(data)

    captured = capsys.readouterr()

    assert "No valid monitoring records found." in captured.out

def test_display_report_with_valid_records(capsys):
    from analyze_logs import display_report

    data = {
        "cpu_values": [10.0, 20.0, 30.0],
        "memory_values": [40.0, 50.0, 60.0],
        "disk_values": [10.0, 20.0, 30.0],
        "warning_count": 2,
        "critical_count": 1,
        "anomaly_records": [
            ("10:00:00", 10.0),
            ("10:00:05", 20.0),
            ("10:00:10", 30.0),
        ],
    }

    display_report(data)

    captured = capsys.readouterr()

    assert "Total monitoring cycles: 3" in captured.out
    assert "Average CPU Usage:    20.00%" in captured.out
    assert "Average Memory Usage: 50.00%" in captured.out
    assert "Average Disk Usage:   20.00%" in captured.out
    assert "Total Warning Events:  2" in captured.out
    assert "Total Critical Events: 1" in captured.out
