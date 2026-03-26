"""
iOS Automation Framework - Core Module

This module provides the core functionality for iOS device automation,
including device management, UI interaction, keyboard operations, and gestures.
"""

__version__ = "1.0.0"
__author__ = "iOS Automation Team"

from .device_manager import DeviceManager
from .ui_automator import UIAutomator
from .keyboard import Keyboard
from .touch import Touch

__all__ = [
    'DeviceManager',
    'UIAutomator',
    'Keyboard',
    'Touch',
]
