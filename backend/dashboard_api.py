import json
from pathlib import Path
import csv

from flask import Flask, jsonify, send_from_directory

from network_monitor import NetworkMonitor
from router_detector import RouterDetector
from network_intelligence import NetworkIntelligence
from smart_diagnostics import SmartDiagnostics

app = Flask(__name__)

ROOT = Path(__file__).resolve().parent.parent
FRONTEND = ROOT / "frontend"
LOGS = ROOT / "logs"


# FRONTEND

@app.route("/")
def home():
    return send_from_directory(FRONTEND, "index.html")


@app.route("/<path:filename>")
def static_files(filename):
    return send_from_directory(FRONTEND, filename)


# NETWORK HEALTH

@app.route("/api/network")
def network_status():
    detected = RouterDetector.detect()

    router_ip = (
        detected.get("router_ip")
        if detected else "192.168.1.1"
    )

    monitor = NetworkMonitor(router_ip)

    return jsonify(monitor.get_network_health())


# SPEED TEST HISTORY

@app.route("/api/speed")
def speed_results():
    file = LOGS / "speed_results.json"

    if not file.exists():
        return jsonify({
            "status": "no_results",
            "results": []
        })

    try:
        with open(file, encoding="utf-8") as f:
            history = json.load(f)

        if not isinstance(history, list):
            history = []

        return jsonify({
            "status": "success",
            "results": history[-20:]
        })

    except (OSError, json.JSONDecodeError):
        return jsonify({
            "status": "error",
            "results": []
        }), 500


# APPLICATION HEALTH

@app.route("/api/health")
def health():
    return jsonify({
        "status": "running",
        "application": "NetBoost OS"
    })


# WI-FI INTELLIGENCE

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
        app.logger.exception("Wi-Fi monitoring failed")

        return jsonify({
            "status": "error",
            "message": "Wi-Fi monitoring failed"
        }), 500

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

        wifi = wifi_monitor.get_wifi_details() or {}

        speed_file = LOGS / "speed_results.json"

        speed = None

        if speed_file.exists():
            try:
                with open(
                    speed_file,
                    encoding="utf-8"
                ) as file:
                    history = json.load(file)

                if isinstance(history, list) and history:
                    speed = history[-1]

            except (OSError, json.JSONDecodeError):
                pass

        diagnosis = SmartDiagnostics.analyze(
            network,
            wifi,
            speed
        )

        return jsonify(diagnosis)

    except Exception:
        app.logger.exception("Smart diagnosis failed")

        return jsonify({
            "status": "error",
            "message": "Unable to analyze network"
        }), 500


@app.route("/api/day-night")
def day_night_analytics():

    file = LOGS / "day_night_performance.csv"

    if not file.exists():
        return jsonify({
            "status": "no_data",
            "day": None,
            "night": None,
            "message": "No monitoring data available yet."
        })

    groups = {
        "DAY": [],
        "NIGHT": []
    }

    try:
        with open(file, encoding="utf-8") as f:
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
                    except ValueError:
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
                    rows, "signal_percent"
                ),
                "average_receive": average(
                    rows, "receive_mbps"
                ),
                "average_transmit": average(
                    rows, "transmit_mbps"
                ),
                "average_latency": average(
                    rows, "latency_ms"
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
        app.logger.exception("Day/night analytics failed")

        return jsonify({
            "status": "error",
            "message": "Unable to read monitoring history."
        }), 500

        
# START SERVER

if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )