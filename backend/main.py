from network_monitor import NetworkMonitor
from router_detector import RouterDetector


def main():

    print("=" * 50)
    print("NETBOOST OS - NETWORK DIAGNOSTICS")
    print("=" * 50)

    print("\nDetecting router automatically...\n")

    network = RouterDetector.detect()

    if network:

        router_ip = network["router_ip"]

        print("Router detected successfully!")
        print("Router IP:", router_ip)
        print("Local IP:", network.get("local_ip"))
        print("Interface:", network.get("interface"))

    else:

        print("Automatic detection unavailable.")

        router_ip = input(
            "Enter your router IP [192.168.1.1]: "
        ).strip()

        if not router_ip:
            router_ip = "192.168.1.1"

    monitor = NetworkMonitor(router_ip)

    print("\nRunning network diagnostics...\n")

    health = monitor.get_network_health()

    print("Router Status:", health["router"]["status"])
    print("Router Latency:", health["router"]["latency_ms"], "ms")

    print("Internet Status:", health["internet"]["status"])
    print("Internet Latency:", health["internet"]["latency_ms"], "ms")

    print("\nDiagnostics completed.")


if __name__ == "__main__":
    main()