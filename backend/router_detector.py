import json
import subprocess


class RouterDetector:
    """Detect the active Windows network gateway."""

    @staticmethod
    def detect():

        powershell_script = r"""
        $route = Get-NetRoute -DestinationPrefix '0.0.0.0/0' |
            Where-Object {
                $_.NextHop -ne '0.0.0.0'
            } |
            Sort-Object RouteMetric, InterfaceMetric |
            Select-Object -First 1

        if ($route) {
            $adapter = Get-NetAdapter -InterfaceIndex $route.InterfaceIndex

            $ip = Get-NetIPAddress `
                -InterfaceIndex $route.InterfaceIndex `
                -AddressFamily IPv4 |
                Where-Object {
                    $_.IPAddress -notlike '169.254.*'
                } |
                Select-Object -First 1

            @{
                router_ip = $route.NextHop
                local_ip = $ip.IPAddress
                interface = $adapter.Name
            } | ConvertTo-Json -Compress
        }
        """

        try:
            result = subprocess.run(
                [
                    "powershell.exe",
                    "-NoProfile",
                    "-Command",
                    powershell_script
                ],
                capture_output=True,
                text=True,
                timeout=10
            )

            if result.returncode != 0:
                return None

            output = result.stdout.strip()

            if not output:
                return None

            data = json.loads(output)

            if not data.get("router_ip"):
                return None

            return data

        except (
            subprocess.TimeoutExpired,
            OSError,
            json.JSONDecodeError
        ):
            return None
