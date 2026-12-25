import csv
import time
from datetime import datetime
from pathlib import Path

from network_intelligence import NetworkIntelligence


class DayNightMonitor:

    def __init__(self, interval=60):
        self.interval = interval
        self.monitor = NetworkIntelligence()

        self.log_file = (
            Path(__file__).resolve().parent.parent
            / "logs"
            / "day_night_performance.csv"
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

                writer = csv.writer(file)

                writer.writerow([
                    "timestamp",
                    "period",
                    "ssid",
                    "signal_percent",
                    "channel",
                    "receive_mbps",
                    "transmit_mbps",
                    "latency_ms"
                ])

    def get_period(self):
        hour = datetime.now().hour

        if 6 <= hour < 18:
            return "DAY"

        return "NIGHT"

    def collect(self):

        wifi = self.monitor.get_wifi_details()

        timestamp = datetime.now().isoformat(
            timespec="seconds"
        )

        period = self.get_period()

        if wifi is None:
            print(
                f"[{period}] {timestamp} | "
                "Wi-Fi disconnected"
            )

            wifi = {}

        latency = self.monitor.test_latency()

        with open(
            self.log_file,
            "a",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.writer(file)

            writer.writerow([
                timestamp,
                period,
                wifi.get("ssid"),
                wifi.get("signal"),
                wifi.get("channel"),
                wifi.get("receive_rate"),
                wifi.get("transmit_rate"),
                latency
            ])

        print(
            f"[{period}] "
            f"Signal: {wifi.get('signal')}% | "
            f"Receive: {wifi.get('receive_rate')} Mbps | "
            f"Latency: {latency} ms"
        )

    def start(self):

        print("=" * 60)
        print("NETBOOST OS - DAY & NIGHT MONITOR")
        print("=" * 60)

        print("Monitoring network performance...")
        print("Press CTRL+C to stop.")

        try:
            while True:
                self.collect()
                time.sleep(self.interval)

        except KeyboardInterrupt:
            print("\nMonitoring stopped.")
            print("Results saved:", self.log_file)


if __name__ == "__main__":
    monitor = DayNightMonitor(interval=60)
    monitor.start()