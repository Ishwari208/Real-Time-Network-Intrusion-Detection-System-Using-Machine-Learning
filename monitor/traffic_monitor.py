"""
Traffic monitor — tracks rolling per-IP statistics over a sliding window.

The window-based counts (count, srv_count, serror_rate) are the most
important features for the KDD-trained model to distinguish floods from
normal traffic. We keep a fixed window of the last WINDOW_SIZE packets
per source IP so counts grow properly as attacks ramp up.
"""
from collections import defaultdict, deque
import time
import os

_LOG_FILE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'alerts.log'))

WINDOW_SIZE = 100   # rolling window per IP
THRESHOLD   = 20    # packets per 5s before volume alert fires

# ── Per-IP rolling window ────────────────────────────────────────────────────
# Stores last WINDOW_SIZE (service, is_syn, timestamp) tuples per src IP
_windows: dict = defaultdict(lambda: deque(maxlen=WINDOW_SIZE))

# ── Volume alert state ───────────────────────────────────────────────────────
_packet_log  = defaultdict(int)
_start_time  = time.time()


def track_ip(ip: str, service: str = 'other', is_syn: bool = False):
    """Record a packet from/to this IP and fire volume alert if threshold exceeded."""
    global _start_time

    _windows[ip].append((service, is_syn, time.time()))
    _packet_log[ip] += 1

    # Volume-based threshold alert (runs every 5 s)
    if time.time() - _start_time > 5:
        for ip_addr, cnt in list(_packet_log.items()):
            if cnt > THRESHOLD:
                msg = f"[ALERT] Suspicious volume from {ip_addr} ({cnt} packets/5s)"
                print(msg)
                try:
                    with open(_LOG_FILE, "a", encoding="utf-8") as f:
                        f.write(msg + "\n")
                except Exception:
                    pass
        _packet_log.clear()
        _start_time = time.time()


def get_ip_stats(src_ip: str) -> dict:
    """
    Return rolling statistics for src_ip based on the last WINDOW_SIZE packets.
    These map directly to KDD Cup 99 feature columns.
    """
    window = _windows.get(src_ip)
    if not window:
        return {}

    entries = list(window)
    total      = len(entries)
    syn_count  = sum(1 for _, is_syn, _ in entries if is_syn)
    srv_counts = defaultdict(int)
    for svc, _, _ in entries:
        srv_counts[svc] += 1

    most_common_svc = max(srv_counts, key=srv_counts.get) if srv_counts else 'other'
    same_srv        = srv_counts[most_common_svc] / total if total else 1.0
    diff_srv        = 1.0 - same_srv
    serror_rate     = syn_count / total if total else 0.0

    return {
        'count':           total,
        'srv_count':       srv_counts.get(most_common_svc, 1),
        'serror_rate':     serror_rate,
        'srv_serror_rate': serror_rate,
        'same_srv_rate':   same_srv,
        'diff_srv_rate':   diff_srv,
        'dst_host_count':  min(total, 255),
    }
