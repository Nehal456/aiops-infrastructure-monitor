
from datetime import datetime

from diagnostics import capture_cpu_diagnostics


def test_diagnostics_returns_dictionary():
    result = capture_cpu_diagnostics()

    assert isinstance(result, dict)
    assert "timestamp" in result
    assert "top_processes" in result


def test_diagnostics_timestamp_is_valid():
    result = capture_cpu_diagnostics()

    timestamp = result["timestamp"]

    parsed_timestamp = datetime.fromisoformat(timestamp)

    assert isinstance(parsed_timestamp, datetime)


def test_diagnostics_process_structure():
    result = capture_cpu_diagnostics()

    for process in result["top_processes"]:
        assert "pid" in process
        assert "name" in process
        assert "cpu_percent" in process
        assert "memory_percent" in process

        assert isinstance(process["pid"], int)
        assert isinstance(process["name"], str)
        assert isinstance(process["cpu_percent"], (int, float))
        assert isinstance(process["memory_percent"], (int, float))


def test_diagnostics_respects_process_limit():
    result = capture_cpu_diagnostics(limit=3)

    assert len(result["top_processes"]) <= 3


def test_diagnostics_processes_are_sorted():
    result = capture_cpu_diagnostics()

    cpu_values = [
        process["cpu_percent"]
        for process in result["top_processes"]
    ]

    assert cpu_values == sorted(cpu_values, reverse=True)

def test_capture_cpu_diagnostics_with_zero_limit():
    from diagnostics import capture_cpu_diagnostics

    result = capture_cpu_diagnostics(limit=0)

    assert result["top_processes"] == []

def test_capture_cpu_diagnostics_respects_one_process_limit():
    from diagnostics import capture_cpu_diagnostics

    result = capture_cpu_diagnostics(limit=1)

    assert len(result["top_processes"]) <= 1
