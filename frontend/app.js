const API_BASE = "";

function updateElement(id, value) {
    const element = document.getElementById(id);

    if (element) {
        element.textContent = value;
    }
}

function formatLatency(value) {
    if (value === null || value === undefined) {
        return "--";
    }

    return `${value} ms`;
}

async function loadNetworkData() {
    try {
        const response = await fetch(`${API_BASE}/api/network`);

        if (!response.ok) {
            throw new Error(`HTTP ${response.status}`);
        }

        const data = await response.json();

        const router = data.router || {};
        const internet = data.internet || {};

        updateElement(
            "router-status",
            router.status || "Unknown"
        );

        updateElement(
            "internet-status",
            internet.status || "Unknown"
        );

        updateElement(
            "router-ip",
            data.router_ip || "--"
        );

        updateElement(
            "router-latency",
            formatLatency(router.latency_ms)
        );

        updateElement(
            "internet-latency",
            formatLatency(internet.latency_ms)
        );

        if (
            router.status === "online" &&
            internet.status === "online"
        ) {
            updateElement("status", "Connected");
        } else {
            updateElement("status", "Connection issue");
        }

        generateRecommendations(data);

    } catch (error) {
        console.error("Network API error:", error);

        updateElement("status", "API unavailable");
        updateElement(
            "recommendations",
            "Unable to retrieve network diagnostics."
        );
    }
}

async function loadSpeedResults() {
    try {
        const response = await fetch(`${API_BASE}/api/speed`);

        if (!response.ok) {
            throw new Error(`HTTP ${response.status}`);
        }

        const data = await response.json();

        const results = Array.isArray(data.results)
            ? data.results
            : [];

        if (results.length === 0) {
            updateElement("download-speed", "No test");
            updateElement("upload-speed", "No test");
            return;
        }

        const latest = results[results.length - 1];

        updateElement(
            "download-speed",
            `${latest.download_mbps} Mbps`
        );

        updateElement(
            "upload-speed",
            `${latest.upload_mbps} Mbps`
        );

    } catch (error) {
        console.error("Speed API error:", error);

        updateElement("download-speed", "Unavailable");
        updateElement("upload-speed", "Unavailable");
    }
}

function generateRecommendations(data) {
    const recommendations = [];

    const router = data.router || {};
    const internet = data.internet || {};

    if (router.status !== "online") {
        recommendations.push(
            "Router did not respond. Check Wi-Fi connectivity or router availability."
        );
    }

    if (internet.status !== "online") {
        recommendations.push(
            "Internet connectivity check failed. Investigate the ISP connection."
        );
    }

    if (
        typeof router.latency_ms === "number" &&
        router.latency_ms > 50
    ) {
        recommendations.push(
            "Elevated router ping latency detected. Monitor for congestion or wireless interference."
        );
    }

    if (
        typeof internet.latency_ms === "number" &&
        internet.latency_ms > 100
    ) {
        recommendations.push(
            "High internet latency detected. Compare wired and wireless performance."
        );
    }

    if (recommendations.length === 0) {
        recommendations.push(
            "No obvious connectivity problems detected."
        );
    }

    updateElement(
        "recommendations",
        recommendations.join("\n")
    );
}

async function refreshDashboard() {
    await Promise.all([
        loadNetworkData(),
        loadSpeedResults()
    ]);
}

refreshDashboard();

setInterval(refreshDashboard, 10000);

async function loadWifiIntelligence() {
    try {
        const response = await fetch("/api/wifi");

        if (!response.ok) {
            throw new Error(`HTTP ${response.status}`);
        }

        const wifi = await response.json();

        if (wifi.status !== "connected") {
            updateElement("wifi-ssid", "Disconnected");
            updateElement("wifi-signal", "--");
            updateElement("wifi-quality", "Unavailable");
            updateElement("wifi-channel", "--");
            updateElement("wifi-receive", "--");
            updateElement("wifi-transmit", "--");
            updateElement(
                "wifi-recommendations",
                wifi.message || "No Wi-Fi connection detected."
            );

            document.getElementById("wifi-progress").value = 0;
            return;
        }

        updateElement(
            "wifi-ssid",
            wifi.ssid || "Unknown"
        );

        updateElement(
            "wifi-signal",
            wifi.signal == null ? "--" : `${wifi.signal}%`
        );

        updateElement(
            "wifi-quality",
            wifi.quality || "Unknown"
        );

        updateElement(
            "wifi-channel",
            wifi.channel ?? "--"
        );

        updateElement(
            "wifi-receive",
            wifi.receive_rate == null
                ? "--"
                : `${wifi.receive_rate} Mbps`
        );

        updateElement(
            "wifi-transmit",
            wifi.transmit_rate == null
                ? "--"
                : `${wifi.transmit_rate} Mbps`
        );

        document.getElementById("wifi-progress").value =
            Math.max(0, Math.min(100, wifi.signal ?? 0));

        const recommendations = Array.isArray(
            wifi.recommendations
        )
            ? wifi.recommendations
            : [];

        updateElement(
            "wifi-recommendations",
            recommendations.join("\n") ||
            "No recommendations available."
        );

    } catch (error) {
        console.error("Wi-Fi monitoring error:", error);

        updateElement(
            "wifi-recommendations",
            "Unable to retrieve Wi-Fi measurements."
        );
    }
}

