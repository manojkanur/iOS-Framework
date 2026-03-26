#!/usr/bin/env python3
"""
iOS Automation Framework - Command Line Interface

Main CLI entry point for iOS device automation.
Provides commands similar to ADB for iOS devices.
"""

import click
import logging
import sys
import json
import subprocess
import time
from pathlib import Path
from typing import Optional

# Setup path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.device_manager import DeviceManager, get_device_manager
from core.ui_automator import UIAutomator
from core.keyboard import Keyboard
from core.touch import Touch
from core.wda_client import WDAClient


# Configure logging
def setup_logging(verbose: bool = False):
    """Setup logging configuration"""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )


@click.group()
@click.option('--verbose', '-v', is_flag=True, help='Enable verbose logging')
@click.pass_context
def cli(ctx, verbose):
    """
    iOS Automation Framework CLI

    A comprehensive tool for iOS device automation, providing functionality
    similar to ADB for Android devices.
    """
    ctx.ensure_object(dict)
    ctx.obj['verbose'] = verbose
    setup_logging(verbose)


# ============================================================================
# DEVICE MANAGEMENT COMMANDS
# ============================================================================

@cli.command()
def devices():
    """
    List all connected iOS devices

    Similar to: adb devices
    """
    try:
        dm = get_device_manager()
        device_list = dm.list_devices()

        if not device_list:
            click.echo("No iOS devices connected")
            click.echo("\nTroubleshooting:")
            click.echo("  1. Connect device via USB")
            click.echo("  2. Trust this computer on device")
            click.echo("  3. Run: idevice_id -l")
            return

        click.echo(f"Found {len(device_list)} device(s):\n")

        for udid in device_list:
            info = dm.get_device_info(udid)
            click.echo(f"UDID: {udid}")
            click.echo(f"  Name: {info.get('name', 'Unknown')}")
            click.echo(f"  Model: {info.get('model', 'Unknown')}")
            click.echo(f"  Version: {info.get('version', 'Unknown')}")
            click.echo(f"  Battery: {info.get('battery_level', 'Unknown')}%")
            click.echo()

    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command('device-info')
@click.option('--udid', required=True, help='Device UDID')
def device_info(udid):
    """
    Get detailed device information

    Similar to: adb shell getprop
    """
    try:
        dm = get_device_manager()
        info = dm.get_device_info(udid)

        if not info:
            click.echo(f"Device not found: {udid}", err=True)
            sys.exit(1)

        click.echo("Device Information:")
        click.echo("=" * 50)
        for key, value in info.items():
            click.echo(f"{key:20s}: {value}")

    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


# ============================================================================
# WEBDRIVERAGENT COMMANDS
# ============================================================================

@cli.command('start-wda')
@click.option('--udid', required=True, help='Device UDID')
@click.option('--port', default=8100, help='Local port for WDA')
def start_wda(udid, port):
    """
    Start WebDriverAgent on device

    This launches the WebDriverAgent app on the device and sets up
    port forwarding for automation.
    """
    try:
        click.echo(f"Starting WebDriverAgent on device {udid[:8]}...")

        # Path to WebDriverAgent
        wda_path = Path.home() / '.ios_automation' / 'WebDriverAgent'

        if not wda_path.exists():
            click.echo("Error: WebDriverAgent not found", err=True)
            click.echo("Run: ./installer/install.sh", err=True)
            sys.exit(1)

        # Build and launch WDA
        build_cmd = [
            'xcodebuild',
            '-project', str(wda_path / 'WebDriverAgent.xcodeproj'),
            '-scheme', 'WebDriverAgentRunner',
            '-destination', f'id={udid}',
            'test-without-building'
        ]

        click.echo("Building and deploying WebDriverAgent...")
        click.echo("(This may take a minute on first run)")

        process = subprocess.Popen(
            build_cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=str(wda_path)
        )

        # Wait for WDA to start
        click.echo("Waiting for WebDriverAgent to start...")
        time.sleep(5)

        # Setup port forwarding
        click.echo(f"Setting up port forwarding: {port} -> 8100")
        forward_cmd = [
            'iproxy',
            str(port),
            '8100',
            udid
        ]

        # Start iproxy in background
        subprocess.Popen(
            forward_cmd,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )

        time.sleep(2)

        # Test connection
        try:
            wda = WDAClient(port=port)
            if wda.health_check():
                click.echo("\n✅ WebDriverAgent started successfully!")
                click.echo(f"\nWebDriverAgent URL: http://localhost:{port}")
                click.echo(f"\nYou can now run automation commands.")
            else:
                click.echo("\n⚠️  WebDriverAgent may not be ready yet", err=True)

        except Exception:
            click.echo("\n⚠️  Could not verify WebDriverAgent status", err=True)

    except Exception as e:
        click.echo(f"\nError: {e}", err=True)
        sys.exit(1)


