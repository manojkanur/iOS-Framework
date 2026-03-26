"""
WebDriverAgent Client

Low-level HTTP client for communicating with WebDriverAgent running on iOS device.
Provides the foundation for UI automation.
"""

import requests
import json
import logging
import time
from typing import Dict, Any, Optional, List
from urllib.parse import urljoin


class WDAClient:
    """
    WebDriverAgent HTTP Client

    Communicates with WebDriverAgent running on iOS device to perform automation actions.
    """

    def __init__(self, host: str = "127.0.0.1", port: int = 8100):
        self.host = host
        self.port = port
        self.base_url = f"http://{host}:{port}"
        self.session_id = None
        self.logger = logging.getLogger("WDAClient")
        self.timeout = 60

    def _request(self, method: str, path: str, data: Dict = None, params: Dict = None) -> Dict:
        """
        Make HTTP request to WebDriverAgent

        Args:
            method: HTTP method (GET, POST, DELETE)
            path: API endpoint path
            data: Request body
            params: Query parameters

        Returns:
            Response JSON
        """
        url = urljoin(self.base_url, path)

        try:
            response = requests.request(
                method=method,
                url=url,
                json=data,
                params=params,
                timeout=self.timeout
            )

            response.raise_for_status()
            result = response.json()

            # Check for WebDriver errors
            if result.get('status') != 0:
                error_msg = result.get('value', {}).get('message', 'Unknown error')
                raise Exception(f"WebDriverAgent error: {error_msg}")

            return result

        except requests.exceptions.RequestException as e:
            self.logger.error(f"Request failed: {method} {url}")
            raise

    def health_check(self) -> bool:
        """
        Check if WebDriverAgent is running and responsive

        Returns:
            True if healthy
        """
        try:
            response = self._request('GET', '/status')
            return response.get('status') == 0
        except Exception as e:
            self.logger.error(f"Health check failed: {e}")
            return False

    def create_session(self, bundle_id: str = None) -> str:
        """
        Create a new automation session

        Args:
            bundle_id: App bundle ID to launch (optional)

        Returns:
            Session ID
        """
        capabilities = {
            'capabilities': {
                'alwaysMatch': {
                    'platformName': 'iOS',
                    'automationName': 'XCUITest'
                }
            }
        }

        if bundle_id:
            capabilities['capabilities']['alwaysMatch']['bundleId'] = bundle_id

        response = self._request('POST', '/session', data=capabilities)

        self.session_id = response.get('sessionId')
        self.logger.info(f"Session created: {self.session_id}")

        return self.session_id

    def delete_session(self):
        """Delete the current session"""
        if self.session_id:
            try:
                self._request('DELETE', f'/session/{self.session_id}')
                self.logger.info("Session deleted")
            except Exception as e:
                self.logger.error(f"Failed to delete session: {e}")
            finally:
                self.session_id = None

    def get_page_source(self) -> str:
        """
        Get current UI hierarchy as XML

        Similar to Android's uiautomator dump

        Returns:
            XML string of UI hierarchy
        """
        self._ensure_session()

        response = self._request('GET', f'/session/{self.session_id}/source')
        return response.get('value', '')

    def find_element(self, using: str, value: str) -> Dict:
        """
        Find a UI element

        Args:
            using: Locator strategy (id, xpath, name, class name, accessibility id)
            value: Locator value

        Returns:
            Element dictionary with ELEMENT key
        """
        self._ensure_session()

        data = {
            'using': using,
            'value': value
        }

        response = self._request('POST', f'/session/{self.session_id}/element', data=data)
        return response.get('value', {})

    def find_elements(self, using: str, value: str) -> List[Dict]:
        """
        Find multiple UI elements

        Args:
            using: Locator strategy
            value: Locator value

        Returns:
            List of element dictionaries
        """
        self._ensure_session()

        data = {
            'using': using,
            'value': value
        }

        response = self._request('POST', f'/session/{self.session_id}/elements', data=data)
        return response.get('value', [])

    def get_element_rect(self, element_id: str) -> Dict:
        """
        Get element position and size

        Args:
            element_id: Element ID

        Returns:
            Dictionary with x, y, width, height
        """
        self._ensure_session()

        response = self._request('GET', f'/session/{self.session_id}/element/{element_id}/rect')
        return response.get('value', {})

    def tap_coordinates(self, x: int, y: int):
        """
        Tap at specific coordinates

        Similar to: adb shell input tap x y

        Args:
            x: X coordinate
            y: Y coordinate
        """
        self._ensure_session()

        data = {
            'x': x,
            'y': y
        }

        self._request('POST', f'/session/{self.session_id}/wda/tap/0', data=data)

    def swipe(self, from_x: int, from_y: int, to_x: int, to_y: int, duration: float = 0.5):
        """
        Perform swipe gesture

        Args:
            from_x: Starting X coordinate
            from_y: Starting Y coordinate
            to_x: Ending X coordinate
            to_y: Ending Y coordinate
            duration: Swipe duration in seconds
        """
        self._ensure_session()

        data = {
            'fromX': from_x,
            'fromY': from_y,
            'toX': to_x,
            'toY': to_y,
            'duration': duration
        }

        self._request('POST', f'/session/{self.session_id}/wda/dragfromtoforduration', data=data)

    def send_keys(self, text: str, element_id: str = None):
        """
        Send keyboard input

        Similar to: adb shell input text "hello"

        Args:
            text: Text to type
            element_id: Element to type into (optional, types into focused element if None)
        """
        self._ensure_session()

        data = {
            'value': list(text)
        }

        if element_id:
            path = f'/session/{self.session_id}/element/{element_id}/value'
        else:
            path = f'/session/{self.session_id}/wda/keys'

        self._request('POST', path, data=data)

    def press_button(self, button_name: str):
        """
        Press a hardware or system button

        Args:
            button_name: Button name (home, volumeUp, volumeDown, etc.)
        """
        self._ensure_session()

        data = {
            'name': button_name
        }

        self._request('POST', f'/session/{self.session_id}/wda/pressButton', data=data)

    def get_window_size(self) -> Dict:
        """
        Get screen dimensions

        Returns:
            Dictionary with width and height
        """
        self._ensure_session()

        response = self._request('GET', f'/session/{self.session_id}/window/size')
        return response.get('value', {})

    def take_screenshot(self) -> str:
        """
        Take screenshot

        Returns:
            Base64 encoded PNG image
        """
        self._ensure_session()

        response = self._request('GET', f'/session/{self.session_id}/screenshot')
        return response.get('value', '')

    def get_active_app_info(self) -> Dict:
        """
        Get information about active app

        Returns:
            Dictionary with bundle ID, process ID, name
        """
        self._ensure_session()

        response = self._request('GET', f'/session/{self.session_id}/wda/activeAppInfo')
        return response.get('value', {})

    def launch_app(self, bundle_id: str):
        """
        Launch an app

        Args:
            bundle_id: App bundle identifier
        """
        self._ensure_session()

        data = {
            'bundleId': bundle_id
        }

        self._request('POST', f'/session/{self.session_id}/wda/apps/launch', data=data)

    def terminate_app(self, bundle_id: str):
        """
        Terminate an app

        Args:
            bundle_id: App bundle identifier
        """
        self._ensure_session()

        data = {
            'bundleId': bundle_id
        }

        self._request('POST', f'/session/{self.session_id}/wda/apps/terminate', data=data)

    def _ensure_session(self):
        """Ensure a session exists"""
        if not self.session_id:
            self.create_session()

    def __enter__(self):
        """Context manager support"""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Cleanup on context exit"""
        self.delete_session()
