
import re
import statistics

LOG_FILE = "monitor.log"


def analyze_logs():
    """Read historical monitoring records and calculate resource statistics."""

    cpu_values = []
    memory_values = []
    disk_values = []

    warning_count = 0
    critical_count = 0
    anomaly_records = []

    with open(LOG_FILE, "r") as log_file:
        for line in log_file:

            # Count warning and critical events
            if "WARNING" in line:
                warning_count += 1

            if "CRITICAL" in line:
                critical_count += 1

            # Process monitoring cycle records
            if "Cycle " in line:

                cpu_match = re.search(r"CPU: ([\d.]+)%", line)
                memory_match = re.search(r"Memory: ([\d.]+)%", line)
                disk_match = re.search(r"Disk: ([\d.]+)%", line)

                if cpu_match and memory_match and disk_match:

                    cpu = float(cpu_match.group(1))
                    memory = float(memory_match.group(1))
                    disk = float(disk_match.group(1))

                    cpu_values.append(cpu)
                    memory_values.append(memory)
                    disk_values.append(disk)

                    timestamp = line.split(" - INFO - Cycle")[0]
                    anomaly_records.append((timestamp, cpu))

    return {
        "cpu_values": cpu_values,
        "memory_values": memory_values,
        "disk_values": disk_values,
        "warning_count": warning_count,
        "critical_count": critical_count,
        "anomaly_records": anomaly_records,
    }


def calculate_cpu_upper_limit(cpu_values):
    """Calculate the experimental CPU anomaly threshold."""

    if len(cpu_values) < 2:
        return None

    average_cpu = statistics.mean(cpu_values)
    standard_deviation = statistics.stdev(cpu_values)

    return average_cpu + (2 * standard_deviation)


def find_cpu_anomalies(anomaly_records, upper_limit):
    """Identify CPU readings above the calculated upper limit."""

    if upper_limit is None:
        return []

    return [
        (timestamp, cpu)
        for timestamp, cpu in anomaly_records
        if cpu > upper_limit
    ]


def detect_cpu_anomaly(cpu_usage, upper_limit):
    """Check whether a live CPU reading exceeds the baseline."""

    if upper_limit is None:
        return False

    return cpu_usage > upper_limit


def display_report(data):

    cpu_values = data["cpu_values"]
    memory_values = data["memory_values"]
    disk_values = data["disk_values"]

    if not cpu_values:
        print("No valid monitoring records found.")
        return

    average_cpu = statistics.mean(cpu_values)
    average_memory = statistics.mean(memory_values)
    average_disk = statistics.mean(disk_values)

    upper_limit = calculate_cpu_upper_limit(cpu_values)

    anomalies = find_cpu_anomalies(
        data["anomaly_records"],
        upper_limit
    )

    print("\n" + "=" * 45)
    print("       AIOPS HISTORICAL LOG ANALYSIS")
    print("=" * 45)

    print(f"Total monitoring cycles: {len(cpu_values)}")

    print("\n===== AVERAGE RESOURCE USAGE =====")
    print(f"Average CPU Usage:    {average_cpu:.2f}%")
    print(f"Average Memory Usage: {average_memory:.2f}%")
    print(f"Average Disk Usage:   {average_disk:.2f}%")

    print("\n===== ALERT SUMMARY =====")
    print(f"Total Warning Events:  {data['warning_count']}")
    print(f"Total Critical Events: {data['critical_count']}")

    print("\n===== CPU ANOMALY DETECTION =====")

    if upper_limit is not None:

        standard_deviation = statistics.stdev(cpu_values)

        print(f"CPU Standard Deviation: {standard_deviation:.2f}%")
        print(f"Upper Anomaly Limit:    {upper_limit:.2f}%")
        print(f"Anomaly Count:          {len(anomalies)}")

        if anomalies:
            for timestamp, cpu in anomalies:
                print(
                    f"UNUSUAL CPU: {cpu}% | "
                    f"Timestamp: {timestamp}"
                )
        else:
            print("No unusual CPU readings detected.")

    else:
        print("Insufficient readings to calculate the baseline.")

    print("=" * 45)


def main():
    data = analyze_logs()
    display_report(data)


if __name__ == "__main__":
    main()

