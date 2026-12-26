import csv
import json
from pathlib import Path

from flask import Flask, jsonify, send_from_directory

from network_monitor import NetworkMonitor
from router_detector import RouterDetector
from network_intelligence import NetworkIntelligence
from smart_diagnostics import SmartDiagnostics
from band_intelligence import BandIntelligence


# ==========================================================
# NETBOOST OS - DASHBOARD API
# ==========================================================

app = Flask(__name__)

ROOT = Path(__file__).resolve().parent.parent
FRONTEND = ROOT / "frontend"
LOGS = ROOT / "logs"

LOGS.mkdir(parents=True, exist_ok=True)


# ==========================================================
# FRONTEND
# ==========================================================

@app.route("/")
def home():
    return send_from_directory(
        FRONTEND,
        "index.html"
    )


@app.route("/<path:filename>")
def static_files(filename):
    return send_from_directory(
        FRONTEND,
        filename
    )


# ==========================================================
# APPLICATION HEALTH
# ==========================================================

@app.route("/api/health")
def health():
    return jsonify({
        "status": "running",
        "application": "NetBoost OS"
    })


# ==========================================================
# NETWORK HEALTH
# ==========================================================

@app.route("/api/network")
def network_status():
    try:
        detected = RouterDetector.detect()

        router_ip = (
            detected.get("router_ip")
            if detected else "192.168.1.1"
        )

        monitor = NetworkMonitor(router_ip)

        network = monitor.get_network_health()

        return jsonify(network)

    except Exception:
        app.logger.exception(
            "Network health monitoring failed"
        )

        return jsonify({
            "status": "error",
            "message": "Unable to retrieve network health"
        }), 500


# ==========================================================
# SPEED TEST HISTORY
# ==========================================================

@app.route("/api/speed")
def speed_results():
    file = LOGS / "speed_results.json"

    if not file.exists():
        return jsonify({
            "status": "no_results",
            "results": []
        })

    try:
        with open(
            file,
            "r",
            encoding="utf-8"
        ) as f:
            results = json.load(f)

        if not isinstance(results, list):
            results = []

        return jsonify({
            "status": "success",
            "results": results[-20:]
        })

    except (OSError, json.JSONDecodeError):
        app.logger.exception(
            "Failed to read speed test history"
        )

        return jsonify({
            "status": "error",
            "results": []
        }), 500


# ==========================================================
# LIVE WI-FI INTELLIGENCE
# ==========================================================

@app.route("/api/wifi")
def wifi_status():
    try:
        monitor = NetworkIntelligence()

        wifi = monitor.get_wifi_details()

        if wifi is None:
            return jsonify({
                "status": "disconnected",
                "message": "No active Wi-Fi connection detected"
            })

        signal = wifi.get("signal")

        quality = monitor.analyze_signal(signal)

        recommendations = monitor.generate_recommendations(
            wifi,
            None
        )

        return jsonify({
            "status": "connected",
            "ssid": wifi.get("ssid"),
            "signal": signal,
            "quality": quality,
            "channel": wifi.get("channel"),
            "receive_rate": wifi.get("receive_rate"),
            "transmit_rate": wifi.get("transmit_rate"),
            "recommendations": recommendations
        })

    except Exception:
        app.logger.exception(
            "Wi-Fi monitoring failed"
        )

        return jsonify({
            "status": "error",
            "message": "Unable to retrieve Wi-Fi information"
        }), 500


# ==========================================================
# SMART NETWORK DIAGNOSTICS
# ==========================================================

@app.route("/api/diagnostics")
def smart_diagnostics():
    try:
        detected = RouterDetector.detect()

        router_ip = (
            detected.get("router_ip")
            if detected else "192.168.1.1"
        )

        network = NetworkMonitor(
            router_ip
        ).get_network_health()

        wifi_monitor = NetworkIntelligence()

        wifi = (
            wifi_monitor.get_wifi_details()
            or {}
        )

        speed_file = (
            LOGS / "speed_results.json"
        )

        speed = None

        if speed_file.exists():
            try:
                with open(
                    speed_file,
                    "r",
                    encoding="utf-8"
                ) as file:
                    history = json.load(file)

                if isinstance(history, list) and history:
                    speed = history[-1]

            except (OSError, json.JSONDecodeError):
                app.logger.warning(
                    "Unable to read saved speed results"
                )

        diagnosis = SmartDiagnostics.analyze(
            network,
            wifi,
            speed
        )

        return jsonify(diagnosis)

    except Exception:
        app.logger.exception(
            "Smart network diagnosis failed"
        )

        return jsonify({
            "status": "error",
            "message": "Unable to analyze network"
        }), 500


