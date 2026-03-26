#!/usr/bin/env python3
"""
Advanced iOS Automation Workflow

Demonstrates complex automation scenarios:
- App launch and navigation
- Form filling
- Scroll operations
- Conditional logic based on UI state
- Error handling
"""

import sys
from pathlib import Path
import time
import logging

sys.path.insert(0, str(Path(__file__).parent.parent))

from core.device_manager import get_device_manager
from core.ui_automator import UIAutomator
from core.keyboard import Keyboard
from core.touch import Touch

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class iOSAutomationWorkflow:
    """Advanced automation workflow class"""

    def __init__(self, device):
        self.device = device
        self.ui = UIAutomator(device)
        self.keyboard = Keyboard(device)
        self.touch = Touch(device)
        self.dm = get_device_manager()

    def wait_for_element(self, timeout=10, **kwargs):
        """Wait for element with timeout"""
        logger.info(f"Waiting for element: {kwargs}")
        element = self.ui.wait_for_element(timeout=timeout, **kwargs)

        if not element:
            raise TimeoutError(f"Element not found: {kwargs}")

        return element

    def tap_element_by_text(self, text):
        """Find and tap element by text"""
        logger.info(f"Tapping element with text: {text}")
        element = self.wait_for_element(text=text)
        self.touch.tap(element.center_x, element.center_y)
        time.sleep(0.5)

    def fill_text_field(self, field_name, text):
        """Fill text field by name"""
        logger.info(f"Filling field '{field_name}' with: {text}")

        # Find text field
        field = self.wait_for_element(name=field_name)

        # Tap to focus
        self.touch.tap(field.center_x, field.center_y)
        time.sleep(0.3)

        # Clear existing text
        self.keyboard.clear_text()
        time.sleep(0.2)

        # Type new text
        self.keyboard.type_text(text)
        time.sleep(0.3)

    def scroll_to_element_by_text(self, text, max_attempts=5):
        """Scroll until element is visible"""
        logger.info(f"Scrolling to element: {text}")

        for i in range(max_attempts):
            element = self.ui.find_element(text=text)
            if element and element.visible:
                logger.info("Element found!")
                return element

            logger.info(f"Scroll attempt {i+1}/{max_attempts}")
            self.touch.swipe_up()
            time.sleep(0.5)

        raise TimeoutError(f"Element not found after scrolling: {text}")

    def verify_screen(self, expected_text):
        """Verify current screen contains expected text"""
        logger.info(f"Verifying screen contains: {expected_text}")
        element = self.ui.find_element(text=expected_text)

        if not element:
            # Take screenshot for debugging
            screenshot = self.dm.take_screenshot(
                self.device.udid,
                f"error_{int(time.time())}.png"
            )
            raise AssertionError(
                f"Screen verification failed. Screenshot: {screenshot}"
            )

        logger.info("Screen verified!")

    def execute_login_workflow(self, username, password):
        """
        Example: Login workflow

        This demonstrates a typical login scenario with:
        - Field population
        - Button tapping
        - Screen verification
        """
        logger.info("=== Starting Login Workflow ===")

        try:
            # Step 1: Verify we're on login screen
            self.verify_screen("Login")

            # Step 2: Fill username
            self.fill_text_field("username", username)

            # Step 3: Fill password
            self.fill_text_field("password", password)

            # Step 4: Tap login button
            self.tap_element_by_text("Login")
            time.sleep(2)

            # Step 5: Verify success
            self.verify_screen("Welcome")

            logger.info("✅ Login successful!")
            return True

        except Exception as e:
            logger.error(f"❌ Login failed: {e}")
            return False

    def execute_form_filling_workflow(self, form_data):
        """
        Example: Complex form filling

        Args:
            form_data: Dictionary of field_name: value pairs
        """
        logger.info("=== Starting Form Filling Workflow ===")

        try:
            for field_name, value in form_data.items():
                logger.info(f"Processing field: {field_name}")

                # Scroll to field if needed
                field = self.scroll_to_element_by_text(field_name)

                # Tap and fill
                self.touch.tap(field.center_x, field.center_y)
                time.sleep(0.3)

                self.keyboard.type_text(str(value))
                time.sleep(0.3)

                # Hide keyboard if shown
                if self.keyboard.is_keyboard_shown():
                    self.keyboard.hide_keyboard()
                    time.sleep(0.3)

            logger.info("✅ Form filled successfully!")
            return True

        except Exception as e:
            logger.error(f"❌ Form filling failed: {e}")
            return False

    def execute_navigation_workflow(self, navigation_path):
        """
        Example: Navigate through app screens

        Args:
            navigation_path: List of button/link texts to tap
        """
        logger.info("=== Starting Navigation Workflow ===")

        try:
            for step, button_text in enumerate(navigation_path, 1):
                logger.info(f"Step {step}: Tapping '{button_text}'")

                self.tap_element_by_text(button_text)
                time.sleep(1)

            logger.info("✅ Navigation complete!")
            return True

        except Exception as e:
            logger.error(f"❌ Navigation failed: {e}")
            return False

    def take_workflow_screenshot(self, name):
        """Take screenshot with descriptive name"""
        timestamp = int(time.time())
        filename = f"workflow_{name}_{timestamp}.png"
        path = self.dm.take_screenshot(self.device.udid, filename)
        logger.info(f"Screenshot: {path}")
        return path


def main():
    """Main execution"""

    # Get device
    dm = get_device_manager()
    devices = dm.list_devices()

    if not devices:
        logger.error("No devices connected!")
        return

    device = dm.get_device(devices[0])
    logger.info(f"Using device: {device.name}")

    # Initialize workflow
    workflow = iOSAutomationWorkflow(device)

    # Example 1: Login workflow
    logger.info("\n" + "="*60)
    logger.info("Example 1: Login Workflow")
    logger.info("="*60)

    # workflow.execute_login_workflow(
    #     username="test@example.com",
    #     password="password123"
    # )

    # Example 2: Form filling
    logger.info("\n" + "="*60)
    logger.info("Example 2: Form Filling Workflow")
    logger.info("="*60)

    # form_data = {
    #     "First Name": "John",
    #     "Last Name": "Doe",
    #     "Email": "john@example.com",
    #     "Phone": "1234567890"
    # }
    # workflow.execute_form_filling_workflow(form_data)

    # Example 3: Navigation
    logger.info("\n" + "="*60)
    logger.info("Example 3: Navigation Workflow")
    logger.info("="*60)

    # navigation_path = ["Menu", "Settings", "Profile"]
    # workflow.execute_navigation_workflow(navigation_path)

    logger.info("\n✅ Advanced workflow examples complete!")
    logger.info("\nNote: Uncomment specific workflows to test with your app")


if __name__ == "__main__":
    main()
