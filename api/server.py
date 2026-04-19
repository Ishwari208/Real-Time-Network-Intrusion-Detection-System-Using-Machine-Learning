from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import os, sys

# Ensure project root is on path so imports work regardless of CWD
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import alerts.alert_manager as alert_manager

app = FastAPI(title="IDS API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG_FILE = os.path.join(BASE_DIR, "alerts.log")
DASHBOARD_FILE = os.path.join(BASE_DIR, "frontend", "dashboard.html")


@app.get("/")
def home():
    return {"message": "IDS Running", "status": "ok"}


@app.get("/dashboard.html")
def get_dashboard():
    """Serve the dashboard HTML file"""
    return FileResponse(DASHBOARD_FILE, media_type="text/html")


@app.get("/alerts")
def get_alerts():
    """Return recent alerts, running totals, and top attacking IPs from log file."""
    stats = alert_manager.get_stats()
    # Convert top_ips from Counter tuples to list of dicts
    top_ips_list = [{"ip": ip, "count": count} for ip, count in stats.get("top_ips", [])]
    return {
        "alerts": stats["recent_alerts"],
        "normal_count": stats["normal_count"],
        "attack_count": stats["attack_count"],
        "top_ips": top_ips_list,
    }


@app.get("/alerts/log")
def get_log(limit: int = 200):
    """Read the last `limit` lines from the log file on disk."""
    try:
        with open(LOG_FILE, "r", encoding="utf-8") as f:
            lines = f.readlines()
        return {"lines": [l.strip() for l in lines[-limit:]]}
    except FileNotFoundError:
        return {"lines": []}
