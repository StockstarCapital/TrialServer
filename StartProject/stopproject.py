#!/usr/bin/env python3
"""
StockStar Capital - Stop Project Script

This script stops the Django development server gracefully.

Usage:
    python stopproject.py
    or
    ./stopproject.py (if executable)
"""

import os
import sys
import signal
import subprocess
from pathlib import Path
import time

# ANSI color codes for pretty output
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    END = '\033[0m'
    BOLD = '\033[1m'

def print_header(text):
    """Print a formatted header"""
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'='*70}{Colors.END}")
    print(f"{Colors.HEADER}{Colors.BOLD}{text.center(70)}{Colors.END}")
    print(f"{Colors.HEADER}{Colors.BOLD}{'='*70}{Colors.END}\n")

def print_info(text):
    """Print info message"""
    print(f"{Colors.CYAN}ℹ️  {text}{Colors.END}")

def print_success(text):
    """Print success message"""
    print(f"{Colors.GREEN}✅ {text}{Colors.END}")

def print_error(text):
    """Print error message"""
    print(f"{Colors.RED}❌ {text}{Colors.END}")

def print_warning(text):
    """Print warning message"""
    print(f"{Colors.YELLOW}⚠️  {text}{Colors.END}")

def check_backend_directory():
    """Check if we're in the Backend directory"""
    current_dir = Path.cwd()
    
    # Check if manage.py exists in current directory
    if (current_dir / 'manage.py').exists():
        return current_dir
    
    # Check if we're in StartProject folder
    if current_dir.name == 'StartProject':
        backend_dir = current_dir.parent
        if (backend_dir / 'manage.py').exists():
            os.chdir(backend_dir)
            return backend_dir
    
    print_error("Could not find Backend directory with manage.py")
    print_info("Please run this script from the Backend directory or StartProject folder")
    sys.exit(1)

def find_django_processes():
    """Find all running Django processes"""
    try:
        # Find processes running Django
        result = subprocess.run(
            ['ps', 'aux'],
            capture_output=True,
            text=True,
            check=True
        )
        
        django_processes = []
        for line in result.stdout.split('\n'):
            if 'manage.py runserver' in line and 'grep' not in line:
                parts = line.split()
                if len(parts) > 1:
                    try:
                        pid = int(parts[1])
                        django_processes.append(pid)
                    except (ValueError, IndexError):
                        continue
        
        return django_processes
    except Exception as e:
        print_warning(f"Could not search for processes: {e}")
        return []

def stop_process(pid):
    """Stop a process gracefully"""
    try:
        # First try SIGTERM (graceful shutdown)
        os.kill(pid, signal.SIGTERM)
        print_info(f"Sent SIGTERM to process {pid}")
        
        # Wait up to 5 seconds for process to stop
        for i in range(5):
            try:
                os.kill(pid, 0)  # Check if process still exists
                time.sleep(1)
            except OSError:
                # Process has stopped
                return True
        
        # If still running, try SIGKILL
        print_warning(f"Process {pid} didn't stop gracefully, forcing...")
        os.kill(pid, signal.SIGKILL)
        time.sleep(1)
        return True
        
    except ProcessLookupError:
        # Process already stopped
        return True
    except PermissionError:
        print_error(f"No permission to stop process {pid}")
        return False
    except Exception as e:
        print_error(f"Error stopping process {pid}: {e}")
        return False

def stop_from_pid_file():
    """Stop server using PID file"""
    pid_file = Path('server.pid')
    
    if not pid_file.exists():
        return False
    
    try:
        pid = int(pid_file.read_text().strip())
        print_info(f"Found PID file with process {pid}")
        
        if stop_process(pid):
            print_success(f"Stopped process {pid}")
            pid_file.unlink()
            return True
        else:
            print_error(f"Failed to stop process {pid}")
            return False
            
    except ValueError:
        print_error("Invalid PID file")
        pid_file.unlink()
        return False
    except Exception as e:
        print_error(f"Error reading PID file: {e}")
        return False

def stop_all_django_processes():
    """Find and stop all Django processes"""
    processes = find_django_processes()
    
    if not processes:
        return False
    
    print_info(f"Found {len(processes)} Django process(es): {processes}")
    
    stopped = 0
    for pid in processes:
        if stop_process(pid):
            print_success(f"Stopped process {pid}")
            stopped += 1
    
    return stopped > 0

def main():
    """Main function"""
    print_header("StockStar Capital - Stop Server")
    
    # Step 1: Check directory
    print_info("Step 1: Checking directory...")
    backend_dir = check_backend_directory()
    print_success(f"Backend directory: {backend_dir}")
    
    # Step 2: Try to stop using PID file
    print_info("\nStep 2: Looking for server.pid file...")
    stopped_from_pid = stop_from_pid_file()
    
    if stopped_from_pid:
        print_success("Server stopped successfully using PID file")
        return
    
    # Step 3: Search for running Django processes
    print_info("\nStep 3: Searching for running Django processes...")
    stopped_from_search = stop_all_django_processes()
    
    if stopped_from_search:
        print_success("Server stopped successfully")
        return
    
    # No processes found
    print_warning("\nNo running Django server found")
    print_info("The server may already be stopped")

if __name__ == '__main__':
    try:
        main()
        print()
    except KeyboardInterrupt:
        print()
        print_info("Stop cancelled by user")
        sys.exit(0)
    except Exception as e:
        print_error(f"Unexpected error: {e}")
        sys.exit(1)
