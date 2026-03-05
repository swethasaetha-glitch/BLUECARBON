#!/usr/bin/env python3
"""
Carbon Credit Platform Startup Script
=====================================

This script automates the setup of virtual environment, upgrades pip,
installs dependencies, and runs the Carbon Credit Platform server.
"""

import os
import sys
import subprocess

def check_python_version():
    """Check Python version."""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required.")
        return False
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
    return True

def create_virtualenv(venv_path='venv'):
    """Create Python virtual environment if not present."""
    if os.path.exists(venv_path):
        print(f"ℹ️ Virtual environment found at '{venv_path}'.")
        return True
    print(f"🚧 Creating virtual environment at '{venv_path}'...")
    try:
        subprocess.check_call([sys.executable, '-m', 'venv', venv_path])
        print(f"✅ Virtual environment created at '{venv_path}'.")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to create virtual environment: {e}")
        return False

def upgrade_pip(venv_path='venv'):
    """Upgrade pip inside the virtual environment, fallback to ensurepip if needed."""
    print("🚀 Upgrading pip to latest version...")
    pip_exe = os.path.join(venv_path, 'Scripts' if os.name == 'nt' else 'bin', 'pip')
    python_exe = os.path.join(venv_path, 'Scripts' if os.name == 'nt' else 'bin', 'python')
    try:
        subprocess.check_call([pip_exe, 'install', '--upgrade', 'pip'])
        print("✅ Pip upgraded successfully.")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        print(f"⚠️ Pip upgrade/install failed: {e}")
        print("⚙️ Attempting to bootstrap pip with ensurepip...")
        try:
            subprocess.check_call([python_exe, '-m', 'ensurepip', '--upgrade'])
            print("✅ Pip bootstrapped successfully with ensurepip.")
            return True
        except subprocess.CalledProcessError as e2:
            print(f"❌ Failed to bootstrap pip: {e2}")
            return False


def install_requirements(venv_path='venv'):
    """Install required packages."""
    pip_exe = os.path.join(venv_path, 'Scripts' if os.name == 'nt' else 'bin', 'pip')
    requirements_file = 'requirements.txt'
    if not os.path.exists(requirements_file):
        print(f"❌ Requirements file '{requirements_file}' not found.")
        return False
    print("📦 Installing dependencies...")
    try:
        subprocess.check_call([pip_exe, 'install', '-r', requirements_file])
        print("✅ Dependencies installed successfully.")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Dependency installation failed: {e}")
        return False

def run_app(venv_path='venv'):
    """Run the Flask application with the virtual environment's Python."""
    python_exe = os.path.join(venv_path, 'Scripts' if os.name == 'nt' else 'bin', 'python')
    print("🚀 Starting the Carbon Credit Platform server...")
    try:
        subprocess.check_call([python_exe, 'app.py'])
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to start server: {e}")

def main():
    print("="*60)
    print("🌳 Carbon Credit Platform Startup")
    print("="*60)

    if not check_python_version():
        sys.exit(1)
    if not create_virtualenv():
        sys.exit(1)
    upgrade_pip()
    if not install_requirements():
        sys.exit(1)
    run_app()

if __name__ == '__main__':
    main()
