from network_monitor import NetworkMonitor


def main():

    print("=" * 45)
    print("NETBOOST OS - NETWORK HEALTH MONITOR")
    print("=" * 45)

    router_ip = input(
        "Enter router IP [192.168.1.1]: "
    ).strip()

    if not router_ip:
        router_ip = "192.168.1.1"

    monitor = NetworkMonitor(router_ip)

    print("\nScanning network...\n")

    health = monitor.get_network_health()

    print("Router IP:", health["router_ip"])

    print(
        "Router Status:",
        health["router"]["status"]
    )

    print(
        "Router Latency:",
        health["router"]["latency_ms"],
        "ms"
    )

    print(
        "Internet Status:",
        health["internet"]["status"]
    )

    print(
        "Internet Latency:",
        health["internet"]["latency_ms"],
        "ms"
    )


if __name__ == "__main__":
    main()