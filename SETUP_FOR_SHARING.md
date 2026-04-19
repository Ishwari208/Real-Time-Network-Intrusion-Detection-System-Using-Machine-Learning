# Setup & Run Guide for New Systems

**For: Friends/Team Members running this project on their computers**

---

## Prerequisites Check

Before starting, make sure your system has:

### 1. Python 3.8+ Installed
Check if you have Python:
```powershell
python --version
```

If not, download from: https://www.python.org/downloads/

Make sure to **CHECK "Add Python to PATH"** during installation!

### 2. Git (Optional, only if cloning)
```powershell
git --version
```

---

## Step-by-Step Setup Process

### Step 1: Get the Project Folder

**Option A: Copy from friend**
- Get the entire `network-intrusion-detection-ml-fixed` folder
- Extract it somewhere on your computer

**Option B: Clone from GitHub**
```powershell
git clone <repository-url>
cd network-intrusion-detection-ml-fixed
```

---

### Step 2: Open the Project Folder

Navigate to the inner folder:
```powershell
cd network-intrusion-detection-ml-fixed
```

Your terminal should show:
```
C:\Users\YourName\....\network-intrusion-detection-ml-fixed\network-intrusion-detection-ml-fixed>
```

---

### Step 3: Create Virtual Environment

**Windows:**
```powershell
python -m venv .venv  <-- in the terminal run this 
.\.venv\Scripts\Activate.ps1
```

**Mac/Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

✅ Your terminal should now show `(.venv)` at the beginning.

---

### Step 4: Install Dependencies

```powershell
pip install -r requirements.txt
```

**This will install:**
- scapy (packet capture)
- pandas (data processing)
- scikit-learn (ML model)
- FastAPI (API server)
- uvicorn (web server)
- joblib (model loading)

⏳ Wait for installation to complete (2-5 minutes depending on internet speed)

---

### Step 5: Run the System (Automatic - Easiest)

```powershell
python run_ids_frontend.py
```

**What happens automatically:**
1. ✅ Admin terminal opens (pipeline starts)
2. ✅ API server starts (port 8000)
3. ✅ Browser opens dashboard automatically
4. ✅ System ready to use!

⏳ Wait 10-20 seconds for everything to start.

---

## Verify System is Running

### Check 1: Dashboard Opens
- Browser should open: `http://localhost:8000/dashboard.html`
- Shows: "🟢 NETWORK INTRUSION DETECTION - LIVE"
- Shows counters: Normal packets, Attacks, Attack Rate

### Check 2: Three Windows Visible
You should see:
1. **Terminal 1** - Pipeline running ("Listening on all interfaces")
2. **Terminal 2** - API Server running ("Uvicorn running on 0.0.0.0:8000")
3. **Browser** - Dashboard with live data

### Check 3: Console Output
You should see color-coded packet information:
```
🟢 NORMAL: 192.168.1.100 → 80 | Confidence: 89%
🟢 NORMAL: 10.0.0.50 → 443 | Confidence: 96%
```

---

## Test with Simulated Attack (Optional)

To verify detection is working, simulate an attack:

**Open new terminal** and run:
```powershell
# First, activate virtual environment if not already done
.\.venv\Scripts\Activate.ps1

# Then run attack simulator
python attack_simulator.py
```

**Expected results:**
- Dashboard attack counter increases
- Red alerts appear: `🔴 ATTACK from 203.0.113.45`
- attacks.log file gets updated

---

## Understanding What's Running

```
┌─────────────────────────────────────────────────────────┐
│                   YOUR SYSTEM NOW HAS                   │
├─────────────────────────────────────────────────────────┤
│                                                         │
│ TERMINAL 1 (IDS Pipeline):                            │
│ ├─ Sniffs network packets                              │
│ ├─ Analyzes traffic                                    │
│ ├─ Detects attacks                                     │
│ └─ Logs alerts to alerts.log                          │
│                                                         │
│ TERMINAL 2 (API Server):                              │
│ ├─ Serves dashboard on localhost:8000                 │
│ ├─ Provides JSON data to dashboard                    │
│ └─ Real-time updates every 2 seconds                  │
│                                                         │
│ BROWSER (Dashboard):                                  │
│ ├─ Shows live attack statistics                        │
│ ├─ Displays attacking IPs                              │
│ ├─ Shows confidence scores                             │
│ └─ Updates in real-time                               │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

---

## Common Issues & Solutions

### Issue 1: Python Not Recognized
```
Error: 'python' is not recognized as an internal or external command
```

**Solution:**
- Reinstall Python with "Add Python to PATH" checked
- Or use full path: `C:\Python\python.exe --version`
- Restart terminal after installation

---

### Issue 2: Permission Denied Error

```
Error: cannot access .venv\Scripts\Activate.ps1 because it is not digitally signed
```

**Solution (Windows PowerShell):**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

Then try activation again.

---

### Issue 3: Port 8000 Already in Use

```
Error: Address already in use
```

**Solution:**
- Close other applications using port 8000
- Or use different port:
```powershell
python -m uvicorn api.server:app --host 0.0.0.0 --port 8001
```
Then visit: `http://localhost:8001/dashboard.html`

---

### Issue 4: Dashboard Shows 0 Packets

```
Dashboard shows:
- Normal: 0
- Attacks: 0
```

**Solution:**
- Wait 30-60 seconds for system to capture packets
- Make sure network interface is active
- Check pipeline terminal for errors
- Try visiting multiple websites to generate traffic

---

### Issue 5: ML Model Not Found

```
Error: No such file or directory 'model/ids_pipeline.pkl'
```

