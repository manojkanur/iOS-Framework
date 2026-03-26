"""
Device Manager - iOS Device Connection and Management

Handles device discovery, connection, and lifecycle management.
Similar to Android's ADB device management.
"""

import subprocess
import json
import logging
import time
from typing import List, Dict, Optional
from pathlib import Path


class Device:
    """Represents a connected iOS device"""

    def __init__(self, udid: str, name: str = None, model: str = None, version: str = None):
        self.udid = udid
        self.name = name
        self.model = model
        self.version = version
        self.wda_port = 8100
        self.wda_process = None
        self.logger = logging.getLogger(f"Device[{udid[:8]}]")

    def __repr__(self):
        return f"Device(udid={self.udid[:8]}..., name={self.name}, model={self.model}, version={self.version})"


class DeviceManager:
    """
    iOS Device Manager

    Provides functionality similar to Android's ADB:
    - Device discovery and listing
    - Device information retrieval
    - App installation and management
    - Screenshot capture
    """

    def __init__(self):
        self.logger = logging.getLogger("DeviceManager")
        self._devices = {}
        self._check_dependencies()

    def _check_dependencies(self):
        """Check if required tools are installed"""
        required_tools = ['idevice_id', 'ideviceinfo', 'ideviceinstaller', 'idevicescreenshot']

        for tool in required_tools:
            if not self._command_exists(tool):
                raise RuntimeError(
                    f"{tool} not found. Please run ./installer/install.sh"
                )

    def _command_exists(self, command: str) -> bool:
        """Check if a command exists in PATH"""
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

    def _run_command(self, cmd: List[str], timeout: int = 30) -> str:
        """Run a shell command and return output"""
        try:
            result = subprocess.run(
                cmd,
                check=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                timeout=timeout,
                text=True
            )
            return result.stdout.strip()
        except subprocess.CalledProcessError as e:
            self.logger.error(f"Command failed: {' '.join(cmd)}")
            self.logger.error(f"Error: {e.stderr}")
            raise
        except subprocess.TimeoutExpired:
            self.logger.error(f"Command timed out: {' '.join(cmd)}")
            raise

    def list_devices(self) -> List[str]:
        """
        List all connected iOS device UDIDs

        Similar to: adb devices

        Returns:
            List of device UDIDs
        """
        try:
            output = self._run_command(['idevice_id', '-l'])
            if not output:
                return []
            return [line.strip() for line in output.split('\n') if line.strip()]
        except Exception as e:
            self.logger.error(f"Failed to list devices: {e}")
            return []

    def get_device_info(self, udid: str) -> Dict:
        """
        Get detailed device information

        Similar to: adb shell getprop

        Args:
            udid: Device UDID

        Returns:
            Dictionary with device information
        """
        try:
            # Get all device info
            output = self._run_command(['ideviceinfo', '-u', udid])

            info = {}
            for line in output.split('\n'):
                if ':' in line:
                    key, value = line.split(':', 1)
                    info[key.strip()] = value.strip()

            return {
                'udid': udid,
                'name': info.get('DeviceName', 'Unknown'),
                'model': info.get('ProductType', 'Unknown'),
                'version': info.get('ProductVersion', 'Unknown'),
                'build': info.get('BuildVersion', 'Unknown'),
                'serial': info.get('SerialNumber', 'Unknown'),
                'wifi_address': info.get('WiFiAddress', 'Unknown'),
                'battery_level': info.get('BatteryCurrentCapacity', 'Unknown'),
            }
        except Exception as e:
            self.logger.error(f"Failed to get device info: {e}")
            return {}

    def get_device(self, udid: str = None) -> Device:
        """
        Get a Device instance

        Args:
            udid: Device UDID (if None, uses first available device)

        Returns:
            Device instance
        """
        if udid is None:
            devices = self.list_devices()
            if not devices:
                raise RuntimeError("No iOS devices connected")
            udid = devices[0]
            self.logger.info(f"Using device: {udid}")

        if udid not in self._devices:
            info = self.get_device_info(udid)
            device = Device(
                udid=udid,
                name=info.get('name'),
                model=info.get('model'),
                version=info.get('version')
            )
            self._devices[udid] = device

        return self._devices[udid]

    def install_app(self, udid: str, app_path: str) -> bool:
        """
        Install an app on device

        Similar to: adb install app.apk

        Args:
            udid: Device UDID
            app_path: Path to .ipa or .app file

        Returns:
            True if successful
        """
        try:
            if not Path(app_path).exists():
                raise FileNotFoundError(f"App not found: {app_path}")

            self.logger.info(f"Installing {app_path} to device {udid[:8]}...")

            self._run_command(
                ['ideviceinstaller', '-u', udid, '-i', app_path],
                timeout=180
            )

            self.logger.info("App installed successfully")
            return True

        except Exception as e:
            self.logger.error(f"Failed to install app: {e}")
            return False

    def uninstall_app(self, udid: str, bundle_id: str) -> bool:
        """
        Uninstall an app from device

        Similar to: adb uninstall com.app.package

        Args:
            udid: Device UDID
            bundle_id: App bundle identifier

        Returns:
            True if successful
        """
        try:
            self.logger.info(f"Uninstalling {bundle_id} from device {udid[:8]}...")

            self._run_command(
                ['ideviceinstaller', '-u', udid, '-U', bundle_id]
            )

            self.logger.info("App uninstalled successfully")
            return True

        except Exception as e:
            self.logger.error(f"Failed to uninstall app: {e}")
            return False

    def list_installed_apps(self, udid: str, user_apps_only: bool = True) -> List[Dict]:
        """
        List installed apps on device

        Args:
            udid: Device UDID
            user_apps_only: If True, only show user-installed apps

        Returns:
            List of app information dictionaries
        """
        try:
            cmd = ['ideviceinstaller', '-u', udid, '-l']
            if user_apps_only:
                cmd.append('-o')
                cmd.append('list_user')

            output = self._run_command(cmd)

            apps = []
            for line in output.split('\n'):
                if ',' in line:
                    parts = line.split(',', 1)
                    if len(parts) == 2:
                        apps.append({
                            'bundle_id': parts[0].strip(),
                            'name': parts[1].strip().strip('"')
                        })

            return apps

        except Exception as e:
            self.logger.error(f"Failed to list apps: {e}")
            return []

    def take_screenshot(self, udid: str, output_path: str = None) -> str:
        """
        Take a screenshot of the device screen

        Similar to: adb shell screencap -p /sdcard/screen.png

        Args:
            udid: Device UDID
            output_path: Path to save screenshot (default: screenshot_timestamp.png)

        Returns:
            Path to saved screenshot
        """
        try:
            if output_path is None:
                timestamp = int(time.time())
                output_path = f"screenshot_{timestamp}.png"

            # Ensure parent directory exists
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)

            self._run_command(
                ['idevicescreenshot', '-u', udid, output_path]
            )

            self.logger.info(f"Screenshot saved: {output_path}")
            return output_path

        except Exception as e:
            self.logger.error(f"Failed to take screenshot: {e}")
            raise

    def restart_device(self, udid: str) -> bool:
        """
        Restart the device

        Similar to: adb reboot

        Args:
            udid: Device UDID

        Returns:
            True if successful
        """
        try:
            self.logger.warning(f"Restarting device {udid[:8]}...")
            # Note: idevicediagnostics may require additional setup
            self._run_command(
                ['idevicediagnostics', '-u', udid, 'restart']
            )
            return True
        except Exception as e:
            self.logger.error(f"Failed to restart device: {e}")
            return False

    def get_battery_info(self, udid: str) -> Dict:
        """
        Get battery information

        Args:
            udid: Device UDID

        Returns:
            Battery information dictionary
        """
        try:
            output = self._run_command(['ideviceinfo', '-u', udid, '-k', 'BatteryCurrentCapacity'])
            level = int(output) if output else 0

            return {
                'level': level,
                'charging': level == 100  # Simplified
            }
        except Exception as e:
            self.logger.error(f"Failed to get battery info: {e}")
            return {'level': 0, 'charging': False}

    def wait_for_device(self, udid: str = None, timeout: int = 60) -> bool:
        """
        Wait for a device to be connected

        Similar to: adb wait-for-device

        Args:
            udid: Device UDID (if None, waits for any device)
            timeout: Maximum wait time in seconds

        Returns:
            True if device connected, False if timeout
        """
        start_time = time.time()

        while time.time() - start_time < timeout:
            devices = self.list_devices()

            if udid is None:
                if devices:
                    return True
            else:
                if udid in devices:
                    return True

            time.sleep(1)

        return False


# Singleton instance
_device_manager = None


def get_device_manager() -> DeviceManager:
    """Get global DeviceManager instance"""
    global _device_manager
    if _device_manager is None:
        _device_manager = DeviceManager()
    return _device_manager
