class SmartDiagnostics:
    """Analyze network measurements and generate recommendations."""

    @staticmethod
    def analyze(network, wifi, speed=None):
        score = 100
        recommendations = []
        problems = []

        router = network.get("router") or {}
        internet = network.get("internet") or {}

        router_online = router.get("status") == "online"
        internet_online = internet.get("status") == "online"

        if not router_online:
            score -= 30
            problems.append("Router connectivity check failed")
            recommendations.append(
                "Check your Wi-Fi connection, router power, "
                "and gateway availability."
            )

        if not internet_online:
            score -= 30
            problems.append("Internet connectivity check failed")
            recommendations.append(
                "Check the WAN connection and ISP service. "
                "A failed ping may also indicate ICMP filtering."
            )

        signal = wifi.get("signal")

        if signal is not None:
            if signal < 30:
                score -= 25
                problems.append("Very weak Wi-Fi signal")
                recommendations.append(
                    "Move closer to the router and check for "
                    "walls, interference, or poor placement."
                )

            elif signal < 50:
                score -= 15
                problems.append("Weak Wi-Fi signal")
                recommendations.append(
                    "Improve router placement or reduce obstacles."
                )

        receive_rate = wifi.get("receive_rate")

        if receive_rate is not None and receive_rate < 10:
            score -= 15
            problems.append("Low Wi-Fi receive link rate")
            recommendations.append(
                "Compare 2.4 GHz and 5 GHz performance. "
                "Check signal quality and adapter capabilities."
            )

        internet_latency = internet.get("latency_ms")

        if internet_latency is not None:
            if internet_latency > 150:
                score -= 20
                problems.append("High internet latency")
                recommendations.append(
                    "Investigate congestion and compare "
                    "Ethernet versus Wi-Fi latency."
                )

            elif internet_latency > 80:
                score -= 10
                problems.append("Elevated internet latency")

        if speed:
            download = speed.get("download_mbps")
            upload = speed.get("upload_mbps")

            if download is not None and download < 5:
                score -= 15
                problems.append("Low download throughput")
                recommendations.append(
                    "Run another speed test near the router, "
                    "then compare with an Ethernet connection."
                )

            if upload is not None and upload < 1:
                score -= 10
                problems.append("Low upload throughput")
                recommendations.append(
                    "Check ISP upload performance and "
                    "background network activity."
                )

        score = max(0, min(100, score))

        if score >= 85:
            quality = "Excellent"
        elif score >= 70:
            quality = "Good"
        elif score >= 50:
            quality = "Fair"
        elif score >= 30:
            quality = "Poor"
        else:
            quality = "Critical"

        if not recommendations:
            recommendations.append(
                "No major problems detected by the available checks."
            )

        return {
            "score": score,
            "quality": quality,
            "problems": problems,
            "recommendations": recommendations
        }