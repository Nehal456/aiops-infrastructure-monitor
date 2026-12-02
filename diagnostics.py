
import psutil
from datetime import datetime


def capture_cpu_diagnostics(limit=5):
    """Capture the processes with the highest CPU usage."""

    processes = []

    # Prime CPU measurements for running processes
    for process in psutil.process_iter(
        ["pid", "name", "cpu_percent", "memory_percent"]
    ):
        try:
            process.cpu_percent()
            processes.append(process)

        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    # Allow CPU measurements to be collected
    import time
    time.sleep(1)

    diagnostics = []

    for process in processes:
        try:
            cpu_usage = process.cpu_percent()

            diagnostics.append({
                "pid": process.pid,
                "name": process.name(),
                "cpu_percent": cpu_usage,
                "memory_percent": process.memory_percent(),
            })

        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    # Sort processes by CPU usage
    diagnostics.sort(
        key=lambda item: item["cpu_percent"],
        reverse=True
    )

    return {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "top_processes": diagnostics[:limit],
    }