# ==========================================================
# DAY VS NIGHT ANALYTICS
# ==========================================================

@app.route("/api/day-night")
def day_night_analytics():
    file = (
        LOGS / "day_night_performance.csv"
    )

    if not file.exists():
        return jsonify({
            "status": "no_data",
            "day": None,
            "night": None,
            "message": "No monitoring data available yet"
        })

    groups = {
        "DAY": [],
        "NIGHT": []
    }

    try:
        with open(
            file,
            "r",
            encoding="utf-8"
        ) as f:

            reader = csv.DictReader(f)

            for row in reader:
                period = row.get("period")

                if period in groups:
                    groups[period].append(row)

        def average(rows, field):
            values = []

            for row in rows:
                value = row.get(field)

                if value:
                    try:
                        values.append(float(value))
                    except (ValueError, TypeError):
                        continue

            if not values:
                return None

            return round(
                sum(values) / len(values),
                2
            )

        def summarize(rows):
            return {
                "samples": len(rows),
                "average_signal": average(
                    rows,
                    "signal_percent"
                ),
                "average_receive": average(
                    rows,
                    "receive_mbps"
                ),
                "average_transmit": average(
                    rows,
                    "transmit_mbps"
                ),
                "average_latency": average(
                    rows,
                    "latency_ms"
                )
            }

        day = summarize(groups["DAY"])
        night = summarize(groups["NIGHT"])

        return jsonify({
            "status": "success",
            "day": day,
            "night": night
        })

    except (OSError, csv.Error):
        app.logger.exception(
            "Day/night analytics failed"
        )

        return jsonify({
            "status": "error",
            "message": "Unable to read monitoring history"
        }), 500


# ==========================================================
# WI-FI BAND INTELLIGENCE
# ==========================================================

@app.route("/api/band-intelligence")
def band_intelligence():
    try:
        result = BandIntelligence.analyze()

        return jsonify(result)

    except Exception:
        app.logger.exception(
            "Wi-Fi band intelligence failed"
        )

        return jsonify({
            "status": "error",
            "message": "Unable to analyze Wi-Fi band"
        }), 500


# ==========================================================
# NETWORK INCIDENT HISTORY
# ==========================================================

@app.route("/api/incidents")
def incident_history():
    file = (
        LOGS / "network_incidents.json"
    )

    if not file.exists():
        return jsonify({
            "status": "success",
            "incidents": []
        })

    try:
        with open(
            file,
            "r",
            encoding="utf-8"
        ) as f:
            incidents = json.load(f)

        if not isinstance(incidents, list):
            incidents = []

        return jsonify({
            "status": "success",
            "incidents": incidents[-20:]
        })

    except (OSError, json.JSONDecodeError):
        app.logger.exception(
            "Incident history retrieval failed"
        )

        return jsonify({
            "status": "error",
            "incidents": []
        }), 500


# ==========================================================
# LOCATION-BASED WI-FI ANALYTICS
# ==========================================================

@app.route("/api/locations")
def location_analytics():
    file = (
        LOGS / "location_performance.csv"
    )

    if not file.exists():
        return jsonify({
            "status": "no_data",
            "locations": []
        })

    groups = {}

    try:
        with open(
            file,
            "r",
            encoding="utf-8"
        ) as f:

            reader = csv.DictReader(f)

            for row in reader:
                location = row.get("location")

                if location:
                    groups.setdefault(
                        location,
                        []
                    ).append(row)

        def average(rows, field):
            values = []

            for row in rows:
                value = row.get(field)

                if value:
                    try:
                        values.append(float(value))
                    except (ValueError, TypeError):
                        continue

            if not values:
                return None

            return round(
                sum(values) / len(values),
                2
            )

        results = []

        for location, rows in groups.items():
            results.append({
                "location": location,
                "samples": len(rows),
                "average_signal": average(
                    rows,
                    "signal_percent"
                ),
                "average_receive": average(
                    rows,
                    "receive_mbps"
                ),
                "average_transmit": average(
                    rows,
                    "transmit_mbps"
                ),
                "average_latency": average(
                    rows,
                    "latency_ms"
                )
            })

        results.sort(
            key=lambda item: (
                item["average_signal"]
                if item["average_signal"] is not None
                else -1
            ),
            reverse=True
        )

        return jsonify({
            "status": "success",
            "locations": results
        })

    except (OSError, csv.Error):
        app.logger.exception(
            "Location analytics failed"
        )

        return jsonify({
            "status": "error",
            "locations": []
        }), 500


# ==========================================================
# START NETBOOST OS
# ==========================================================

if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )