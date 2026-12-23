import csv
import re
import subprocess
import time
from datetime import datetime
from pathlib import Path

from router_detector import RouterDetector


class RouterHealthMonitor:

    def __init__(self, router_ip, interval=10):
        self.router_ip = router_ip
        self.interval = interval

        self.total_checks = 0
        self.router_failures = 0
        self.internet_failures = 0

        self.log_file = (
            Path(__file__).resolve().parent.parent
            / "logs"
            / "router_health.csv"
        )

        self.log_file.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        if not self.log_file.exists():
            with open(
                self.log_file,
                "w",
                newline="",
                encoding="utf-8"
            ) as file:
                csv.writer(file).writerow([
                    "timestamp",
                    "router_online",
                    "internet_online",
                    "router_latency_ms",
                    "internet_latency_ms"
                ])

    def ping(self, host):
        try:
            result = subprocess.run(
                ["ping", "-n", "1", "-w", "2000", host],
                capture_output=True,
                text=True,
                timeout=5
            )

            if result.returncode != 0:
                return False, None

            match = re.search(
                r"time[=<]\s*(\d+(?:\.\d+)?)\s*ms",
                result.stdout,
                re.IGNORECASE
            )

            latency = (
                float(match.group(1))
                if match else None
            )

            return True, latency

        except (OSError, subprocess.TimeoutExpired):
            return False, None

    def diagnose(self, router_online, internet_online):

        if not router_online and not internet_online:
            return (
                "Local gateway and internet checks failed. "
                "Check Wi-Fi connectivity, router power, "
                "or whether ICMP is blocked."
            )

        if router_online and not internet_online:
            return (
                "Router responds, but external ping failed. "
                "Investigate ISP connectivity or ICMP filtering."
            )

        if not router_online and internet_online:
            return (
                "Internet responds, but gateway ping failed. "
                "The router may be blocking ICMP requests."
            )

        return "Both connectivity checks succeeded."

    def monitor(self):

        print("=" * 60)
        print("NETBOOST OS - ROUTER HEALTH INTELLIGENCE")
        print("=" * 60)

        print(f"\nRouter: {self.router_ip}")
        print("Monitoring started. Press CTRL+C to stop.")

        try:
            while True:

                router_online, router_latency = self.ping(
                    self.router_ip
                )

                internet_online, internet_latency = self.ping(
                    "1.1.1.1"
                )

                self.total_checks += 1

                if not router_online:
                    self.router_failures += 1

                if not internet_online:
                    self.internet_failures += 1

                router_loss = (
                    self.router_failures
                    / self.total_checks
                ) * 100

                internet_loss = (
                    self.internet_failures
                    / self.total_checks
                ) * 100

                timestamp = datetime.now().isoformat(
                    timespec="seconds"
                )

                print("\n" + "-" * 50)

                print("Time:", timestamp)

                print(
                    "Router status:",
                    "ONLINE" if router_online else "NO RESPONSE"
                )

                print(
                    "Internet status:",
                    "ONLINE" if internet_online else "NO RESPONSE"
                )

                print(
                    "Router latency:",
                    router_latency,
                    "ms"
                )

                print(
                    "Internet latency:",
                    internet_latency,
                    "ms"
                )

                print(
                    f"Router failed checks: {router_loss:.1f}%"
                )

                print(
                    f"Internet failed checks: {internet_loss:.1f}%"
                )

                print(
                    "Diagnosis:",
                    self.diagnose(
                        router_online,
                        internet_online
                    )
                )

                with open(
                    self.log_file,
                    "a",
                    newline="",
                    encoding="utf-8"
                ) as file:

                    csv.writer(file).writerow([
                        timestamp,
                        router_online,
                        internet_online,
                        router_latency,
                        internet_latency
                    ])

                time.sleep(self.interval)

        except KeyboardInterrupt:
            print("\nMonitoring stopped.")
            print("Total checks:", self.total_checks)
            print("Results saved:", self.log_file)


if __name__ == "__main__":

    detected = RouterDetector.detect()

    if detected:
        router_ip = detected["router_ip"]
        print("Detected gateway:", router_ip)
    else:
        router_ip = input(
            "Enter your router IP: "
        ).strip()

    if not router_ip:
        raise SystemExit("A router IP is required.")

    monitor = RouterHealthMonitor(
        router_ip=router_ip,
        interval=10
    )

    monitor.monitor()