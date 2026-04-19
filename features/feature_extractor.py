from scapy.layers.inet import IP, TCP, UDP
import pandas as pd
import joblib
import os

# Load expected feature names from the trained model so we always send the right shape
_model_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'model', 'ids_pipeline.pkl'))
_model = joblib.load(_model_path)
FEATURE_NAMES = list(_model.feature_names_in_)


def extract_features(packet, ip_stats: dict = None) -> pd.DataFrame:
    """
    Extract a feature DataFrame aligned with the model's training features.

    The model was trained on KDD Cup 99 data that was one-hot encoded for:
      - protocol_type  (columns: 1_tcp, 1_udp, 1_icmp)
      - service        (columns: 2_http, 2_ftp, 2_smtp, 2_private, …)
      - flag           (columns: 3_SF, 3_S0, 3_REJ, 3_RSTO, …)

    Numeric columns are labelled '0','4','5',…,'40' matching the encoded positions.
    """

    # Start with all zeros
    row = {f: 0 for f in FEATURE_NAMES}

    pkt_len = len(packet)

    # ── numeric features ────────────────────────────────────────────────────
    row['0'] = 0          # duration – we don't track connection state here
    row['4'] = pkt_len    # src_bytes
    row['5'] = 0          # dst_bytes (unknown at capture time)
    row['6'] = 0          # land
    row['7'] = 0          # wrong_fragment
    row['8'] = 0          # urgent

    # connection-level counters from optional ip_stats dict
    if ip_stats:
        src = getattr(packet, 'src', None)
        stats = ip_stats.get(src, {})
        row['23'] = min(stats.get('count', 1), 511)           # count
        row['24'] = min(stats.get('srv_count', 1), 511)       # srv_count
        row['25'] = stats.get('serror_rate', 0.0)             # serror_rate
        row['26'] = stats.get('srv_serror_rate', 0.0)
        row['29'] = stats.get('same_srv_rate', 1.0)
        row['30'] = stats.get('diff_srv_rate', 0.0)
        row['31'] = stats.get('dst_host_count', 1) / 255.0

    # ── protocol_type (one-hot: columns prefixed '1_') ───────────────────
    if packet.haslayer(TCP):
        proto_col = '1_tcp'
    elif packet.haslayer(UDP):
        proto_col = '1_udp'
    else:
        proto_col = '1_icmp'

    if proto_col in row:
        row[proto_col] = 1

    # ── service (one-hot: columns prefixed '2_') ─────────────────────────
    dst_port = 0
    if packet.haslayer(TCP):
        dst_port = packet[TCP].dport
    elif packet.haslayer(UDP):
        dst_port = packet[UDP].dport

    PORT_SERVICE = {
        80: '2_http', 443: '2_http_443', 8001: '2_http_8001',
        21: '2_ftp', 20: '2_ftp_data',
        25: '2_smtp', 22: '2_ssh', 23: '2_telnet',
        53: '2_domain_u', 110: '2_pop_3', 143: '2_imap4',
        119: '2_nntp', 194: '2_IRC',
    }
    service_col = PORT_SERVICE.get(dst_port, '2_private')
    if service_col in row:
        row[service_col] = 1

    # ── flag (one-hot: columns prefixed '3_') ────────────────────────────
    # Infer TCP flag from the SYN/ACK/RST/FIN bits
    flag_col = '3_SF'   # default: normal established connection
    if packet.haslayer(TCP):
        tcp = packet[TCP]
        flags = tcp.flags
        syn = bool(flags & 0x02)
        ack = bool(flags & 0x10)
        rst = bool(flags & 0x04)
        fin = bool(flags & 0x01)

        if syn and not ack:
            flag_col = '3_S0'   # SYN sent, no reply yet → looks like neptune/SYN flood
        elif syn and ack:
            flag_col = '3_S1'
        elif rst:
            flag_col = '3_RSTO' if ack else '3_RSTR'
        elif fin and ack:
            flag_col = '3_SF'
        else:
            flag_col = '3_OTH'

    if flag_col in row:
        row[flag_col] = 1

    return pd.DataFrame([row])
