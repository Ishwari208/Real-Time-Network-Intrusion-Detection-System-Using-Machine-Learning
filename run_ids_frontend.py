#!/usr/bin/env python3
"""
IDS FRONTEND - Cross-Platform Quick Start
============================================================================
This script automatically opens all needed components for the complete IDS
system with frontend dashboard.

Works on:
  • Windows
  • Linux
  • macOS

Usage:
  python run_ids_frontend.py
"""

import subprocess
import time
import webbrowser
import platform
import sys
import os

def print_header():
    print("\n" + "=" * 80)
    print(" NETWORK INTRUSION DETECTION SYSTEM - FRONTEND QUICK START")
    print("=" * 80 + "\n")

def print_step(step, title):
    print(f"\n[Step {step}/3] {title}")
    print("-" * 80)

def start_pipeline():
    """Start the IDS pipeline in a new terminal"""
    print_step(1, "Starting IDS Pipeline (Packet Capture + Detection)")
    print("Note: This requires admin/sudo privileges for packet capture")
    print("The pipeline window will open in a new terminal...")
    
    system = platform.system()
    
    if system == "Windows":
        # Windows: Open as Admin
        cmd = [
            "powershell",
            "-Command",
            "Start-Process powershell -Verb RunAs -ArgumentList 'cd " + os.getcwd() + "; python pipeline.py; pause'"
        ]
        try:
            subprocess.Popen(cmd)
            print("✓ Pipeline terminal opened (Administrator)")
        except Exception as e:
            print(f"✗ Error: {e}")
            return False
    
    elif system in ["Linux", "Darwin"]:  # Darwin = macOS
        # Linux/Mac: Ask for sudo
        cmd = ["python", "pipeline.py"]
        
        # Try to detect terminal emulator
        terminal_emulator = None
        for term in ["gnome-terminal", "xterm", "konsole", "Terminal"]:
            if subprocess.run(["which", term], capture_output=True).returncode == 0:
                terminal_emulator = term
                break
        
        if terminal_emulator:
            try:
                if terminal_emulator == "Terminal":  # macOS
                    subprocess.Popen(["open", "-a", "Terminal", os.path.abspath(__file__)])
                else:
                    subprocess.Popen([terminal_emulator, "--", "sudo"] + cmd)
                print(f"✓ Pipeline terminal opened (using {terminal_emulator})")
            except Exception as e:
                print(f"✗ Error: {e}")
                return False
        else:
            print("⚠ Could not find terminal emulator")
            print("  Please run this manually: sudo python pipeline.py")
            return False
    
    time.sleep(3)
    return True

def start_api_server():
    """Start the API server in a new terminal"""
    print_step(2, "Starting API Server (Uvicorn on port 8000)")
    print("The API server will serve alerts for the dashboard...")
    
    system = platform.system()
    
    cmd = [
        sys.executable, "-m", "uvicorn",
        "api.server:app",
        "--host", "0.0.0.0",
        "--port", "8000"
    ]
    
    if system == "Windows":
        # Windows: Open new cmd window
        try:
            subprocess.Popen(["cmd", "/k"] + cmd)
            print("✓ API Server terminal opened")
        except Exception as e:
            print(f"✗ Error: {e}")
            return False
    
    elif system in ["Linux", "Darwin"]:
        # Linux/Mac: Try to open in terminal
        terminal_emulator = None
        for term in ["gnome-terminal", "xterm", "konsole"]:
            if subprocess.run(["which", term], capture_output=True).returncode == 0:
                terminal_emulator = term
                break
        
        if terminal_emulator:
            try:
                subprocess.Popen([terminal_emulator, "--", "bash", "-c", " ".join(cmd)])
                print(f"✓ API Server terminal opened (using {terminal_emulator})")
            except Exception as e:
                print(f"✗ Error: {e}")
                return False
        else:
            print("⚠ Could not find terminal emulator")
            print("  Please run this manually: python -m uvicorn api.server:app --host 0.0.0.0 --port 8000")
            return False
    
    time.sleep(2)
    return True

def open_dashboard():
    """Open the dashboard in default browser"""
    print_step(3, "Opening Dashboard in Browser")
    
    url = "http://localhost:8000/dashboard.html"
    print(f"Opening: {url}")
    
    try:
        webbrowser.open(url)
        print(f"✓ Browser opened with dashboard")
        return True
    except Exception as e:
        print(f"✗ Error opening browser: {e}")
        print(f"  Please manually visit: {url}")
        return False

def print_success_message():
    """Print success message and next steps"""
    print("\n" + "=" * 80)
    print(" SETUP COMPLETE!")
    print("=" * 80 + "\n")
    
    print("You should now have 3 components running:")
    print("  ✓ Terminal 1: IDS Pipeline (capturing packets)")
    print("  ✓ Terminal 2: API Server (on port 8000)")
    print("  ✓ Terminal 3: Dashboard (in browser)")
    
    print("\nDASHBOARD ENDPOINTS:")
    print("  Main Dashboard: http://localhost:8000/dashboard.html")
    print("  Alerts API:     http://localhost:8000/alerts")
    print("  API Docs:       http://localhost:8000/docs")
    
    print("\nNEXT STEPS:")
    print("  1. Wait 10 seconds for components to fully initialize")
    print("  2. Check that all terminals show no errors")
    print("  3. Dashboard should load with 0 metrics initially")
    print("  4. (OPTIONAL) Run in another terminal: python attack_simulator.py")
    print("  5. Watch the dashboard for real-time alerts!")
    
    print("\nDASHBOARD FEATURES:")
    print("  • Real-time attack detection visualization")
    print("  • Live statistics (normal/attack/total packets)")
    print("  • Top attacking IPs list")
    print("  • Recent alerts feed")
    print("  • Auto-refresh every 2 seconds")
    
    print("\nSTOPPING COMPONENTS:")
    print("  • Press Ctrl+C in any terminal to stop that component")
    print("  • Stop pipeline/API/simulator independently")
    print("  • Dashboard will show last cached data")
    
    print("\nTROUBLESHOOTING:")
    print("  • Pipeline won't start? → Need admin/sudo privileges")
    print("  • Port 8000 already in use? → Use different port: --port 8001")
    print("  • Dashboard shows 0? → Wait for initial packets, or run attack_simulator.py")
    print("  • No attacks detected? → Check pipeline is running: http://localhost:8000")
    
    print("\n" + "=" * 80 + "\n")

def main():
    print_header()
    
    print("This will automatically set up the complete IDS system with web dashboard.")
    print("\nRequirements:")
    print("  ✓ Python 3.8+")
    print("  ✓ Admin/sudo access (for packet capture)")
    print("  ✓ FastAPI & Uvicorn (pip install fastapi uvicorn)")
    print("  ✓ Scapy (pip install scapy)")
    
    input("\nPress Enter to continue...")
    
    # Step 1: Start Pipeline
    if not start_pipeline():
        print("\n✗ Failed to start pipeline")
        return False
    
    # Step 2: Start API Server
    if not start_api_server():
        print("\n✗ Failed to start API server")
        return False
    
    # Step 3: Open Dashboard
    if not open_dashboard():
        print("\n⚠ Could not auto-open dashboard")
    
    print_success_message()
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nSetup cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")
        sys.exit(1)
