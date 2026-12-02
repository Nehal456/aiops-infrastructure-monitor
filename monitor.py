
import psutil
import time
import logging
from datetime import datetime

from analyze_logs import (
    analyze_logs,
    calculate_cpu_upper_limit,
    detect_cpu_anomaly,
)

from diagnostics import capture_cpu_diagnostics
from incident_manager import create_incident


# Resource thresholds
CPU_THRESHOLD = 80
MEMORY_THRESHOLD = 85
DISK_THRESHOLD = 90

# Monitoring interval in seconds
MONITOR_INTERVAL = 5

# Track whether a CPU anomaly is currently active
anomaly_active = False


# Configure logging
logging.basicConfig(
    filename="monitor.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def monitor_system(cycle, cpu_anomaly_limit):
    """Collect metrics, detect anomalies and create incidents."""

    global anomaly_active

    # Collect CPU utilization
    cpu_usage = psutil.cpu_percent(interval=1)

    # Collect memory utilization
    memory = psutil.virtual_memory()
    memory_usage = memory.percent

    # Collect disk utilization
    disk = psutil.disk_usage("/")
    disk_usage = disk.percent

    # Record collected metrics
    logging.info(
        f"Cycle {cycle} | "
        f"CPU: {cpu_usage}% | "
        f"Memory: {memory_usage}% | "
        f"Disk: {disk_usage}%"
    )

    # Display monitoring results
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    print("\n" + "=" * 45)
    print("       AIOPS INFRASTRUCTURE MONITOR")
    print("=" * 45)
    print(f"Monitoring Cycle: {cycle}")
    print(f"Timestamp: {timestamp}")
    print("-" * 45)

    print(f"CPU Usage:    {cpu_usage}%")
    print(f"Memory Usage: {memory_usage}%")
    print(f"Disk Usage:   {disk_usage}%")

    # Check resource usage and generate alerts
    print("\n===== RESOURCE ALERTS =====")

    if cpu_usage > CPU_THRESHOLD:
        print("WARNING: High CPU usage!")
        logging.warning(
            f"High CPU usage: {cpu_usage}% "
            f"(threshold: {CPU_THRESHOLD}%)"
        )
    else:
        print("CPU Status: Normal")

    if memory_usage > MEMORY_THRESHOLD:
        print("WARNING: High memory usage!")
        logging.warning(
            f"High memory usage: {memory_usage}% "
            f"(threshold: {MEMORY_THRESHOLD}%)"
        )
    else:
        print("Memory Status: Normal")

    if disk_usage > DISK_THRESHOLD:
        print("CRITICAL: Disk space is running low!")
        logging.critical(
            f"Disk space is running low: {disk_usage}% "
            f"(threshold: {DISK_THRESHOLD}%)"
        )
    else:
        print("Disk Status: Normal")

    # Check live CPU usage against historical baseline
    print("\n===== STATISTICAL ANOMALY DETECTION =====")

    if cpu_anomaly_limit is None:
        print(
            "CPU anomaly detection unavailable: "
            "insufficient baseline data."
        )
        logging.warning(
            "CPU anomaly detection skipped: insufficient historical data."
        )

    else:
        print(f"Historical CPU upper limit: {cpu_anomaly_limit:.2f}%")

        is_anomaly = detect_cpu_anomaly(
            cpu_usage,
            cpu_anomaly_limit
        )

        if is_anomaly and not anomaly_active:

            print("ANOMALY DETECTED: Unusual CPU activity!")
            logging.warning(
                f"CPU anomaly detected: {cpu_usage}% "
                f"(historical limit: {cpu_anomaly_limit:.2f}%)"
            )

            print("\nCollecting process diagnostics...")

            diagnostics = capture_cpu_diagnostics()

            filename, incident = create_incident(
                metric="CPU",
                observed_value=cpu_usage,
                threshold=cpu_anomaly_limit,
                diagnostics=diagnostics
            )

            print(f"Incident created: {incident['incident_id']}")
            print(f"Incident report: {filename}")
            print("Remediation status: PENDING_HUMAN_APPROVAL")

            logging.warning(
                f"Incident created: {incident['incident_id']}"
            )

            anomaly_active = True

        elif is_anomaly and anomaly_active:
            print("CPU anomaly continues. Existing incident retained.")

        else:
            print("CPU anomaly status: Normal")

            if anomaly_active:
                print("CPU returned below the anomaly limit.")
                logging.info("CPU anomaly condition cleared.")

            anomaly_active = False


# Start continuous monitoring
def main():

    global anomaly_active
    anomaly_active = False

    cycle = 1

    print("Loading historical CPU baseline...")

    try:
        historical_data = analyze_logs()

        cpu_anomaly_limit = calculate_cpu_upper_limit(
            historical_data["cpu_values"]
        )

    except (FileNotFoundError, PermissionError) as error:
        print(f"Unable to load historical monitoring data: {error}")
        logging.error(f"Historical baseline loading failed: {error}")
        cpu_anomaly_limit = None

    if cpu_anomaly_limit is not None:
        print(
            f"Historical CPU upper limit: "
            f"{cpu_anomaly_limit:.2f}%"
        )
    else:
        print("Insufficient historical data for CPU anomaly detection.")

    print("\nStarting continuous system monitoring...")
    print("Press Ctrl + C to stop monitoring.")

    try:
        while True:
            monitor_system(cycle, cpu_anomaly_limit)

            print(
                f"\nNext monitoring cycle in "
                f"{MONITOR_INTERVAL} seconds..."
            )

            cycle += 1
            time.sleep(MONITOR_INTERVAL)

    except KeyboardInterrupt:
        print("\nMonitoring stopped by user.")
        print("AIOps monitor shut down successfully.")
        logging.info("Monitoring stopped by user.")


if __name__ == "__main__":
    main()

