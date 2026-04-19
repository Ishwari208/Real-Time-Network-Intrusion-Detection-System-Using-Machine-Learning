import os
import time
import re
from datetime import datetime
from collections import Counter

_LOG_FILE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'alerts.log'))

# In-memory counter for local process (used by pipeline for terminal output)
_local_normal_count = 0
MAX_RECENT = 500
CONFIDENCE_THRESHOLD = 0.50  # Minimum attack probability to classify as attack


def _append_alert(message: str):
    """Write to log file."""
    timestamped = f"[{datetime.now().strftime('%H:%M:%S')}] {message}"
    with open(_LOG_FILE, "a", encoding="utf-8") as f:
        f.write(timestamped + "\n")


def send_alert(ip: str, prediction: int, confidence: float):
    global _local_normal_count

    # Classify as attack if confidence (attack probability) exceeds threshold
    if confidence >= CONFIDENCE_THRESHOLD:
        message = f"[ATTACK] {ip}  confidence={confidence:.2f}"
        print(f"\033[91m{message}\033[0m")  # red
    else:
        _local_normal_count += 1
        message = f"[normal] {ip}  confidence={confidence:.2f}"
        # Only print normal traffic every 50 packets to reduce noise
        if _local_normal_count % 50 == 0:
            print(f"\033[92m{message}\033[0m")  # green

    _append_alert(message)


def clear_log():
    """Clear the alerts log file at startup."""
    try:
        with open(_LOG_FILE, "w", encoding="utf-8") as f:
            f.write("")
    except Exception as e:
        print(f"Warning: Could not clear log file: {e}")


def get_stats():
    """Read stats from log file (works across processes)."""
    attack_count = 0
    normal_count = 0
    recent_alerts = []
    ip_attack_count = Counter()
    
    try:
        if os.path.exists(_LOG_FILE):
            with open(_LOG_FILE, "r", encoding="utf-8") as f:
                lines = f.readlines()
            
            # Read last 500 alerts
            recent_alerts = [line.strip() for line in lines[-MAX_RECENT:]]
            
            # Count attacks and normal, and top IPs
            for line in lines:
                if "[ATTACK]" in line:
                    attack_count += 1
                    # Extract IP from line like "[HH:MM:SS] [ATTACK] 192.168.1.1  confidence=0.51"
                    match = re.search(r'\[ATTACK\]\s+([\d.]+)', line)
                    if match:
                        ip = match.group(1)
                        ip_attack_count[ip] += 1
                elif "[normal]" in line:
                    normal_count += 1
    except Exception as e:
        print(f"Error reading log file: {e}")
    
    # Get top 5 attacking IPs
    top_ips = ip_attack_count.most_common(5)
    
    return {
        "attack_count": attack_count,
        "normal_count": normal_count,
        "recent_alerts": recent_alerts,
        "top_ips": top_ips,
    }