@cli.command('setup-device')
@click.option('--udid', required=True, help='Device UDID')
def setup_device(udid):
    """
    Setup code signing for device

    Runs the code signing setup wizard for the specified device.
    """
    try:
        click.echo(f"Setting up device: {udid[:8]}...")

        # Run signing setup script
        script_path = Path(__file__).parent.parent / 'installer' / 'setup_signing.sh'

        if not script_path.exists():
            click.echo("Error: Setup script not found", err=True)
            sys.exit(1)

        subprocess.run([str(script_path)], check=True)

    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


# ============================================================================
# UI AUTOMATION COMMANDS
# ============================================================================

@cli.command('dump-ui')
@click.option('--udid', required=True, help='Device UDID')
@click.option('--output', '-o', help='Output JSON file')
@click.option('--print', 'print_hierarchy', is_flag=True, help='Print hierarchy to console')
def dump_ui(udid, output, print_hierarchy):
    """
    Dump UI hierarchy with coordinates

    Similar to: adb shell uiautomator dump
    """
    try:
        dm = get_device_manager()
        device = dm.get_device(udid)

        ui = UIAutomator(device)

        click.echo("Dumping UI hierarchy...")
        hierarchy = ui.dump_hierarchy()

        if output:
            ui.save_hierarchy_to_file(output)
            click.echo(f"UI hierarchy saved to: {output}")

        if print_hierarchy:
            click.echo("\nUI Hierarchy:")
            click.echo("=" * 80)
            ui.print_hierarchy()

        if not output and not print_hierarchy:
            # Print as JSON to stdout
            click.echo(json.dumps(hierarchy, indent=2))

    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command('find-element')
@click.option('--udid', required=True, help='Device UDID')
@click.option('--text', help='Element text')
@click.option('--name', help='Element name')
@click.option('--type', help='Element type')
@click.option('--label', help='Element label')
def find_element(udid, text, name, type, label):
    """
    Find UI element and get its coordinates

    Example: ios_cli find-element --udid XXX --text "Login"
    """
    try:
        dm = get_device_manager()
        device = dm.get_device(udid)

        ui = UIAutomator(device)

        click.echo("Searching for element...")

        element = ui.find_element(text=text, name=name, type=type, label=label)

        if element:
            click.echo("\n✅ Element found:")
            click.echo(f"  Type: {element.type}")
            click.echo(f"  Name: {element.name}")
            click.echo(f"  Label: {element.label}")
            click.echo(f"  Coordinates: ({element.x}, {element.y})")
            click.echo(f"  Size: {element.width}x{element.height}")
            click.echo(f"  Center: ({element.center_x}, {element.center_y})")
        else:
            click.echo("❌ Element not found", err=True)
            sys.exit(1)

    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


# ============================================================================
# TOUCH COMMANDS
# ============================================================================

@cli.command()
@click.option('--udid', required=True, help='Device UDID')
@click.option('--x', type=int, required=True, help='X coordinate')
@click.option('--y', type=int, required=True, help='Y coordinate')
@click.option('--count', type=int, default=1, help='Number of taps')
def tap(udid, x, y, count):
    """
    Tap at coordinates

    Similar to: adb shell input tap x y
    """
    try:
        dm = get_device_manager()
        device = dm.get_device(udid)

        touch = Touch(device)
        touch.tap(x, y, count=count)

        click.echo(f"✅ Tapped at ({x}, {y})")

    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.option('--udid', required=True, help='Device UDID')
