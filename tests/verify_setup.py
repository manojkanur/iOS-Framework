#!/usr/bin/env python3
"""
iOS Automation Framework - Setup Verification

This script verifies what's working and what needs to be installed.
"""

import sys
import subprocess
import importlib.util
from pathlib import Path

# Colors
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'

def check_mark(status):
    return f"{GREEN}✅{RESET}" if status else f"{RED}❌{RESET}"

def print_header(text):
    print(f"\n{BLUE}{'='*60}{RESET}")
    print(f"{BLUE}{text}{RESET}")
    print(f"{BLUE}{'='*60}{RESET}\n")

def check_command(command):
    """Check if a command exists"""
    try:
        subprocess.run(
            ['which', command],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        return True
    except subprocess.CalledProcessError:
        return False

def check_python_package(package_name):
    """Check if a Python package is installed"""
    return importlib.util.find_spec(package_name) is not None

def main():
    print(f"\n{BLUE}╔══════════════════════════════════════════════════════════╗{RESET}")
    print(f"{BLUE}║     iOS Automation Framework - Setup Verification       ║{RESET}")
    print(f"{BLUE}╚══════════════════════════════════════════════════════════╝{RESET}")

    # Check Python
    print_header("Python Environment")
    python_version = sys.version.split()[0]
    python_ok = sys.version_info >= (3, 8)
    print(f"{check_mark(python_ok)} Python Version: {python_version}")
    print(f"   Path: {sys.executable}")

    # Check Python Packages
    print_header("Python Packages")
    packages = [
        ('click', 'CLI framework'),
        ('requests', 'HTTP client'),
        ('yaml', 'YAML parsing (PyYAML)'),
        ('PIL', 'Image processing (Pillow)'),
        ('colorama', 'Colored output'),
    ]

    all_packages_ok = True
    for package, description in packages:
        installed = check_python_package(package)
        all_packages_ok &= installed
        print(f"{check_mark(installed)} {package:15s} - {description}")

    # Check Framework Files
    print_header("Framework Files")
    framework_files = [
        ('core/device_manager.py', 'Device management'),
        ('core/ui_automator.py', 'UI automation'),
        ('core/keyboard.py', 'Keyboard operations'),
        ('core/touch.py', 'Touch gestures'),
        ('core/wda_client.py', 'WebDriverAgent client'),
        ('cli/ios_cli.py', 'CLI interface'),
    ]

    all_files_ok = True
    for file_path, description in framework_files:
        exists = Path(file_path).exists()
        all_files_ok &= exists
        print(f"{check_mark(exists)} {file_path:30s} - {description}")

    # Check System Dependencies
    print_header("System Dependencies (Required for iOS Communication)")
    system_deps = [
        ('brew', 'Homebrew package manager', False),
        ('idevice_id', 'libimobiledevice - device discovery', True),
        ('ideviceinfo', 'libimobiledevice - device info', True),
        ('ideviceinstaller', 'libimobiledevice - app install', True),
        ('idevicescreenshot', 'libimobiledevice - screenshots', True),
        ('node', 'Node.js (for Appium)', False),
        ('npm', 'NPM package manager', False),
        ('xcodebuild', 'Xcode build tools', True),
    ]

    missing_critical = []
    missing_optional = []

    for cmd, description, critical in system_deps:
        installed = check_command(cmd)
        status_mark = check_mark(installed)
        criticality = "REQUIRED" if critical else "optional"

        if not installed:
            if critical:
                missing_critical.append(cmd)
            else:
                missing_optional.append(cmd)

        print(f"{status_mark} {cmd:20s} - {description} ({criticality})")

    # Check Framework Structure
    print_header("Framework Modules")
    try:
        sys.path.insert(0, str(Path.cwd()))
        from core import DeviceManager, UIAutomator, Keyboard, Touch
        print(f"{check_mark(True)} Core modules can be imported")

        # Test CLI
        result = subprocess.run(
            [sys.executable, '-m', 'cli.ios_cli', '--help'],
            capture_output=True,
            text=True
        )
        cli_ok = result.returncode == 0
        print(f"{check_mark(cli_ok)} CLI interface works")

    except Exception as e:
        print(f"{check_mark(False)} Error importing modules: {e}")

    # Summary
    print_header("Setup Status Summary")

    if all_packages_ok and all_files_ok:
        print(f"{GREEN}✅ Framework code is complete and ready!{RESET}")
    else:
        print(f"{RED}❌ Some framework files are missing{RESET}")

    if missing_critical:
        print(f"\n{YELLOW}⚠️  System Dependencies Required:{RESET}")
        print(f"\nTo install missing critical dependencies, run:\n")
        print(f"{BLUE}cd installer && ./install.sh{RESET}\n")
        print(f"Missing critical tools: {', '.join(missing_critical)}")
    else:
        print(f"\n{GREEN}✅ All critical system dependencies installed!{RESET}")

    if missing_optional:
        print(f"\n{YELLOW}Optional dependencies not installed: {', '.join(missing_optional)}{RESET}")

    # Next Steps
    print_header("Next Steps")

    if not missing_critical:
        print(f"{GREEN}🎉 Setup is complete! You can now:{RESET}\n")
        print(f"  1. Connect your iOS device via USB")
        print(f"  2. Run: {BLUE}python3 -m cli.ios_cli devices{RESET}")
        print(f"  3. Run: {BLUE}python3 -m cli.ios_cli start-wda --udid <your-udid>{RESET}")
        print(f"  4. Start automating!")
    else:
        print(f"{YELLOW}To complete setup:{RESET}\n")
        print(f"  1. Install Homebrew:")
        print(f"     {BLUE}/bin/bash -c \"$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\"{RESET}\n")
        print(f"  2. Run the framework installer:")
        print(f"     {BLUE}cd installer && ./install.sh{RESET}\n")
        print(f"  3. Setup code signing:")
        print(f"     {BLUE}./installer/setup_signing.sh{RESET}\n")
        print(f"  4. Connect device and start automating!")

    # Test Framework Code
    print_header("Framework Code Test")
    print(f"Testing if framework code executes without errors...\n")

    try:
        # Test device manager structure
        from core.device_manager import Device
        test_device = Device(udid="test-udid-123", name="Test iPhone")
        print(f"{check_mark(True)} Device class instantiation works")
        print(f"   Created: {test_device}")

        # Test that methods are defined
        from core.ui_automator import UIElement
        test_element = UIElement({
            'type': 'Button',
            'name': 'Login',
            'x': 100,
            'y': 200,
            'width': 80,
            'height': 40
        })
        print(f"{check_mark(True)} UIElement class works")
        print(f"   Element: {test_element}")
        print(f"   Center: ({test_element.center_x}, {test_element.center_y})")

    except Exception as e:
        print(f"{check_mark(False)} Error testing framework: {e}")

    print(f"\n{BLUE}{'='*60}{RESET}\n")
    print(f"{GREEN}Framework verification complete!{RESET}\n")

if __name__ == '__main__':
    main()
