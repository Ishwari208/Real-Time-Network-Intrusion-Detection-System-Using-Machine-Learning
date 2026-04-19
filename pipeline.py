from capture.packet_capture import start_capture
from features.feature_extractor import extract_features
from detection.predictor import predict
from alerts.alert_manager import send_alert, clear_log
from monitor.traffic_monitor import track_ip, get_ip_stats
from scapy.layers.inet import IP, TCP, UDP

packet_counter = 0

PORT_SERVICE = {
    80: 'http', 8080: 'http', 443: 'https', 8443: 'https',
    21: 'ftp', 20: 'ftp_data', 22: 'ssh', 23: 'telnet',
    25: 'smtp', 53: 'dns', 110: 'pop_3', 143: 'imap4',
}


def process_packet(packet):
    global packet_counter

    if not packet.haslayer(IP):
        return

    ip_pkt = packet[IP]
    packet_counter += 1

    try:
        is_syn  = False
        dst_port = 0

        if ip_pkt.haslayer(TCP):
            tcp      = ip_pkt[TCP]
            dst_port = tcp.dport
            flags    = int(tcp.flags)
            is_syn   = bool(flags & 0x02) and not bool(flags & 0x10)
        elif ip_pkt.haslayer(UDP):
            dst_port = ip_pkt[UDP].dport

        service = PORT_SERVICE.get(dst_port, 'private')

        # Update rolling window for source IP
        track_ip(ip_pkt.src, service=service, is_syn=is_syn)

        # Get per-IP rolling stats for feature extraction
        stats = get_ip_stats(ip_pkt.src)

        # Build properly encoded feature DataFrame
        features_df = extract_features(ip_pkt, ip_stats={ip_pkt.src: stats})

        # ML prediction
        prediction, confidence = predict(features_df)

        send_alert(ip_pkt.src, prediction, confidence)

    except Exception as e:
        print(f"Packet skipped: {e}")


def start_system():
    print("Starting Real-Time Intrusion Detection System")
    print("Clearing previous alerts log...")
    clear_log()
    print("Listening on all interfaces (use Ctrl+C to stop)...")
    start_capture(process_packet)


if __name__ == "__main__":
    start_system()
