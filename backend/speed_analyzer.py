import json
from datetime import datetime
from pathlib import Path

import speedtest


class SpeedAnalyzer:
    """Internet speed testing for NetBoost OS."""

    def __init__(self):
        self.log_directory = (
            Path(__file__).resolve().parent.parent / "logs"
        )

        self.log_directory.mkdir(
            parents=True,
            exist_ok=True
        )

        self.results_file = (
            self.log_directory / "speed_results.json"
        )

    def run_test(self):
        print("=" * 60)
        print("NETBOOST OS - INTERNET SPEED ANALYZER")
        print("=" * 60)

        try:
            print("\n[INFO] Initializing speed test...")

            tester = speedtest.Speedtest(
                timeout=15,
                secure=True
            )

            print("[INFO] Finding the best server...")
            server = tester.get_best_server()

            print(
                f"[SERVER] {server.get('sponsor', 'Unknown')}"
            )

            print("\n[TEST] Measuring download speed...")
            download = tester.download() / 1_000_000

            print("[TEST] Measuring upload speed...")
            upload = tester.upload() / 1_000_000

            results = {
                "timestamp": datetime.now().isoformat(
                    timespec="seconds"
                ),
                "download_mbps": round(download, 2),
                "upload_mbps": round(upload, 2),
                "ping_ms": round(tester.results.ping, 2),
                "server": server.get(
                    "sponsor", "Unknown"
                ),
                "location": server.get(
                    "name", "Unknown"
                )
            }

            self.display_results(results)
            self.generate_recommendations(results)
            self.save_results(results)

            return results

        except speedtest.SpeedtestException as error:
            print(f"\n[ERROR] Speed test failed: {error}")
            return None

        except (OSError, ValueError) as error:
            print(f"\n[ERROR] Network or data error: {error}")
            return None

    def display_results(self, results):
        print("\n" + "=" * 60)
        print("SPEED TEST RESULTS")
        print("=" * 60)

        print(
            f"Download Speed : "
            f"{results['download_mbps']} Mbps"
        )

        print(
            f"Upload Speed   : "
            f"{results['upload_mbps']} Mbps"
        )

        print(
            f"Latency        : "
            f"{results['ping_ms']} ms"
        )

        print(
            f"Server         : "
            f"{results['server']}"
        )

    def generate_recommendations(self, results):
        download = results["download_mbps"]
        upload = results["upload_mbps"]
        ping = results["ping_ms"]

        recommendations = []

        if download < 5:
            recommendations.append(
                "Very low download throughput. "
                "Compare Wi-Fi and Ethernet performance."
            )
        elif download < 25:
            recommendations.append(
                "Moderate download throughput. "
                "Multiple heavy users may experience congestion."
            )
        else:
            recommendations.append(
                "Download throughput is above 25 Mbps."
            )

        if upload < 3:
            recommendations.append(
                "Low upload throughput. "
                "Video calls and uploads may struggle."
            )
        elif upload < 10:
            recommendations.append(
                "Moderate upload throughput."
            )
        else:
            recommendations.append(
                "Upload throughput is above 10 Mbps."
            )

        if ping > 150:
            recommendations.append(
                "High latency detected. Investigate "
                "congestion, Wi-Fi interference, or ISP issues."
            )
        elif ping > 80:
            recommendations.append(
                "Elevated latency. Compare wired and "
                "wireless connection results."
            )
        else:
            recommendations.append(
                "Latency is within the basic monitoring target."
            )

        print("\nSMART RECOMMENDATIONS")

        for index, item in enumerate(
            recommendations, start=1
        ):
            print(f"{index}. {item}")

        print(
            "\nNote: Recommendations are preliminary. "
            "Router capacity requires separate local testing."
        )

    def save_results(self, results):
        history = []

        if self.results_file.exists():
            try:
                with open(
                    self.results_file,
                    "r",
                    encoding="utf-8"
                ) as file:
                    existing = json.load(file)

                if isinstance(existing, list):
                    history = existing

            except (OSError, json.JSONDecodeError):
                backup = self.results_file.with_name(
                    "speed_results_backup_"
                    + datetime.now().strftime("%Y%m%d_%H%M%S%f")
                    + ".json"
                )

                self.results_file.rename(backup)

                print(
                    f"[WARNING] Previous history backed up: "
                    f"{backup}"
                )

        history.append(results)

        with open(
            self.results_file,
            "w",
            encoding="utf-8"
        ) as file:
            json.dump(history, file, indent=4)

        print("\n[SUCCESS] Speed test completed!")
        print(f"[LOG] Results saved to: {self.results_file}")


if __name__ == "__main__":
    analyzer = SpeedAnalyzer()
    analyzer.run_test()