loadWifiIntelligence();

setInterval(loadWifiIntelligence, 10000);

// =============================================
// NETBOOST OS - LIVE PERFORMANCE ANALYTICS
// =============================================

const MAX_POINTS = 30;

const performanceHistory = {
    signal: [],
    router: [],
    internet: []
};

function addMeasurement(type, value) {
    const history = performanceHistory[type];

    if (value === null || value === undefined) {
        history.push(null);
    } else {
        history.push(Number(value));
    }

    if (history.length > MAX_POINTS) {
        history.shift();
    }
}

function drawChart(canvasId, values, color, maxValue = null) {
    const canvas = document.getElementById(canvasId);

    if (!canvas) return;

    const ctx = canvas.getContext("2d");

    const width = canvas.width;
    const height = canvas.height;

    ctx.clearRect(0, 0, width, height);

    const padding = 35;

    const validValues = values.filter(
        value => value !== null && Number.isFinite(value)
    );

    const maximum = maxValue ||
        Math.max(100, ...validValues);

    // Background grid
    ctx.strokeStyle = "#334155";
    ctx.lineWidth = 1;

    for (let i = 0; i <= 4; i++) {
        const y = padding +
            (i * (height - padding * 2) / 4);

        ctx.beginPath();
        ctx.moveTo(padding, y);
        ctx.lineTo(width - padding, y);
        ctx.stroke();
    }

    // Chart line
    ctx.strokeStyle = color;
    ctx.lineWidth = 3;

    let drawing = false;

    values.forEach((value, index) => {
        if (value === null || !Number.isFinite(value)) {
            drawing = false;
            return;
        }

        const x = padding +
            (index / Math.max(MAX_POINTS - 1, 1)) *
            (width - padding * 2);

        const y = height - padding -
            (Math.min(value, maximum) / maximum) *
            (height - padding * 2);

        if (!drawing) {
            ctx.beginPath();
            ctx.moveTo(x, y);
            drawing = true;
        } else {
            ctx.lineTo(x, y);
        }

        ctx.stroke();
    });
}

async function updatePerformanceCharts() {
    try {
        const [wifiResponse, networkResponse] = await Promise.all([
            fetch("/api/wifi"),
            fetch("/api/network")
        ]);

        if (!wifiResponse.ok || !networkResponse.ok) {
            throw new Error("Performance API unavailable");
        }

        const wifi = await wifiResponse.json();
        const network = await networkResponse.json();

        addMeasurement(
            "signal",
            wifi.status === "connected" ? wifi.signal : null
        );

        addMeasurement(
            "router",
            network.router?.latency_ms
        );

        addMeasurement(
            "internet",
            network.internet?.latency_ms
        );

        drawChart(
            "signal-chart",
            performanceHistory.signal,
            "#22c55e",
            100
        );

        drawChart(
            "router-chart",
            performanceHistory.router,
            "#38bdf8"
        );

        drawChart(
            "internet-chart",
            performanceHistory.internet,
            "#f59e0b"
        );

        const status = document.getElementById("analytics-status");

        if (status) {
            status.textContent =
                `Monitoring active. ${performanceHistory.signal.length} samples collected.`;
        }

    } catch (error) {
        console.error("Analytics error:", error);

        const status = document.getElementById("analytics-status");

        if (status) {
            status.textContent = "Unable to retrieve performance data.";
        }
    }
}

updatePerformanceCharts();

setInterval(updatePerformanceCharts, 10000);

async function loadSmartDiagnostics() {
    try {
        const response = await fetch("/api/diagnostics");

        if (!response.ok) {
            throw new Error(`HTTP ${response.status}`);
        }

        const data = await response.json();

        updateElement(
            "health-score",
            `${data.score}/100`
        );

        updateElement(
            "health-quality",
            data.quality
        );

        const problems = Array.isArray(data.problems)
            ? data.problems
            : [];

        updateElement(
            "detected-problems",
            problems.length
                ? problems.join("\n")
                : "No major problems detected."
        );

        const recommendations = Array.isArray(
            data.recommendations
        )
            ? data.recommendations
            : [];

        updateElement(
            "smart-recommendations",
            recommendations.join("\n")
        );

    } catch (error) {
        console.error("Diagnostics error:", error);

        updateElement(
            "health-quality",
            "Unavailable"
        );

        updateElement(
            "smart-recommendations",
            "Unable to retrieve network diagnosis."
        );
    }
}

loadSmartDiagnostics();

setInterval(loadSmartDiagnostics, 30000);

