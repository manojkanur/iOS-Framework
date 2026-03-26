"""
Unit tests for Device Manager

Run with: pytest tests/test_device_manager.py
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
import sys
from pathlib import Path

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.device_manager import DeviceManager, Device


class TestDevice:
    """Test Device class"""

    def test_device_initialization(self):
        """Test device object creation"""
        device = Device(
            udid="test-udid-12345",
            name="Test iPhone",
            model="iPhone13,2",
            version="15.0"
        )

        assert device.udid == "test-udid-12345"
        assert device.name == "Test iPhone"
        assert device.model == "iPhone13,2"
        assert device.version == "15.0"
        assert device.wda_port == 8100

    def test_device_repr(self):
        """Test device string representation"""
        device = Device(udid="test-udid-12345", name="Test iPhone")
        repr_str = repr(device)

        assert "test-udid" in repr_str
        assert "Test iPhone" in repr_str


class TestDeviceManager:
    """Test DeviceManager class"""

    @patch('core.device_manager.subprocess.run')
    def test_command_exists(self, mock_run):
        """Test command existence check"""
        dm = DeviceManager()

        # Command exists
        mock_run.return_value = MagicMock(returncode=0)
        assert dm._command_exists('idevice_id') == True

        # Command doesn't exist
        mock_run.side_effect = Exception()
        assert dm._command_exists('nonexistent') == False

    @patch('core.device_manager.subprocess.run')
    def test_list_devices(self, mock_run):
        """Test device listing"""
        dm = DeviceManager()

        # Mock idevice_id output
        mock_run.return_value = MagicMock(
            returncode=0,
            stdout="device-udid-1\ndevice-udid-2\n"
        )

        devices = dm.list_devices()

        assert len(devices) == 2
        assert "device-udid-1" in devices
        assert "device-udid-2" in devices

    @patch('core.device_manager.subprocess.run')
    def test_list_devices_empty(self, mock_run):
        """Test empty device list"""
        dm = DeviceManager()

        # No devices
        mock_run.return_value = MagicMock(
            returncode=0,
            stdout=""
        )

        devices = dm.list_devices()
        assert len(devices) == 0

    @patch('core.device_manager.subprocess.run')
    def test_get_device_info(self, mock_run):
        """Test getting device information"""
        dm = DeviceManager()

        # Mock ideviceinfo output
        mock_output = """
DeviceName: Test iPhone
ProductType: iPhone13,2
ProductVersion: 15.0
BuildVersion: 19A346
SerialNumber: TESTSERIAL123
        """

        mock_run.return_value = MagicMock(
            returncode=0,
            stdout=mock_output
        )

        info = dm.get_device_info("test-udid")

        assert info['name'] == 'Test iPhone'
        assert info['model'] == 'iPhone13,2'
        assert info['version'] == '15.0'
        assert info['udid'] == 'test-udid'

    @patch.object(DeviceManager, 'list_devices')
    @patch.object(DeviceManager, 'get_device_info')
    def test_get_device(self, mock_info, mock_list):
        """Test getting device object"""
        dm = DeviceManager()

        mock_list.return_value = ['device-1']
        mock_info.return_value = {
            'name': 'Test iPhone',
            'model': 'iPhone13,2',
            'version': '15.0'
        }

        device = dm.get_device('device-1')

        assert isinstance(device, Device)
        assert device.udid == 'device-1'
        assert device.name == 'Test iPhone'

    @patch.object(DeviceManager, 'list_devices')
    def test_get_device_no_udid(self, mock_list):
        """Test getting first available device"""
        dm = DeviceManager()

        mock_list.return_value = ['device-1', 'device-2']

        with patch.object(dm, 'get_device_info') as mock_info:
            mock_info.return_value = {
                'name': 'Test iPhone',
                'model': 'iPhone13,2',
                'version': '15.0'
            }

            device = dm.get_device()
            assert device.udid == 'device-1'

    @patch.object(DeviceManager, 'list_devices')
    def test_get_device_no_devices(self, mock_list):
        """Test error when no devices available"""
        dm = DeviceManager()
        mock_list.return_value = []

        with pytest.raises(RuntimeError, match="No iOS devices connected"):
            dm.get_device()


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
