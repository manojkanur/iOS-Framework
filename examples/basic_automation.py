#!/usr/bin/env python3
"""
Basic iOS Automation Example

Demonstrates fundamental automation operations:
- Device connection
- UI element discovery
- Tap operations
- Keyboard input
- Screenshots
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.device_manager import get_device_manager
from core.ui_automator import UIAutomator
from core.keyboard import Keyboard
from core.touch import Touch
import time


def main():
    # Get device
    dm = get_device_manager()

    devices = dm.list_devices()
    if not devices:
        print("No devices connected!")
        return

    device = dm.get_device(devices[0])
    print(f"Using device: {device.name} ({device.udid[:8]}...)")

    # Initialize automation modules
    ui = UIAutomator(device)
    keyboard = Keyboard(device)
    touch = Touch(device)

    # Example 1: Take screenshot
    print("\n1. Taking screenshot...")
    screenshot_path = dm.take_screenshot(device.udid, "example_screenshot.png")
    print(f"   Screenshot saved: {screenshot_path}")

    # Example 2: Dump UI hierarchy
    print("\n2. Dumping UI hierarchy...")
    hierarchy = ui.dump_hierarchy()
    print(f"   Screen size: {hierarchy['screen_size']}")

    # Example 3: Find and tap button
    print("\n3. Finding button example...")
    button = ui.find_element(type="XCUIElementTypeButton")
    if button:
        print(f"   Found button: {button.name} at ({button.x}, {button.y})")
        print(f"   Tapping button...")
        touch.tap(button.center_x, button.center_y)
        time.sleep(1)

    # Example 4: Type text
    print("\n4. Text input example...")
    text_field = ui.find_element(type="XCUIElementTypeTextField")
    if text_field:
        print(f"   Found text field at ({text_field.x}, {text_field.y})")
        print(f"   Tapping text field...")
        touch.tap(text_field.center_x, text_field.center_y)
        time.sleep(0.5)

        print(f"   Typing text...")
        keyboard.type_text("Hello iOS Automation!")
        time.sleep(0.5)

        print(f"   Pressing return...")
        keyboard.press_key("return")

    # Example 5: Swipe gesture
    print("\n5. Swipe gesture example...")
    screen_size = ui.get_screen_size()
    print(f"   Swiping up...")
    touch.swipe_up()
    time.sleep(1)

    # Example 6: Get all clickable elements
    print("\n6. Finding clickable elements...")
    clickable = ui.get_all_clickable_elements()
    print(f"   Found {len(clickable)} clickable elements:")
    for i, elem in enumerate(clickable[:5], 1):  # Show first 5
        print(f"     {i}. {elem.type} - {elem.name or elem.label}")

    print("\n✅ Automation examples complete!")


if __name__ == "__main__":
    main()