async function loadDayNightAnalytics() {
    try {
        const response = await fetch("/api/day-night");

        if (!response.ok) {
            throw new Error(`HTTP ${response.status}`);
        }

        const data = await response.json();

        if (data.status !== "success") {
            updateElement(
                "day-night-comparison",
                data.message || "No monitoring data available."
            );
            return;
        }

        const day = data.day || {};
        const night = data.night || {};

        function format(value, unit) {
            return value == null
                ? "--"
                : `${value} ${unit}`;
        }

        updateElement(
            "day-signal",
            format(day.average_signal, "%")
        );

        updateElement(
            "night-signal",
            format(night.average_signal, "%")
        );

        updateElement(
            "day-receive",
            format(day.average_receive, "Mbps")
        );

        updateElement(
            "night-receive",
            format(night.average_receive, "Mbps")
        );

        updateElement(
            "day-latency",
            format(day.average_latency, "ms")
        );

        updateElement(
            "night-latency",
            format(night.average_latency, "ms")
        );

        let comparison = "";

        if (
            day.average_signal != null &&
            night.average_signal != null
        ) {
            const difference =
                night.average_signal - day.average_signal;

            if (difference > 5) {
                comparison =
                    "Nighttime Wi-Fi signal is stronger on average.";
            } else if (difference < -5) {
                comparison =
                    "Daytime Wi-Fi signal is stronger on average.";
            } else {
                comparison =
                    "Daytime and nighttime signal levels are similar.";
            }
        } else {
            comparison =
                "Collect measurements during both periods for comparison.";
        }

        updateElement(
            "day-night-comparison",
            comparison +
            ` Day samples: ${day.samples ?? 0}.` +
            ` Night samples: ${night.samples ?? 0}.`
        );

    } catch (error) {
        console.error("Day/night analytics error:", error);

        updateElement(
            "day-night-comparison",
            "Unable to retrieve day/night analytics."
        );
    }
}

loadDayNightAnalytics();

setInterval(loadDayNightAnalytics, 60000);

// ==================================================
// NETBOOST OS - WIFI BAND INTELLIGENCE
// ==================================================

async function loadBandIntelligence() {
    try {
        const response = await fetch(
            "/api/band-intelligence"
        );

        if (!response.ok) {
            throw new Error(`HTTP ${response.status}`);
        }

        const data = await response.json();

        if (data.status !== "connected") {
            updateElement("current-band", "Disconnected");
            updateElement("band-channel", "--");
            updateElement("band-ssid", "--");
            updateElement("band-signal", "--");
            updateElement("band-receive", "--");
            updateElement("band-transmit", "--");
            updateElement("band-bssid", "--");
            updateElement("band-switching", "--");
            updateElement("access-point-switching", "--");

            updateElement(
                "band-analysis",
                "No active Wi-Fi connection detected."
            );

            return;
        }

        const connection = data.connection || {};

        updateElement(
            "current-band",
            connection.band || "Unknown"
        );

        updateElement(
            "band-channel",
            connection.channel ?? "--"
        );

        updateElement(
            "band-ssid",
            connection.ssid || "Unknown"
        );

        updateElement(
            "band-signal",
            connection.signal == null
                ? "--"
                : `${connection.signal}%`
        );

        updateElement(
            "band-receive",
            connection.receive_mbps == null
                ? "--"
                : `${connection.receive_mbps} Mbps`
        );

        updateElement(
            "band-transmit",
            connection.transmit_mbps == null
                ? "--"
                : `${connection.transmit_mbps} Mbps`
        );

        updateElement(
            "band-bssid",
            connection.bssid || "Unavailable"
        );

        updateElement(
            "band-switching",
            data.band_changed
                ? "Detected"
                : "No change"
        );

        updateElement(
            "access-point-switching",
            data.access_point_changed
                ? "Detected"
                : "No change"
        );

        const messages = [];

        if (data.band_changed) {
            messages.push(
                `Wi-Fi band changed from ${data.previous_band} ` +
                `to ${connection.band}.`
            );
        }

        if (data.access_point_changed) {
            messages.push(
                "Your laptop switched to another access point."
            );
        }

        if (
            connection.signal != null &&
            connection.signal < 30
        ) {
            messages.push(
                "Weak Wi-Fi signal detected. Consider moving " +
                "closer to the access point or improving receiver placement."
            );
        }

        if (
            connection.receive_mbps != null &&
            connection.receive_mbps < 20
        ) {
            messages.push(
                "Low wireless link rate detected. " +
                "Check signal strength and interference."
            );
        }

        if (messages.length === 0) {
            messages.push(
                "No new wireless band changes or obvious " +
                "signal problems detected."
            );
        }

        updateElement(
            "band-analysis",
            messages.join("\n")
        );

    } catch (error) {
        console.error(
            "Wi-Fi Band Intelligence error:",
            error
        );

        updateElement(
            "band-analysis",
            "Unable to retrieve Wi-Fi band information."
        );
    }
}

loadBandIntelligence();

setInterval(loadBandIntelligence, 30000);