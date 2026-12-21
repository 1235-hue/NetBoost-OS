async function refreshNetwork() {
  const status = document.querySelector("#status");

  try {
    const response = await fetch("/api/network");
    if (!response.ok) throw new Error(`HTTP ${response.status}`);

    const data = await response.json();
    const totalReceived = data.interfaces.reduce(
      (sum, item) => sum + item.bytes_received,
      0,
    );
    const totalSent = data.interfaces.reduce(
      (sum, item) => sum + item.bytes_sent,
      0,
    );

    document.querySelector("#interface-count").textContent =
      data.interface_count;
    document.querySelector("#bytes-received").textContent =
      formatBytes(totalReceived);
    document.querySelector("#bytes-sent").textContent = formatBytes(totalSent);

    document.querySelector("#interface-list").innerHTML = data.interfaces
      .map(
        (item) => `
          <article class="interface">
            <span class="interface-name">${escapeHtml(item.name)}</span>
            <span class="interface-stat">Downloaded<strong>${item.bytes_received_human}</strong></span>
            <span class="interface-stat">Uploaded<strong>${item.bytes_sent_human}</strong></span>
          </article>
        `,
      )
      .join("");

    status.textContent = "Online";
    status.className = "status online";
  } catch (error) {
    status.textContent = "Offline";
    status.className = "status";
  }
}

function formatBytes(value) {
  const units = ["B", "KB", "MB", "GB", "TB"];
  let amount = value;
  for (const unit of units) {
    if (amount < 1024 || unit === units.at(-1)) {
      return `${amount.toFixed(1)} ${unit}`;
    }
    amount /= 1024;
  }
}

function escapeHtml(value) {
  const element = document.createElement("span");
  element.textContent = value;
  return element.innerHTML;
}

refreshNetwork();
setInterval(refreshNetwork, 5000);
