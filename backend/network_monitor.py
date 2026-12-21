import platform
import subprocess
import re


class NetworkMonitor:

    def __init__(self, router_ip="192.168.1.1"):
        self.router_ip = router_ip

    def ping(self, host):
        system = platform.system().lower()

        command = ["ping"]

        if system == "windows":
            command += ["-n", "1", "-w", "2000"]
        else:
            command += ["-c", "1", "-W", "2"]

        command.append(host)

        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=5
            )

            output = result.stdout

            if result.returncode == 0:
                match = re.search(
                    r"time[=<]\s*(\d+(?:\.\d+)?)\s*ms",
                    output,
                    re.IGNORECASE
                )

                latency = (
                    float(match.group(1))
                    if match else None
                )

                return {
                    "status": "online",
                    "latency_ms": latency
                }

            return {
                "status": "offline",
                "latency_ms": None
            }

        except (subprocess.TimeoutExpired, OSError):
            return {
                "status": "error",
                "latency_ms": None
            }

    def check_router(self):
        return self.ping(self.router_ip)

    def check_internet(self):
        return self.ping("1.1.1.1")

    def get_network_health(self):

        router = self.check_router()
        internet = self.check_internet()

        return {
            "router_ip": self.router_ip,
            "router": router,
            "internet": internet
        }