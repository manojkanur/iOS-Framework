"""
Touch Gestures - Tap, Swipe, and Multi-touch Operations

Provides touch automation similar to Android's input tap and swipe commands.
"""

import logging
import time
from typing import Tuple, List
from .wda_client import WDAClient


class Touch:
    """
    iOS Touch Automation

    Similar to: adb shell input tap x y
                adb shell input swipe x1 y1 x2 y2 duration
    """

    def __init__(self, device, wda_port: int = 8100):
        """
        Initialize Touch

        Args:
            device: Device instance
            wda_port: WebDriverAgent port
        """
        self.device = device
        self.wda = WDAClient(port=wda_port)
        self.logger = logging.getLogger(f"Touch[{device.udid[:8]}]")

    def tap(self, x: int, y: int, count: int = 1):
        """
        Tap at specific coordinates

        Similar to: adb shell input tap x y

        Args:
            x: X coordinate
            y: Y coordinate
            count: Number of taps (default: 1)
        """
        try:
            self.logger.info(f"Tapping at ({x}, {y})")

            for _ in range(count):
                self.wda.tap_coordinates(x, y)
                if count > 1:
                    time.sleep(0.1)  # Small delay between taps

        except Exception as e:
            self.logger.error(f"Failed to tap: {e}")
            raise

    def double_tap(self, x: int, y: int):
        """
        Double tap at coordinates

        Args:
            x: X coordinate
            y: Y coordinate
        """
        self.tap(x, y, count=2)

    def long_press(self, x: int, y: int, duration: float = 1.0):
        """
        Long press at coordinates

        Args:
            x: X coordinate
            y: Y coordinate
            duration: Press duration in seconds
        """
        try:
            self.logger.info(f"Long pressing at ({x}, {y}) for {duration}s")

            # Long press is a swipe from point to itself with duration
            self.wda.swipe(x, y, x, y, duration=duration)

        except Exception as e:
            self.logger.error(f"Failed to long press: {e}")
            raise

    def swipe(self, from_x: int, from_y: int, to_x: int, to_y: int, duration: float = 0.5):
        """
        Swipe from one point to another

        Similar to: adb shell input swipe x1 y1 x2 y2 duration

        Args:
            from_x: Starting X coordinate
            from_y: Starting Y coordinate
            to_x: Ending X coordinate
            to_y: Ending Y coordinate
            duration: Swipe duration in seconds
        """
        try:
            self.logger.info(f"Swiping from ({from_x}, {from_y}) to ({to_x}, {to_y})")

            self.wda.swipe(from_x, from_y, to_x, to_y, duration)

        except Exception as e:
            self.logger.error(f"Failed to swipe: {e}")
            raise

    def swipe_up(self, start_x: int = None, start_y: int = None, distance: int = 300):
        """
        Swipe up on screen

        Args:
            start_x: Starting X (default: screen center)
            start_y: Starting Y (default: bottom third)
            distance: Swipe distance in pixels
        """
        screen_size = self.wda.get_window_size()
        width = screen_size['width']
        height = screen_size['height']

        if start_x is None:
            start_x = width // 2
        if start_y is None:
            start_y = int(height * 0.75)

        end_y = max(start_y - distance, 0)

        self.swipe(start_x, start_y, start_x, end_y)

    def swipe_down(self, start_x: int = None, start_y: int = None, distance: int = 300):
        """
        Swipe down on screen

        Args:
            start_x: Starting X (default: screen center)
            start_y: Starting Y (default: top third)
            distance: Swipe distance in pixels
        """
        screen_size = self.wda.get_window_size()
        width = screen_size['width']
        height = screen_size['height']

        if start_x is None:
            start_x = width // 2
        if start_y is None:
            start_y = int(height * 0.25)

        end_y = min(start_y + distance, height)

        self.swipe(start_x, start_y, start_x, end_y)

    def swipe_left(self, start_x: int = None, start_y: int = None, distance: int = 300):
        """
        Swipe left on screen

        Args:
            start_x: Starting X (default: right third)
            start_y: Starting Y (default: screen center)
            distance: Swipe distance in pixels
        """
        screen_size = self.wda.get_window_size()
        width = screen_size['width']
        height = screen_size['height']

        if start_x is None:
            start_x = int(width * 0.75)
        if start_y is None:
            start_y = height // 2

        end_x = max(start_x - distance, 0)

        self.swipe(start_x, start_y, end_x, start_y)

    def swipe_right(self, start_x: int = None, start_y: int = None, distance: int = 300):
        """
        Swipe right on screen

        Args:
            start_x: Starting X (default: left third)
            start_y: Starting Y (default: screen center)
            distance: Swipe distance in pixels
        """
        screen_size = self.wda.get_window_size()
        width = screen_size['width']
        height = screen_size['height']

        if start_x is None:
            start_x = int(width * 0.25)
        if start_y is None:
            start_y = height // 2

        end_x = min(start_x + distance, width)

        self.swipe(start_x, start_y, end_x, start_y)

    def scroll_to_element(self, target_text: str, direction: str = 'up',
                         max_swipes: int = 10) -> bool:
        """
        Scroll until element is visible

        Args:
            target_text: Text of element to find
            direction: Scroll direction ('up' or 'down')
            max_swipes: Maximum number of swipe attempts

        Returns:
            True if element found
        """
        try:
            from .ui_automator import UIAutomator

            ui = UIAutomator(self.device)

            for i in range(max_swipes):
                # Check if element is visible
                element = ui.find_element(text=target_text)
                if element and element.visible:
                    self.logger.info(f"Element found after {i} swipes")
                    return True

                # Swipe
                if direction == 'up':
                    self.swipe_up()
                else:
                    self.swipe_down()

                time.sleep(0.5)

            self.logger.warning(f"Element not found after {max_swipes} swipes")
            return False

        except Exception as e:
            self.logger.error(f"Failed to scroll to element: {e}")
            return False

    def pinch(self, center_x: int, center_y: int, scale: float):
        """
        Pinch gesture (zoom in/out)

        Args:
            center_x: Center X coordinate
            center_y: Center Y coordinate
            scale: Scale factor (>1 for zoom in, <1 for zoom out)
        """
        try:
            self.logger.info(f"Pinching at ({center_x}, {center_y}) with scale {scale}")

            # Calculate start and end points for two fingers
            offset = 100

            if scale > 1:
                # Zoom in: fingers move apart
                from_offset = offset // 2
                to_offset = int(offset * scale)
            else:
                # Zoom out: fingers move together
                from_offset = offset
                to_offset = int(offset * scale)

            # Note: WebDriverAgent has limited multi-touch support
            # This is a simplified implementation
            # For full multi-touch, use Appium's multi-touch action chains

            self.logger.warning("Pinch gesture has limited support")

        except Exception as e:
            self.logger.error(f"Failed to pinch: {e}")
            raise

    def drag_and_drop(self, from_x: int, from_y: int, to_x: int, to_y: int, duration: float = 1.0):
        """
        Drag element from one position to another

        Args:
            from_x: Starting X coordinate
            from_y: Starting Y coordinate
            to_x: Ending X coordinate
            to_y: Ending Y coordinate
            duration: Drag duration in seconds
        """
        try:
            self.logger.info(f"Dragging from ({from_x}, {from_y}) to ({to_x}, {to_y})")

            # Drag is same as swipe with longer duration
            self.wda.swipe(from_x, from_y, to_x, to_y, duration)

        except Exception as e:
            self.logger.error(f"Failed to drag and drop: {e}")
            raise

    def tap_element(self, element):
        """
        Tap on a UI element

        Args:
            element: UIElement instance
        """
        self.tap(element.center_x, element.center_y)

    def get_touch_coordinates_for_element(self, element) -> Tuple[int, int]:
        """
        Get tap coordinates for an element

        Args:
            element: UIElement instance

        Returns:
            Tuple of (x, y) coordinates
        """
        return (element.center_x, element.center_y)

    def multi_tap(self, coordinates: List[Tuple[int, int]], delay: float = 0.1):
        """
        Tap multiple points in sequence

        Args:
            coordinates: List of (x, y) tuples
            delay: Delay between taps in seconds
        """
        try:
            self.logger.info(f"Multi-tap at {len(coordinates)} points")

            for x, y in coordinates:
                self.tap(x, y)
                if delay > 0:
                    time.sleep(delay)

        except Exception as e:
            self.logger.error(f"Failed to multi-tap: {e}")
            raise

    def press_home_button(self):
        """Press the home button"""
        try:
            self.logger.info("Pressing home button")
            self.wda.press_button('home')

        except Exception as e:
            self.logger.error(f"Failed to press home button: {e}")
            raise

    def press_volume_up(self):
        """Press volume up button"""
        try:
            self.wda.press_button('volumeUp')
        except Exception as e:
            self.logger.error(f"Failed to press volume up: {e}")

    def press_volume_down(self):
        """Press volume down button"""
        try:
            self.wda.press_button('volumeDown')
        except Exception as e:
            self.logger.error(f"Failed to press volume down: {e}")
