#!/usr/bin/env python3
"""
BongoSruti Development Script
Runs both backend (FastAPI) and frontend (React) in development mode
"""

import os
import sys
import time
import subprocess
import webbrowser
from pathlib import Path
from datetime import datetime

# Colors for terminal output
BLUE = '\033[94m'
GREEN = '\033[92m'
YELLOW = '\033[93m'
RED = '\033[91m'
NC = '\033[0m'

def print_colored(message, color):
    """Print colored message"""
    print(f"{color}{message}{NC}")

def main():
    # Header
    print_colored("=" * 50, BLUE)
    print_colored("     BongoSruti Development Server", BLUE)
    print_colored("=" * 50, BLUE)
    
    # Get script directory
    script_dir = Path(__file__).parent.absolute()
    os.chdir(script_dir)
    
    # Create logs directory
    logs_dir = script_dir / "logs"
    logs_dir.mkdir(exist_ok=True)
    
    # Log file with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = logs_dir / f"dev_{timestamp}.log"
    print_colored(f"Logs will be saved to: {log_file}", YELLOW)
    
    # Check for Python virtual environment
    venv_path = script_dir / "env"
    if not venv_path.exists():
        print_colored("Creating virtual environment...", YELLOW)
        subprocess.run([sys.executable, "-m", "venv", "env"], check=True)
        print_colored("Virtual environment created", GREEN)
    
    # Get pip/python paths
    if os.name == 'nt':
        pip_path = venv_path / "Scripts" / "pip.exe"
        python_path = venv_path / "Scripts" / "python.exe"
        activate_cmd = str(venv_path / "Scripts" / "activate.bat")
    else:
        pip_path = venv_path / "bin" / "pip"
        python_path = venv_path / "bin" / "python"
        activate_cmd = f"source {venv_path / 'bin' / 'activate'}"
    
    # Check/install backend dependencies
    print_colored("Checking Backend dependencies...", BLUE)
    result = subprocess.run(
        [str(pip_path), "show", "fastapi"],
        capture_output=True
    )
    
    if result.returncode != 0:
        print_colored("Installing backend dependencies...", YELLOW)
        subprocess.run(
            [str(pip_path), "install", "-r", "backend/requirements.txt"],
            check=True
        )
    
    # Check/install frontend dependencies
    node_modules = script_dir / "frontend" / "node_modules"
    if not node_modules.exists():
        print_colored("Installing frontend dependencies...", YELLOW)
        # Try yarn first, fall back to npm
        try:
            subprocess.run(
                ["yarn", "install"],
                cwd=script_dir / "frontend",
                check=True
            )
        except (subprocess.CalledProcessError, FileNotFoundError):
            subprocess.run(
                ["npm", "install"],
                cwd=script_dir / "frontend",
                check=True
            )
    
    print()
    print_colored("Starting servers...", GREEN)
    print()
    
    # Start Backend in a new window
    print_colored("[Backend] Starting FastAPI on http://localhost:8000", BLUE)
    
    if os.name == 'nt':
        # Windows - start in new cmd window
        backend_cmd = f'start "BongoSruti Backend" cmd /k "call {activate_cmd} && cd backend && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"'
        subprocess.Popen(backend_cmd, shell=True)
    else:
        # Linux/Mac - start in new terminal
        backend_script = f"""
cd {script_dir / 'backend'}
{activate_cmd}
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
"""
        subprocess.Popen(
            ['gnome-terminal', '--', 'bash', '-c', backend_script],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
    
    # Small delay for backend
    time.sleep(2)
    
    # Start Frontend in a new window
    print_colored("[Frontend] Starting React on http://localhost:3000", BLUE)
    
    if os.name == 'nt':
        # Windows - start in new cmd window
        frontend_cmd = f'start "BongoSruti Frontend" cmd /k "cd {script_dir / "frontend"} && set BROWSER=none && npm start"'
        subprocess.Popen(frontend_cmd, shell=True)
    else:
        # Linux/Mac - start in new terminal
        frontend_script = f"""
cd {script_dir / 'frontend'}
export BROWSER=none
npm start
"""
        subprocess.Popen(
            ['gnome-terminal', '--', 'bash', '-c', frontend_script],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
    
    # Wait for servers to start
    time.sleep(5)
    
    # Open browser
    webbrowser.open("http://localhost:3000")
    
    print()
    print_colored("=" * 50, GREEN)
    print_colored("     Servers are running!", GREEN)
    print_colored("=" * 50, GREEN)
    print()
    print("    Frontend:    http://localhost:3000")
    print("    Backend API: http://localhost:8000")
    print("    API Docs:    http://localhost:8000/docs")
    print()
    print_colored("Close the individual server windows to stop them.", YELLOW)
    print()
    
    input("Press Enter to exit this window...")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nExiting...")
    except Exception as e:
        print_colored(f"\nError: {e}", RED)
        input("Press Enter to exit...")
        sys.exit(1)