@click.option('--from-x', type=int, required=True, help='Start X coordinate')
@click.option('--from-y', type=int, required=True, help='Start Y coordinate')
@click.option('--to-x', type=int, required=True, help='End X coordinate')
@click.option('--to-y', type=int, required=True, help='End Y coordinate')
@click.option('--duration', type=float, default=0.5, help='Swipe duration in seconds')
def swipe(udid, from_x, from_y, to_x, to_y, duration):
    """
    Swipe gesture

    Similar to: adb shell input swipe x1 y1 x2 y2 duration
    """
    try:
        dm = get_device_manager()
        device = dm.get_device(udid)

        touch = Touch(device)
        touch.swipe(from_x, from_y, to_x, to_y, duration=duration)

        click.echo(f"✅ Swiped from ({from_x}, {from_y}) to ({to_x}, {to_y})")

    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command('long-press')
@click.option('--udid', required=True, help='Device UDID')
@click.option('--x', type=int, required=True, help='X coordinate')
@click.option('--y', type=int, required=True, help='Y coordinate')
@click.option('--duration', type=float, default=1.0, help='Press duration in seconds')
def long_press(udid, x, y, duration):
    """Long press at coordinates"""
    try:
        dm = get_device_manager()
        device = dm.get_device(udid)

        touch = Touch(device)
        touch.long_press(x, y, duration=duration)

        click.echo(f"✅ Long pressed at ({x}, {y})")

    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


# ============================================================================
# KEYBOARD COMMANDS
# ============================================================================

@cli.command('type')
@click.argument('text')
@click.option('--udid', required=True, help='Device UDID')
def type_text(udid, text):
    """
    Type text

    Similar to: adb shell input text "hello"
    """
    try:
        dm = get_device_manager()
        device = dm.get_device(udid)

        keyboard = Keyboard(device)
        keyboard.type_text(text)

        click.echo(f"✅ Typed: {text}")

    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command('press-key')
@click.option('--udid', required=True, help='Device UDID')
@click.option('--key', required=True, help='Key name (return, delete, home, etc.)')
def press_key(udid, key):
    """
    Press a key

    Similar to: adb shell input keyevent KEYCODE_ENTER
    """
    try:
        dm = get_device_manager()
        device = dm.get_device(udid)

        keyboard = Keyboard(device)
        keyboard.press_key(key)

        click.echo(f"✅ Pressed key: {key}")

    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


# ============================================================================
# APP MANAGEMENT COMMANDS
# ============================================================================

@cli.command('install-app')
@click.option('--udid', required=True, help='Device UDID')
@click.option('--path', required=True, help='Path to .ipa or .app file')
def install_app(udid, path):
    """
    Install app on device

    Similar to: adb install app.apk
    """
    try:
        dm = get_device_manager()
        success = dm.install_app(udid, path)

        if success:
            click.echo("✅ App installed successfully")
        else:
            click.echo("❌ App installation failed", err=True)
            sys.exit(1)

    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command('uninstall-app')
@click.option('--udid', required=True, help='Device UDID')
@click.option('--bundle-id', required=True, help='App bundle identifier')
def uninstall_app(udid, bundle_id):
    """
    Uninstall app from device

    Similar to: adb uninstall com.app.package
    """
    try:
        dm = get_device_manager()
        success = dm.uninstall_app(udid, bundle_id)

        if success:
            click.echo("✅ App uninstalled successfully")
        else:
            click.echo("❌ App uninstall failed", err=True)
            sys.exit(1)

    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command('list-apps')
@click.option('--udid', required=True, help='Device UDID')
def list_apps(udid):
    """List installed apps"""
    try:
        dm = get_device_manager()
        apps = dm.list_installed_apps(udid)

        if not apps:
            click.echo("No user apps found")
            return

        click.echo(f"Found {len(apps)} apps:\n")
        for app in apps:
            click.echo(f"  {app['bundle_id']:50s} - {app['name']}")

    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


# ============================================================================
# UTILITY COMMANDS
# ============================================================================

@cli.command()
@click.option('--udid', required=True, help='Device UDID')
@click.option('--output', '-o', help='Output file path')
def screenshot(udid, output):
    """
    Take screenshot

    Similar to: adb shell screencap -p /sdcard/screen.png
    """
    try:
        dm = get_device_manager()
        path = dm.take_screenshot(udid, output)

        click.echo(f"✅ Screenshot saved: {path}")

    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command()
def version():
    """Show version information"""
    click.echo("iOS Automation Framework v1.0.0")
    click.echo("A comprehensive iOS automation solution")


if __name__ == '__main__':
    cli()
