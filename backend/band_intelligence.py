import csv
import json
import re
import subprocess
from datetime import datetime
from pathlib import Path


class BandIntelligence:
    """
    NetBoost OS Wi-Fi Band Intelligence.

    Features:
    - Detect connected Wi-Fi network
    - Identify 2.4 GHz and 5 GHz bands
    - Identify wireless channel
    - Detect access point BSSID
    - Monitor signal strength
    - Monitor Wi-Fi link rates
    - Detect band and access point changes
    - Save connection history
    """

    ROOT = Path(__file__).resolve().parent.parent
    LOG_FILE = ROOT / "logs" / "wifi_band_history.csv"

    @staticmethod
    def get_band(channel, radio_type=None):
        """Identify Wi-Fi band using channel and radio information."""

        if channel is None:
            return "Unknown"

        try:
            channel = int(channel)

            if 1 <= channel <= 14:
                return "2.4 GHz"

            if 32 <= channel <= 177:
                return "5 GHz"

            return "Unknown"

        except (ValueError, TypeError):
            return "Unknown"

    @staticmethod
    def get_connection():
        """Retrieve current Windows Wi-Fi connection details."""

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

            def extract(pattern):
                match = re.search(
                    pattern,
                    output,
                    re.MULTILINE | re.IGNORECASE
                )

                return match.group(1).strip() if match else None

            state = extract(
                r"^\s*State\s*:\s*(.+)$"
            )

            if state is None or state.lower() != "connected":
                return None

            ssid = extract(
                r"^\s*SSID\s*:\s*(.+)$"
            )

            bssid = extract(
                r"^\s*BSSID\s*:\s*(.+)$"
            )

            channel = extract(
                r"^\s*Channel\s*:\s*(\d+)"
            )

            signal = extract(
                r"^\s*Signal\s*:\s*(\d+)%"
            )

            receive = extract(
                r"^\s*Receive rate \(Mbps\)\s*:\s*([\d.]+)"
            )

            transmit = extract(
                r"^\s*Transmit rate \(Mbps\)\s*:\s*([\d.]+)"
            )

            band = BandIntelligence.get_band(channel)

            return {
                "timestamp": datetime.now().isoformat(
                    timespec="seconds"
                ),
                "ssid": ssid,
                "bssid": bssid,
                "channel": channel,
                "band": band,
                "signal": float(signal) if signal else None,
                "receive_mbps": (
                    float(receive) if receive else None
                ),
                "transmit_mbps": (
                    float(transmit) if transmit else None
                )
            }

        except (
            OSError,
            subprocess.TimeoutExpired,
            ValueError
        ) as error:

            print("[ERROR] Wi-Fi detection failed:", error)

            return None

    @classmethod
    def load_previous(cls):
        """Load the last saved connection measurement."""

        if not cls.LOG_FILE.exists():
            return None

        try:
            with open(
                cls.LOG_FILE,
                newline="",
                encoding="utf-8"
            ) as file:

                reader = csv.DictReader(file)

                previous = None

                for row in reader:
                    previous = row

                return previous

        except (OSError, csv.Error):
            return None

    @classmethod
    def save_measurement(cls, data):
        """Save Wi-Fi connection measurements."""

        cls.LOG_FILE.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        fields = [
            "timestamp",
            "ssid",
            "bssid",
            "channel",
            "band",
            "signal",
            "receive_mbps",
            "transmit_mbps"
        ]

        new_file = (
            not cls.LOG_FILE.exists()
            or cls.LOG_FILE.stat().st_size == 0
        )

        with open(
            cls.LOG_FILE,
            "a",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=fields
            )

            if new_file:
                writer.writeheader()

            writer.writerow(data)

    @classmethod
    def analyze(cls):
        """Analyze current connection and detect changes."""

        connection = cls.get_connection()

        if connection is None:
            return {
                "status": "disconnected",
                "connection": None,
                "previous_band": None,
                "band_changed": False,
                "access_point_changed": False
            }

        previous = cls.load_previous()

        band_changed = False
        access_point_changed = False

        if previous:
            band_changed = (
                previous.get("band") != connection["band"]
            )

            access_point_changed = (
                previous.get("bssid") != connection["bssid"]
            )

        cls.save_measurement(connection)

        return {
            "status": "connected",
            "connection": connection,
            "previous_band": (
                previous.get("band") if previous else None
            ),
            "band_changed": band_changed,
            "access_point_changed": access_point_changed
        }


if __name__ == "__main__":

    print("=" * 60)
    print("NETBOOST OS - WIFI BAND INTELLIGENCE")
    print("=" * 60)

    result = BandIntelligence.analyze()

    print(json.dumps(result, indent=4))