import json
import time
from datetime import datetime, timezone
from pathlib import Path

from network_monitor import NetworkMonitor
from router_detector import RouterDetector


class IncidentMonitor:
    """Track router and internet connectivity incidents."""

    def __init__(self, interval=10):
        self.interval = interval
        self.active_incidents = {}

        self.log_file = (
            Path(__file__).resolve().parent.parent
            / "logs"
            / "network_incidents.json"
        )

        self.log_file.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self.history = self.load_history()

    def load_history(self):
        if not self.log_file.exists():
            return []

        try:
            with open(
                self.log_file,
                encoding="utf-8"
            ) as file:
                data = json.load(file)

            return data if isinstance(data, list) else []

        except (OSError, json.JSONDecodeError):
            return []

    def save_history(self):
        with open(
            self.log_file,
            "w",
            encoding="utf-8"
        ) as file:
            json.dump(self.history, file, indent=4)

    def timestamp(self):
        return datetime.now(timezone.utc).isoformat()

    def update_incident(self, name, online):
        now = time.monotonic()

        if not online and name not in self.active_incidents:
            incident = {
                "type": name,
                "started_at": self.timestamp(),
                "ended_at": None,
                "duration_seconds": None,
                "status": "active"
            }

            self.active_incidents[name] = {
                "incident": incident,
                "started_monotonic": now
            }

            self.history.append(incident)
            self.save_history()

            print(f"[INCIDENT] {name} connectivity failed")

        elif online and name in self.active_incidents:
            active = self.active_incidents.pop(name)

            incident = active["incident"]

            incident["ended_at"] = self.timestamp()

            incident["duration_seconds"] = round(
                now - active["started_monotonic"],
                2
            )

            incident["status"] = "resolved"

            self.save_history()

            print(
                f"[RECOVERED] {name}: "
                f"{incident['duration_seconds']} seconds"
            )

    def start(self):
        print("=" * 60)
        print("NETBOOST OS - NETWORK INCIDENT MONITOR")
        print("=" * 60)

        detected = RouterDetector.detect()

        router_ip = (
            detected.get("router_ip")
            if detected else "192.168.1.1"
        )

        monitor = NetworkMonitor(router_ip)

        print("Router:", router_ip)
        print("Monitoring started. Press CTRL+C to stop.")

        try:
            while True:
                health = monitor.get_network_health()

                router_online = (
                    health["router"]["status"] == "online"
                )

                internet_online = (
                    health["internet"]["status"] == "online"
                )

                self.update_incident(
                    "router",
                    router_online
                )

                self.update_incident(
                    "internet",
                    internet_online
                )

                print(
                    f"[CHECK] Router: {router_online} | "
                    f"Internet: {internet_online}"
                )

                time.sleep(self.interval)

        except KeyboardInterrupt:
            print("\nMonitoring stopped.")
            print("Incident history:", self.log_file)


if __name__ == "__main__":
    monitor = IncidentMonitor(interval=10)
    monitor.start()