import csv
import re
import subprocess
import time

from datetime import datetime
from pathlib import Path


class WiFiStabilityMonitor:

    def __init__(self, interval=5):
        self.interval = interval
        self.connected = None
        self.disconnected_at = None

        self.log_path = (
            Path(__file__).resolve().parent.parent
            / "logs"
            / "wifi_stability.csv"
        )

        self.log_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        if not self.log_path.exists():
            with open(
                self.log_path,
                "w",
                newline="",
                encoding="utf-8"
            ) as file:
                writer = csv.writer(file)

                writer.writerow([
                    "timestamp",
                    "event",
                    "downtime_seconds"
                ])

    def get_wifi_status(self):
        """Check Windows Wi-Fi connection status."""

        try:
            result = subprocess.run(
                ["netsh", "wlan", "show", "interfaces"],
                capture_output=True,
                text=True,
                errors="replace",
                timeout=10
            )

            if result.returncode != 0:
                return None

            states = re.findall(
                r"^\s*State\s*:\s*(.+?)\s*$",
                result.stdout,
                re.MULTILINE | re.IGNORECASE
            )

            if not states:
                return None

            return any(
                state.strip().lower() == "connected"
                for state in states
            )

        except (OSError, subprocess.TimeoutExpired):
            return None

    def log_event(self, event, downtime=0):

        timestamp = datetime.now().isoformat(
            timespec="seconds"
        )

        with open(
            self.log_path,
            "a",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.writer(file)

            writer.writerow([
                timestamp,
                event,
                round(downtime, 2)
            ])

    def start(self):

        print("=" * 50)
        print("NETBOOST OS - WIFI STABILITY ANALYZER")
        print("=" * 50)

        print("\nMonitoring Wi-Fi connectivity...")
        print("Press CTRL+C to stop.\n")

        try:
            while True:

                status = self.get_wifi_status()

                if status is None:
                    print(
                        "[WARNING] Unable to determine "
                        "Wi-Fi status"
                    )

                    time.sleep(self.interval)
                    continue

                if status and self.connected is not True:

                    downtime = 0

                    if self.disconnected_at is not None:
                        downtime = (
                            time.monotonic()
                            - self.disconnected_at
                        )

                    print(
                        f"[ONLINE] Wi-Fi connected. "
                        f"Recorded downtime: {downtime:.1f}s"
                    )

                    self.log_event("CONNECTED", downtime)

                    self.disconnected_at = None

                elif not status and self.connected is not False:

                    print("[OFFLINE] Wi-Fi disconnected!")

                    self.disconnected_at = time.monotonic()

                    self.log_event("DISCONNECTED")

                self.connected = status
                       
                time.sleep(self.interval)

        except KeyboardInterrupt:

            print("\nMonitoring stopped.")
            print(f"Logs saved to: {self.log_path}")


if __name__ == "__main__":

    monitor = WiFiStabilityMonitor(interval=5)

    monitor.start()                                                                                                                 