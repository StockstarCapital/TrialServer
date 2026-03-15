#!/usr/bin/env python3
"""
StockStar Capital - Start Project Script

This script automatically starts the Django development server with all necessary configurations.

Usage:
    python startproject.py
    or
    ./startproject.py (if executable)
"""

import os
import sys
import subprocess
import signal
from pathlib import Path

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

def check_doppler():
    """Check if Doppler CLI is installed and configured"""
    try:
        result = subprocess.run(['doppler', '--version'], 
                              capture_output=True, 
                              text=True, 
                              check=True)
        print_success(f"Doppler CLI found: {result.stdout.strip()}")
        return True
    except FileNotFoundError:
        print_error("Doppler CLI not found")
        print_info("Install it with: curl -Ls https://cli.doppler.com/install.sh | sh")
        return False
    except subprocess.CalledProcessError:
        print_error("Doppler CLI error")
        return False

def check_doppler_setup():
    """Check if Doppler is configured for this project"""
    try:
        subprocess.run(['doppler', 'secrets', '--no-check-version'], 
                      capture_output=True, 
                      check=True)
        print_success("Doppler is configured for this project")
        return True
    except subprocess.CalledProcessError:
        print_error("Doppler is not configured for this project")
        print_info("Run: doppler setup")
        return False

def check_database_connection():
    """Check if database is accessible"""
    try:
        result = subprocess.run(
            ['doppler', 'run', '--', 'python', 'manage.py', 'check', '--database=default'],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.returncode == 0:
            print_success("Database connection verified")
            return True
        else:
            print_warning("Database check returned warnings (this may be okay)")
            return True
    except subprocess.TimeoutExpired:
        print_warning("Database check timed out (continuing anyway)")
        return True
    except Exception as e:
        print_warning(f"Could not verify database: {e}")
        return True

def create_pid_file():
    """Create PID file to track running server"""
    pid_file = Path('server.pid')
    pid_file.write_text(str(os.getpid()))
    print_info(f"PID file created: {pid_file.absolute()}")

def start_server():
    """Start the Django development server"""
    print_header("Starting Django Development Server")
    
    print_info("Starting server on 0.0.0.0:8000...")
    print_info("Press CTRL+C to stop the server")
    print_info("Or run: python stopproject.py")
    print()
    
    try:
        # Start the server
        subprocess.run(
            ['doppler', 'run', '--', 'python', 'manage.py', 'runserver', '0.0.0.0:8000'],
            check=True
        )
    except KeyboardInterrupt:
        print()
        print_info("Server stopped by user (CTRL+C)")
    except subprocess.CalledProcessError as e:
        print_error(f"Server failed to start: {e}")
        sys.exit(1)
    finally:
        # Clean up PID file
        pid_file = Path('server.pid')
        if pid_file.exists():
            pid_file.unlink()

def main():
    """Main function"""
    print_header("StockStar Capital - Project Startup")
    
    # Step 1: Check we're in the right directory
    print_info("Step 1: Checking directory...")
    backend_dir = check_backend_directory()
    print_success(f"Backend directory: {backend_dir}")
    
    # Step 2: Check Doppler
    print_info("\nStep 2: Checking Doppler CLI...")
    if not check_doppler():
        sys.exit(1)
    
    # Step 3: Check Doppler setup
    print_info("\nStep 3: Checking Doppler configuration...")
    if not check_doppler_setup():
        sys.exit(1)
    
    # Step 4: Check database
    print_info("\nStep 4: Checking database connection...")
    check_database_connection()
    
    # Step 5: Create PID file
    print_info("\nStep 5: Creating process tracker...")
    create_pid_file()
    
    # Step 6: Start server
    print()
    start_server()

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print()
        print_info("Startup cancelled by user")
        sys.exit(0)
    except Exception as e:
        print_error(f"Unexpected error: {e}")
        sys.exit(1)
