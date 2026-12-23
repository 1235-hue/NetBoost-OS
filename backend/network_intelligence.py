import csv
import re
import subprocess
import time
from collections import deque
from datetime import datetime
from pathlib import Path


class NetworkIntelligence:
    """Monitor Wi-Fi performance and recommend improvements."""

    def __init__(self, interval=15):
        self.interval = interval
        self.signal_history = deque(maxlen=20)

        self.log_path = (
            Path(__file__).resolve().parent.parent
            / "logs"
            / "network_performance.csv"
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
                    "ssid",
                    "signal_percent",
                    "channel",
                    "receive_mbps",
                    "transmit_mbps",
                    "latency_ms"
                ])

    def get_wifi_details(self):
        """Read current Wi-Fi connection information."""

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

            output = result.stdout

            states = re.findall(
                r"^\s*State\s*:\s*(.+)$",
                output,
                re.MULTILINE | re.IGNORECASE
            )

            if not any(
                state.strip().lower() == "connected"
                for state in states
            ):
                return None

            def extract(pattern):
                match = re.search(
                    pattern,
                    output,
                    re.MULTILINE | re.IGNORECASE
                )
                return match.group(1).strip() if match else None

            def number(value, default=None):
                if value is None:
                    return default
                try:
                    return float(value)
                except ValueError:
                    return default

            signal = extract(r"^\s*Signal\s*:\s*(\d+)%")

            ssid = extract(r"^\s*SSID\s*:\s*(.+)$")

            channel = extract(r"^\s*Channel\s*:\s*(\d+)")

            receive_rate = extract(
                r"^\s*Receive rate \(Mbps\)\s*:\s*([\d.]+)"
            )

            transmit_rate = extract(
                r"^\s*Transmit rate \(Mbps\)\s*:\s*([\d.]+)"
            )

            return {
                "ssid": ssid,
                "signal": number(signal),
                "channel": channel,
                "receive_rate": number(receive_rate),
                "transmit_rate": number(transmit_rate)
            }

        except (OSError, subprocess.TimeoutExpired):
            return None

    def test_latency(self, host="1.1.1.1"):
        """Measure latency using a single ICMP request."""

        try:
            result = subprocess.run(
                ["ping", "-n", "1", "-w", "2000", host],
                capture_output=True,
                text=True,
                timeout=5
            )

            if result.returncode != 0:
                return None

            match = re.search(
                r"time[=<]\s*([\d.]+)\s*ms",
                result.stdout,
                re.IGNORECASE
            )

            if match:
                return float(match.group(1))

        except (OSError, subprocess.TimeoutExpired):
            pass

        return None

    def analyze_signal(self, signal):
        """Evaluate current signal quality."""

        if signal is None:
            return "Unknown"

        if signal >= 80:
            return "Excellent"

        if signal >= 60:
            return "Good"

        if signal >= 40:
            return "Fair"

        return "Poor"

    def analyze_variation(self):
        """Compare recent signal measurements."""

        if len(self.signal_history) < 2:
            return "Collecting baseline"

        first = self.signal_history[0]
        latest = self.signal_history[-1]

        difference = latest - first

        if difference >= 10:
            return "Signal improving"

        if difference <= -10:
            return "Signal deteriorating"

        return "Relatively stable"

    def generate_recommendations(self, wifi, latency):
        """Generate rules-based network recommendations."""

        recommendations = []

        signal = wifi.get("signal")
        receive_rate = wifi.get("receive_rate")
        channel = wifi.get("channel")

        if signal is not None and signal < 40:
            recommendations.append(
                "Weak Wi-Fi signal detected. Move closer "
                "to the router or check for obstructions."
            )

        elif signal is not None and signal < 60:
            recommendations.append(
                "Moderate signal detected. Consider "
                "improving router placement."
            )

        if latency is None:
            recommendations.append(
                "Internet ping did not return a measurement. "
                "Check connectivity or ICMP filtering."
            )

        elif latency > 150:
            recommendations.append(
                "High latency detected. Investigate network "
                "congestion and background downloads."
            )

        elif latency > 80:
            recommendations.append(
                "Elevated latency detected. Compare results "
                "at different times."
            )

        if receive_rate is not None and receive_rate < 30:
            recommendations.append(
                "Low Wi-Fi receive link rate detected. "
                "Check signal quality, interference and "
                "wireless adapter capabilities."
            )

        if channel is not None:
            try:
                channel_number = int(channel)

                if channel_number <= 14:
                    recommendations.append(
                        "Connected on a 2.4 GHz channel. "
                        "Consider comparing performance with "
                        "5 GHz if your router supports it."
                    )
            except ValueError:
                pass

        if not recommendations:
            recommendations.append(
                "No obvious problems detected by these "
                "basic checks. Continue monitoring."
            )

        return recommendations

    def save_measurement(self, wifi, latency):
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
                wifi.get("ssid"),
                wifi.get("signal"),
                wifi.get("channel"),
                wifi.get("receive_rate"),
                wifi.get("transmit_rate"),
                latency
            ])

    def start(self):
        print("=" * 60)
        print("NETBOOST OS - NETWORK PERFORMANCE INTELLIGENCE")
        print("=" * 60)

        print("\nMonitoring connected Wi-Fi...")
        print("Press CTRL+C to stop.\n")

        try:
            while True:
                wifi = self.get_wifi_details()

                if wifi is None:
                    print(
                        "[WARNING] No connected Wi-Fi "
                        "interface detected."
                    )

                    time.sleep(self.interval)
                    continue

                signal = wifi["signal"]

                if signal is not None:
                    self.signal_history.append(signal)

                latency = self.test_latency()

                quality = self.analyze_signal(signal)
                variation = self.analyze_variation()

                print("\n" + "=" * 60)
                print("NETWORK PERFORMANCE REPORT")
                print("=" * 60)

                print("Wi-Fi Network:", wifi["ssid"])
                print("Signal Strength:", signal, "%")
                print("Signal Quality:", quality)
                print("Signal Trend:", variation)
                print("Channel:", wifi["channel"])

                print(
                    "Receive Link Rate:",
                    wifi["receive_rate"],
                    "Mbps"
                )

                print(
                    "Transmit Link Rate:",
                    wifi["transmit_rate"],
                    "Mbps"
                )

                print("Internet Latency:", latency, "ms")

                recommendations = self.generate_recommendations(
                    wifi, latency
                )

                print("\nSMART RECOMMENDATIONS")

                for index, recommendation in enumerate(
                    recommendations, 1
                ):
                    print(f"{index}. {recommendation}")

                self.save_measurement(wifi, latency)

                print(
                    f"\nNext measurement in "
                    f"{self.interval} seconds..."
                )

                time.sleep(self.interval)

        except KeyboardInterrupt:
            print("\nMonitoring stopped.")
            print("Log saved to:", self.log_path)


if __name__ == "__main__":
    monitor = NetworkIntelligence(interval=15)
    monitor.start()