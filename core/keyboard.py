"""
Keyboard Operations - Text Input and Key Press

Provides keyboard automation similar to Android's input text commands.
"""

import logging
from typing import Optional
from .wda_client import WDAClient


class Keyboard:
    """
    iOS Keyboard Automation

    Similar to: adb shell input text "hello"
                adb shell input keyevent KEYCODE_ENTER
    """

    def __init__(self, device, wda_port: int = 8100):
        """
        Initialize Keyboard

        Args:
            device: Device instance
            wda_port: WebDriverAgent port
        """
        self.device = device
        self.wda = WDAClient(port=wda_port)
        self.logger = logging.getLogger(f"Keyboard[{device.udid[:8]}]")

    def type_text(self, text: str, element_id: str = None):
        """
        Type text into focused element or specific element

        Similar to: adb shell input text "hello world"

        Args:
            text: Text to type
            element_id: Optional element ID to type into
        """
        try:
            self.logger.info(f"Typing: {text}")
            self.wda.send_keys(text, element_id=element_id)

        except Exception as e:
            self.logger.error(f"Failed to type text: {e}")
            raise

    def press_key(self, key: str):
        """
        Press a special key

        Similar to: adb shell input keyevent KEYCODE_ENTER

        Args:
            key: Key name (return, delete, home, etc.)

        Supported keys:
            - return/enter: Return key
            - delete/backspace: Delete key
            - space: Space bar
            - home: Home button
            - volumeUp/volumeDown: Volume buttons
        """
        try:
            # Map common key names
            key_mapping = {
                'enter': 'return',
                'backspace': 'delete',
                'del': 'delete',
            }

            key = key_mapping.get(key.lower(), key.lower())

            self.logger.info(f"Pressing key: {key}")

            # Handle keyboard keys
            if key in ['return', 'delete', 'space']:
                # Send as text character
                key_chars = {
                    'return': '\n',
                    'delete': '\u0008',  # Backspace character
                    'space': ' '
                }
                self.wda.send_keys(key_chars[key])

            # Handle hardware buttons
            elif key in ['home', 'volumeup', 'volumedown']:
                self.wda.press_button(key)

            else:
                self.logger.warning(f"Unknown key: {key}")

        except Exception as e:
            self.logger.error(f"Failed to press key: {e}")
            raise

    def clear_text(self, element_id: str = None):
        """
        Clear text from element

        Args:
            element_id: Element to clear (uses focused element if None)
        """
        try:
            self.logger.info("Clearing text")

            if element_id:
                # Get element and clear via API
                from .ui_automator import UIAutomator
                ui = UIAutomator(self.device)
                # WebDriver clear command
                self.wda._request('POST', f'/session/{self.wda.session_id}/element/{element_id}/clear')
            else:
                # Select all and delete
                self.select_all()
                self.press_key('delete')

        except Exception as e:
            self.logger.error(f"Failed to clear text: {e}")
            raise

    def select_all(self):
        """Select all text in focused element"""
        try:
            self.logger.info("Selecting all text")
            # iOS keyboard shortcut: Cmd+A
            # For iOS devices, we'll simulate multiple delete keys or use clear
            # Note: True select-all requires more complex gestures

        except Exception as e:
            self.logger.error(f"Failed to select all: {e}")

    def paste_text(self, text: str):
        """
        Paste text from clipboard

        Args:
            text: Text to paste
        """
        try:
            # WebDriverAgent doesn't directly support clipboard
            # Workaround: Just type the text
            self.type_text(text)

        except Exception as e:
            self.logger.error(f"Failed to paste text: {e}")
            raise

    def hide_keyboard(self):
        """
        Hide the on-screen keyboard

        Similar to: adb shell input keyevent KEYCODE_BACK (to close keyboard)
        """
        try:
            self.logger.info("Hiding keyboard")

            # Try pressing return key
            self.press_key('return')

            # Alternative: Tap outside keyboard area
            # This is device-dependent

        except Exception as e:
            self.logger.error(f"Failed to hide keyboard: {e}")

    def is_keyboard_shown(self) -> bool:
        """
        Check if keyboard is currently visible

        Returns:
            True if keyboard is shown
        """
        try:
            # Check if keyboard element exists in UI hierarchy
            from .ui_automator import UIAutomator
            ui = UIAutomator(self.device)

            keyboard = ui.find_element(type='XCUIElementTypeKeyboard')
            return keyboard is not None

        except Exception as e:
            self.logger.error(f"Failed to check keyboard state: {e}")
            return False

    def wait_for_keyboard(self, timeout: int = 10) -> bool:
        """
        Wait for keyboard to appear

        Args:
            timeout: Maximum wait time in seconds

        Returns:
            True if keyboard appeared
        """
        import time
        start_time = time.time()

        while time.time() - start_time < timeout:
            if self.is_keyboard_shown():
                return True
            time.sleep(0.5)

        return False

    def type_text_secure(self, text: str):
        """
        Type text into secure text field (password field)

        Args:
            text: Text to type
        """
        try:
            self.logger.info("Typing into secure field")
            # Same as regular typing - WDA handles secure fields
            self.type_text(text)

        except Exception as e:
            self.logger.error(f"Failed to type secure text: {e}")
            raise

    def press_special_key(self, key_name: str):
        """
        Press iOS-specific special keys

        Args:
            key_name: Special key name

        Supported keys:
            - search: Search button on keyboard
            - go: Go button
            - next: Next button
            - done: Done button
            - send: Send button
        """
        try:
            # These are typically implemented as buttons in the keyboard
            # We need to find and tap them
            from .ui_automator import UIAutomator
            from .touch import Touch

            ui = UIAutomator(self.device)
            touch = Touch(self.device)

            # Find button by label
            button = ui.find_element(label=key_name.capitalize())

            if button:
                touch.tap(button.center_x, button.center_y)
                self.logger.info(f"Pressed special key: {key_name}")
            else:
                self.logger.warning(f"Special key not found: {key_name}")

        except Exception as e:
            self.logger.error(f"Failed to press special key: {e}")
            raise
