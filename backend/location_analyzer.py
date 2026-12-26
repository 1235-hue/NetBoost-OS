import csv
import time
from datetime import datetime
from pathlib import Path

from network_intelligence import NetworkIntelligence


class LocationAnalyzer:

    LOCATIONS = {
        "1": "Bedroom",
        "2": "Bedroom Window",
        "3": "Front Door",
        "4": "Outside Near Tree"
    }

    def __init__(self):
        self.monitor = NetworkIntelligence()

        self.log_file = (
            Path(__file__).resolve().parent.parent
            / "logs"
            / "location_performance.csv"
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
                    "location",
                    "ssid",
                    "signal_percent",
                    "receive_mbps",
                    "transmit_mbps",
                    "latency_ms"
                ])

    def collect(self, location, samples=5, interval=5):

        print(f"\nTesting location: {location}")

        for sample in range(samples):

            wifi = self.monitor.get_wifi_details()

            latency = self.monitor.test_latency()

            timestamp = datetime.now().isoformat(
                timespec="seconds"
            )

            if wifi is None:
                wifi = {}

            with open(
                self.log_file,
                "a",
                newline="",
                encoding="utf-8"
            ) as file:

                writer = csv.writer(file)

                writer.writerow([
                    timestamp,
                    location,
                    wifi.get("ssid"),
                    wifi.get("signal"),
                    wifi.get("receive_rate"),
                    wifi.get("transmit_rate"),
                    latency
                ])

            print(
                f"Sample {sample + 1}/{samples} | "
                f"Signal: {wifi.get('signal')}% | "
                f"Receive: {wifi.get('receive_rate')} Mbps | "
                f"Latency: {latency} ms"
            )

            if sample < samples - 1:
                time.sleep(interval)

        print(f"Completed: {location}")

    def start(self):

        print("=" * 60)
        print("NETBOOST OS - LOCATION WIFI ANALYZER")
        print("=" * 60)

        while True:

            print("\nChoose your testing location:\n")

            for key, location in self.LOCATIONS.items():
                print(f"{key}. {location}")

            print("5. Exit")

            choice = input("\nEnter choice: ").strip()

            if choice == "5":
                print("Location analysis completed.")
                break

            if choice not in self.LOCATIONS:
                print("Invalid selection.")
                continue

            location = self.LOCATIONS[choice]

            input(
                f"\nMove your laptop to {location}, "
                "then press ENTER to begin..."
            )

            self.collect(location)


if __name__ == "__main__":
    analyzer = LocationAnalyzer()
    analyzer.start()