**Solution:**
- Verify `model` folder exists in project
- Check `ids_pipeline.pkl` file is inside
- If missing, copy from original shared folder

---

## Full Command Reference

### Activate Virtual Environment
```powershell
# Windows
.\.venv\Scripts\Activate.ps1

# Mac/Linux
source .venv/bin/activate
```

### Install Dependencies
```powershell
pip install -r requirements.txt
```

### Run Full System (Recommended)
```powershell
python run_ids_frontend.py
```

### Run Individual Components
```powershell
# Terminal 1: Pipeline
python pipeline.py

# Terminal 2: API Server
python -m uvicorn api.server:app --host 0.0.0.0 --port 8000

# Terminal 3: Dashboard
# Open browser to http://localhost:8000/dashboard.html

# Terminal 4: Test Attacks (Optional)
python attack_simulator.py
```

---

## File Structure (What You'll See)

```
network-intrusion-detection-ml-fixed/
├── .venv/                          (Virtual environment)
├── alerts/
│   └── alert_manager.py           (Handles alerts)
├── api/
│   └── server.py                  (FastAPI server)
├── capture/
│   └── packet_capture.py          (Sniffs packets)
├── detection/
│   └── predictor.py               (ML predictor)
├── features/
│   └── feature_extractor.py       (Converts to ML format)
├── frontend/
│   └── dashboard.html             (Web dashboard)
├── model/
│   └── ids_pipeline.pkl           (ML model - IMPORTANT)
├── monitor/
│   └── traffic_monitor.py         (Tracks stats)
├── pipeline.py                    (Main detection pipeline)
├── attack_simulator.py            (Test attacks)
├── run_ids_frontend.py            (Run everything)
├── README.md                      (Project info)
├── COMPLETE_GUIDE.md              (Full documentation)
├── requirements.txt               (Python dependencies)
└── alerts.log                     (Attack log file)
```

---

## What Happens When Running

### Timeline After Running `python run_ids_frontend.py`:

```
Time: 0 seconds
  └─ Script starts

Time: 2-3 seconds
  ├─ Terminal 1 opens (Pipeline initializes)
  ├─ "Listening on all interfaces"
  └─ Starts capturing packets

Time: 5-6 seconds
  ├─ Terminal 2 opens (API Server starts)
  ├─ "Uvicorn running on 0.0.0.0:8000"
  └─ Ready to serve data

Time: 7-8 seconds
  ├─ Browser opens automatically
  ├─ Dashboard loads
  └─ Shows real-time metrics

Time: 10-20 seconds
  ├─ First packets appear in dashboard
  ├─ Counters start updating
  └─ ✅ SYSTEM READY TO USE

Time: 30+ seconds
  ├─ More network traffic captured
  ├─ If attacks happen, alerts appear
  └─ Everything working normally
```

---

## Next Steps After Setup

### 1. **Monitor the Dashboard**
- Keep dashboard open in background
- Watch for attack alerts
- Check attack statistics

### 2. **Test with Simulator** (Optional)
- Open new terminal
- Run `python attack_simulator.py`
- Watch dashboard light up with alerts

### 3. **Read Documentation**
- Open `COMPLETE_GUIDE.md`
- Learn how the system works
- Understand attack detection logic

### 4. **Customize** (Advanced)
- View alerts.log for historical data
- Adjust thresholds if needed
- Integrate with your firewall

---

## System Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| **OS** | Windows 7+, Mac OS 10.12+, Linux | Windows 10+, Mac OS 11+, Ubuntu 18.04+ |
| **Python** | 3.8 | 3.9 - 3.11 |
| **RAM** | 2 GB | 4+ GB |
| **Disk** | 500 MB | 1 GB |
| **Network** | Any | Gigabit recommended |
| **CPU** | Dual-core | Quad-core |

---

## Stopping the System

### Stop Individual Terminals
In each terminal, press:
```
Ctrl + C
```

### Deactivate Virtual Environment
```powershell
deactivate
```

---

## Troubleshooting Checklist

- [ ] Python 3.8+ installed
- [ ] Virtual environment activated (see `(.venv)` in terminal)
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Project folder extracted properly
- [ ] Model file exists (`model/ids_pipeline.pkl`)
- [ ] No port conflicts on 8000
- [ ] Browser can access `http://localhost:8000/dashboard.html`
- [ ] Pipeline terminal showing packet capture
- [ ] API server terminal showing "Uvicorn running"

---

## Getting Help

If something doesn't work:

1. **Check error message** in terminal
2. **Search in COMPLETE_GUIDE.md** for that error
3. **Try restarting** the system
4. **Check internet connection** (some dependencies may download)
5. **Verify all files** are in the folder
6. **Try manual setup** instead of automated (run pipeline.py and api.server in separate terminals)

---

## Summary: Quick Reference

```
FRESH SYSTEM SETUP:
┌─────────────────────────────────────────────────┐
│ 1. Download/copy project folder                │
│ 2. Open folder in terminal                     │
│ 3. python -m venv .venv                        │
│ 4. .\.venv\Scripts\Activate.ps1 (Windows)      │
│ 5. pip install -r requirements.txt             │
│ 6. python run_ids_frontend.py                  │
│ 7. Dashboard opens automatically ✅            │
└─────────────────────────────────────────────────┘

TIME: ~5-10 minutes total
```

---

## Questions?

Refer to:
- **COMPLETE_GUIDE.md** - Full technical documentation
- **README.md** - Project overview
- **This file** - Setup instructions
- **Pipeline console** - Real-time status messages

**Good luck! 🚀**
