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