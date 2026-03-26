#!/usr/bin/env python3
"""
iOS Interactive Shell - Control iPhone from Mac Terminal
Like 'adb shell' but for iOS!
"""

import sys
import os
import time
import json
import requests
from typing import Optional, Dict, Any
import subprocess

# Colors
class Colors:
    BLUE = '\033[0;34m'
    GREEN = '\033[0;32m'
    YELLOW = '\033[1;33m'
    RED = '\033[0;31m'
    CYAN = '\033[0;36m'
    MAGENTA = '\033[0;35m'
    NC = '\033[0m'  # No Color
    BOLD = '\033[1m'

# Device config
DEVICE_UDID = "00008140-001641DE1111801C"
WDA_URL = "http://localhost:8100"


class iOSShell:
    """Interactive iOS Shell"""

    def __init__(self):
        self.wda_url = WDA_URL
        self.session_id: Optional[str] = None
        self.device_udid = DEVICE_UDID
        self.screen_width = 0
        self.screen_height = 0
        self.bundle_id = None
        self.running = True

    def print_banner(self):
        """Print welcome banner"""
        banner = f"""
{Colors.CYAN}╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║           📱  iOS Interactive Shell  📱                   ║
║                                                           ║
║         Control your iPhone from Mac Terminal             ║
║              (Like 'adb shell' for iOS!)                  ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝{Colors.NC}

{Colors.GREEN}Device:{Colors.NC} DHVT's iPhone (iPhone 16 Pro, iOS 18.6)
{Colors.GREEN}UDID:{Colors.NC}   {DEVICE_UDID}
{Colors.GREEN}WDA:{Colors.NC}    {WDA_URL}

{Colors.YELLOW}Type 'help' for available commands{Colors.NC}
"""
        print(banner)

    def connect(self) -> bool:
        """Connect to WebDriverAgent"""
        print(f"{Colors.BLUE}[*]{Colors.NC} Connecting to WebDriverAgent...")

        try:
            response = requests.get(f"{self.wda_url}/status", timeout=5)
            if response.status_code == 200:
                print(f"{Colors.GREEN}[✓]{Colors.NC} Connected to WebDriverAgent")

                # Create session
                payload = {"capabilities": {"alwaysMatch": {}}}
                resp = requests.post(f"{self.wda_url}/session", json=payload, timeout=10)

                if resp.status_code == 200:
                    data = resp.json()
                    self.session_id = data.get("sessionId") or data.get("value", {}).get("sessionId")

                    # Get screen size
                    size_resp = requests.get(
                        f"{self.wda_url}/session/{self.session_id}/window/size",
                        timeout=5
                    )
                    if size_resp.status_code == 200:
                        size_data = size_resp.json()
                        size_value = size_data.get("value", {})
                        self.screen_width = size_value.get("width", 0)
                        self.screen_height = size_value.get("height", 0)

                    print(f"{Colors.GREEN}[✓]{Colors.NC} Session created: {self.session_id}")
                    print(f"{Colors.GREEN}[✓]{Colors.NC} Screen size: {self.screen_width}x{self.screen_height}")
                    return True

                print(f"{Colors.RED}[✗]{Colors.NC} Failed to create session")
                return False

        except Exception as e:
            print(f"{Colors.RED}[✗]{Colors.NC} Connection failed: {e}")
            print(f"\n{Colors.YELLOW}Make sure WebDriverAgent is running!{Colors.NC}")
            print(f"If not, run: {Colors.CYAN}./build_wda_now.sh{Colors.NC}\n")
            return False

    def tap(self, x: int, y: int) -> bool:
        """Tap at coordinates using W3C Actions API"""
        try:
            # Use W3C Actions API (more reliable than /wda/tap)
            payload = {
                "actions": [{
                    "type": "pointer",
                    "id": "finger1",
                    "parameters": {"pointerType": "touch"},
                    "actions": [
                        {"type": "pointerMove", "duration": 0, "x": x, "y": y},
                        {"type": "pointerDown", "button": 0},
                        {"type": "pause", "duration": 100},
                        {"type": "pointerUp", "button": 0}
                    ]
                }]
            }
            response = requests.post(
                f"{self.wda_url}/session/{self.session_id}/actions",
                json=payload,
                timeout=5
            )
            if response.status_code == 200:
                print(f"{Colors.GREEN}[✓]{Colors.NC} Tapped at ({x}, {y})")
                return True
            else:
                print(f"{Colors.YELLOW}[!]{Colors.NC} Tap response: {response.status_code}")
            return False
        except Exception as e:
            print(f"{Colors.RED}[✗]{Colors.NC} Tap failed: {e}")
            return False

    def type_text(self, text: str) -> bool:
        """Type text"""
        try:
            # First, get the active element or use keyboard
            payload = {"value": list(text)}
            response = requests.post(
                f"{self.wda_url}/session/{self.session_id}/wda/keys",
                json=payload,
                timeout=5
            )
            if response.status_code == 200:
                print(f"{Colors.GREEN}[✓]{Colors.NC} Typed: '{text}'")
                return True
            return False
        except Exception as e:
            print(f"{Colors.RED}[✗]{Colors.NC} Type failed: {e}")
            return False

    def find_elements_by_text(self, search_text: str):
        """Helper: Find elements by text and return list"""
        try:
            import xml.etree.ElementTree as ET

            # Get UI source
            response = requests.get(
                f"{self.wda_url}/session/{self.session_id}/source",
                timeout=15
            )

            if response.status_code != 200:
                return []

            xml_source = response.json().get("value", "")
            root = ET.fromstring(xml_source)

            matches = []
            search_lower = search_text.lower()

            # Search through all elements
            for elem in root.iter():
                name = elem.get('name', '')
                label = elem.get('label', '')
                value = elem.get('value', '')

                # Check if search text matches
                text_content = f"{name} {label} {value}".lower()
                if search_lower in text_content:
                    x = elem.get('x')
                    y = elem.get('y')
                    width = elem.get('width')
                    height = elem.get('height')

                    if x and y and width and height:
                        x, y, width, height = int(x), int(y), int(width), int(height)
                        matches.append({
                            'name': name,
                            'label': label,
                            'value': value,
                            'x': x,
                            'y': y,
                            'width': width,
                            'height': height
                        })

            return matches
        except Exception:
            return []

    def press_key(self, key_name: str) -> bool:
        """Press a keyboard key (Enter, Delete, Space, etc.)"""
        try:
            # Map common key names to their representations
            key_mapping = {
                # Enter/Return keys
                'enter': '\n',
                'return': '\n',

                # Delete/Backspace
                'delete': '\u0008',
                'backspace': '\u0008',
                'del': '\u0008',

                # Space
                'space': ' ',
                'spacebar': ' ',

                # Tab
                'tab': '\t',

                # Special iOS keyboard buttons (handled differently)
                'search': 'search',
                'go': 'go',
                'done': 'done',
                'next': 'next',
                'send': 'send',
            }

            key_lower = key_name.lower().strip()

            # Check if it's a mapped key
            if key_lower in key_mapping:
                key_char = key_mapping[key_lower]

                # If it's a special button (search, go, done, etc.)
                if key_char in ['search', 'go', 'done', 'next', 'send']:
                    # Try to find and tap the button on the keyboard
                    elements = self.find_elements_by_text(key_char.capitalize())
                    if elements:
                        elem = elements[0]
                        x = elem.get('x', 0) + (elem.get('width', 0) // 2)
                        y = elem.get('y', 0) + (elem.get('height', 0) // 2)
                        if self.tap(x, y):
                            print(f"{Colors.GREEN}[✓]{Colors.NC} Pressed '{key_name}' key")
                            return True
                    print(f"{Colors.YELLOW}[!]{Colors.NC} '{key_name}' button not found on keyboard")
                    return False
                else:
                    # Send the character
                    payload = {"value": [key_char]}
                    response = requests.post(
                        f"{self.wda_url}/session/{self.session_id}/wda/keys",
                        json=payload,
                        timeout=5
                    )
                    if response.status_code == 200:
                        print(f"{Colors.GREEN}[✓]{Colors.NC} Pressed '{key_name}' key")
                        return True
                    return False
            else:
                print(f"{Colors.RED}[✗]{Colors.NC} Unknown key: '{key_name}'")
                print(f"{Colors.YELLOW}Supported keys:{Colors.NC} enter, delete, space, tab, search, go, done, next, send")
                return False

        except Exception as e:
            print(f"{Colors.RED}[✗]{Colors.NC} Key press failed: {e}")
            return False

    def hide_keyboard(self) -> bool:
        """Hide the on-screen keyboard"""
        try:
            # Try to hide keyboard using WDA API
            response = requests.post(
                f"{self.wda_url}/wda/keyboard/dismiss",
                timeout=5
            )
            if response.status_code == 200:
                print(f"{Colors.GREEN}[✓]{Colors.NC} Keyboard hidden")
                return True

            # Fallback: try tapping outside keyboard area
            print(f"{Colors.YELLOW}[!]{Colors.NC} Trying alternative method...")
            return self.tap(self.screen_width // 2, 100)

        except Exception as e:
            print(f"{Colors.RED}[✗]{Colors.NC} Hide keyboard failed: {e}")
            return False

    def swipe(self, x1: int, y1: int, x2: int, y2: int, duration: float = 0.5) -> bool:
        """Swipe gesture using W3C Actions API"""
        try:
            # Use W3C Actions API for swipe
            duration_ms = int(duration * 1000)
            payload = {
                "actions": [{
                    "type": "pointer",
                    "id": "finger1",
                    "parameters": {"pointerType": "touch"},
                    "actions": [
                        {"type": "pointerMove", "duration": 0, "x": x1, "y": y1},
                        {"type": "pointerDown", "button": 0},
                        {"type": "pause", "duration": 50},
                        {"type": "pointerMove", "duration": duration_ms, "x": x2, "y": y2},
                        {"type": "pointerUp", "button": 0}
                    ]
                }]
            }
            response = requests.post(
                f"{self.wda_url}/session/{self.session_id}/actions",
                json=payload,
                timeout=30  # Increased timeout for slower devices
            )
            if response.status_code == 200:
                print(f"{Colors.GREEN}[✓]{Colors.NC} Swiped from ({x1},{y1}) to ({x2},{y2})")
                return True
            else:
                print(f"{Colors.YELLOW}[!]{Colors.NC} Swipe returned status {response.status_code}")
                return False
        except Exception as e:
            print(f"{Colors.RED}[✗]{Colors.NC} Swipe failed: {e}")
            return False

    def press_button(self, button: str) -> bool:
        """Press hardware button (home, volumeup, volumedown)"""
        try:
            payload = {"name": button}
            response = requests.post(
                f"{self.wda_url}/wda/pressButton",
                json=payload,
                timeout=5
            )
            if response.status_code == 200:
                print(f"{Colors.GREEN}[✓]{Colors.NC} Pressed {button} button")
                return True
            return False
        except Exception as e:
            print(f"{Colors.RED}[✗]{Colors.NC} Button press failed: {e}")
            return False

    def launch_app(self, bundle_id: str) -> bool:
        """Launch app by bundle ID"""
        try:
            payload = {"bundleId": bundle_id}
            response = requests.post(
                f"{self.wda_url}/session/{self.session_id}/wda/apps/launch",
                json=payload,
                timeout=10
            )
            if response.status_code == 200:
                self.bundle_id = bundle_id
                print(f"{Colors.GREEN}[✓]{Colors.NC} Launched app: {bundle_id}")
                return True
            return False
        except Exception as e:
            print(f"{Colors.RED}[✗]{Colors.NC} Launch failed: {e}")
            return False

    def terminate_app(self, bundle_id: str) -> bool:
        """Terminate/kill app by bundle ID"""
        try:
            payload = {"bundleId": bundle_id}
            response = requests.post(
                f"{self.wda_url}/session/{self.session_id}/wda/apps/terminate",
                json=payload,
                timeout=10
            )
            if response.status_code == 200:
                result = response.json()
                if result.get("value"):
                    print(f"{Colors.GREEN}[✓]{Colors.NC} Terminated app: {bundle_id}")
                    return True
                else:
                    print(f"{Colors.YELLOW}[!]{Colors.NC} App not running: {bundle_id}")
                    return False
            return False
        except Exception as e:
            print(f"{Colors.RED}[✗]{Colors.NC} Terminate failed: {e}")
            return False

    def get_app_state(self, bundle_id: str) -> int:
        """Get app state (0=not running, 1=not running, 2=running background, 3=running suspended, 4=running foreground)"""
        try:
            payload = {"bundleId": bundle_id}
            response = requests.post(
                f"{self.wda_url}/session/{self.session_id}/wda/apps/state",
                json=payload,
                timeout=5
            )
            if response.status_code == 200:
                return response.json().get("value", 0)
            return 0
        except Exception as e:
            return 0

    def kill_all_apps(self) -> bool:
        """Kill all background apps"""
        try:
            # Common iOS app bundle IDs to terminate
            common_apps = {
                "Settings": "com.apple.Preferences",
                "Safari": "com.apple.mobilesafari",
                "Photos": "com.apple.mobileslideshow",
                "Camera": "com.apple.camera",
                "Mail": "com.apple.mobilemail",
                "Messages": "com.apple.MobileSMS",
                "Calendar": "com.apple.mobilecal",
                "Maps": "com.apple.Maps",
                "Music": "com.apple.Music",
                "Notes": "com.apple.mobilenotes",
                "Reminders": "com.apple.reminders",
                "Contacts": "com.apple.MobileAddressBook",
                "Weather": "com.apple.weather",
                "Clock": "com.apple.mobiletimer",
                "Phone": "com.apple.mobilephone",
                "FaceTime": "com.apple.facetime",
                "Files": "com.apple.DocumentsApp",
                "App Store": "com.apple.AppStore",
                "Health": "com.apple.Health",
                "Wallet": "com.apple.Passbook",
            }

            print(f"\n{Colors.CYAN}Terminating background apps...{Colors.NC}")
            killed_count = 0

            for app_name, bundle_id in common_apps.items():
                state = self.get_app_state(bundle_id)
                if state > 1:  # App is running (background, suspended, or foreground)
                    if self.terminate_app(bundle_id):
                        killed_count += 1

            if killed_count > 0:
                print(f"\n{Colors.GREEN}[✓]{Colors.NC} Terminated {killed_count} app(s)")
            else:
                print(f"\n{Colors.YELLOW}[!]{Colors.NC} No background apps to terminate")

            # Press home to go to home screen
            self.press_home()
            return True

        except Exception as e:
            print(f"{Colors.RED}[✗]{Colors.NC} Kill all failed: {e}")
            return False

    def kill_app_by_name(self, app_name: str) -> bool:
        """Kill app by common name (e.g., 'settings', 'safari')"""
        # Map common app names to bundle IDs
        app_map = {
            "settings": "com.apple.Preferences",
            "safari": "com.apple.mobilesafari",
            "photos": "com.apple.mobileslideshow",
            "camera": "com.apple.camera",
            "mail": "com.apple.mobilemail",
            "messages": "com.apple.MobileSMS",
            "calendar": "com.apple.mobilecal",
            "maps": "com.apple.Maps",
            "music": "com.apple.Music",
            "notes": "com.apple.mobilenotes",
            "reminders": "com.apple.reminders",
            "contacts": "com.apple.MobileAddressBook",
            "weather": "com.apple.weather",
            "clock": "com.apple.mobiletimer",
            "phone": "com.apple.mobilephone",
            "facetime": "com.apple.facetime",
            "files": "com.apple.DocumentsApp",
            "appstore": "com.apple.AppStore",
            "health": "com.apple.Health",
            "wallet": "com.apple.Passbook",
        }

        app_name_lower = app_name.lower().strip()
        bundle_id = app_map.get(app_name_lower)

        if bundle_id:
            return self.terminate_app(bundle_id)
        else:
            # Try as bundle ID directly
            if "." in app_name:  # Looks like a bundle ID
                return self.terminate_app(app_name)
            else:
                print(f"{Colors.RED}[✗]{Colors.NC} Unknown app: {app_name}")
                print(f"{Colors.YELLOW}Tip:{Colors.NC} Use 'kill settings', 'kill safari', or 'kill com.apple.bundleid'")
                return False

    def screenshot(self, filename: str = None) -> bool:
        """Take screenshot"""
        try:
            if filename is None:
                filename = f"screenshot_{int(time.time())}.png"

            response = requests.get(
                f"{self.wda_url}/session/{self.session_id}/screenshot",
                timeout=10
            )

            if response.status_code == 200:
                import base64
                data = response.json()
                img_data = data.get("value", "")

                with open(filename, "wb") as f:
                    f.write(base64.b64decode(img_data))

                print(f"{Colors.GREEN}[✓]{Colors.NC} Screenshot saved: {filename}")
                return True
            return False
        except Exception as e:
            print(f"{Colors.RED}[✗]{Colors.NC} Screenshot failed: {e}")
            return False

    def dump_ui(self, save_file: str = None) -> bool:
        """Get UI hierarchy"""
        try:
            response = requests.get(
                f"{self.wda_url}/session/{self.session_id}/source",
                timeout=15
            )

            if response.status_code == 200:
                data = response.json()
                xml_source = data.get("value", "")

                if save_file:
                    with open(save_file, "w") as f:
                        f.write(xml_source)
                    print(f"{Colors.GREEN}[✓]{Colors.NC} UI hierarchy saved: {save_file}")
                else:
                    # Parse and show summary
                    import xml.etree.ElementTree as ET
                    root = ET.fromstring(xml_source)
                    elements = len(list(root.iter()))
                    print(f"{Colors.GREEN}[✓]{Colors.NC} UI hierarchy loaded ({elements} elements)")
                    print(f"\nSave with: dump-ui <filename.xml>")

                return True
            return False
        except Exception as e:
            print(f"{Colors.RED}[✗]{Colors.NC} UI dump failed: {e}")
            return False

    def find_elements(self, search_text: str) -> bool:
        """Find elements by text/name and show coordinates"""
        try:
            import xml.etree.ElementTree as ET

            print(f"{Colors.BLUE}[*]{Colors.NC} Searching for '{search_text}'...")

            # Get UI source
            response = requests.get(
                f"{self.wda_url}/session/{self.session_id}/source",
                timeout=15
            )

            if response.status_code != 200:
                print(f"{Colors.RED}[✗]{Colors.NC} Failed to get UI hierarchy")
                return False

            xml_source = response.json().get("value", "")
            root = ET.fromstring(xml_source)

            matches = []
            search_lower = search_text.lower()

            # Search through all elements
            for elem in root.iter():
                name = elem.get('name', '')
                label = elem.get('label', '')
                value = elem.get('value', '')
                elem_type = elem.get('type', '').split('.')[-1]

                # Check if search text matches
                text_content = f"{name} {label} {value}".lower()
                if search_lower in text_content:
                    x = elem.get('x')
                    y = elem.get('y')
                    width = elem.get('width')
                    height = elem.get('height')

                    if x and y and width and height:
                        x, y, width, height = int(x), int(y), int(width), int(height)
                        center_x = x + (width // 2)
                        center_y = y + (height // 2)

                        matches.append({
                            'type': elem_type,
                            'name': name,
                            'label': label,
                            'value': value,
                            'x': x,
                            'y': y,
                            'width': width,
                            'height': height,
                            'center_x': center_x,
                            'center_y': center_y
                        })

            if matches:
                print(f"{Colors.GREEN}[✓]{Colors.NC} Found {len(matches)} match(es):\n")
                for i, match in enumerate(matches[:10], 1):  # Show first 10
                    text = match['name'] or match['label'] or match['value'] or '(no text)'
                    print(f"  [{i}] {Colors.CYAN}{match['type']}{Colors.NC}: '{text}'")
                    print(f"      Bounds: ({match['x']}, {match['y']}) {match['width']}x{match['height']}")
                    print(f"      {Colors.GREEN}✨ Tap at: ({match['center_x']}, {match['center_y']}){Colors.NC}")
                    print()

                if len(matches) > 10:
                    print(f"  ... and {len(matches) - 10} more matches")

                return True
            else:
                print(f"{Colors.YELLOW}[!]{Colors.NC} No elements found matching '{search_text}'")
                return False

        except Exception as e:
            print(f"{Colors.RED}[✗]{Colors.NC} Search failed: {e}")
            return False

    def is_element_visible(self, x: int, y: int, width: int, height: int) -> bool:
        """Check if element is visible in the scrollable content area"""
        # Element center point
        center_x = x + (width // 2)
        center_y = y + (height // 2)

        # Margins to exclude navigation bars and edges
        side_margin = 10  # Left/right margin
        top_margin = 150  # Exclude status bar + navigation bar
        bottom_margin = 150  # Exclude bottom navigation/tab bar

        # Check if center is in the scrollable content area (not in nav bars)
        visible = (side_margin < center_x < self.screen_width - side_margin and
                  top_margin < center_y < self.screen_height - bottom_margin)

        return visible

    def get_ui_snapshot(self):
        """Get current UI hierarchy snapshot"""
        try:
            import xml.etree.ElementTree as ET

            response = requests.get(
                f"{self.wda_url}/session/{self.session_id}/source",
                timeout=15
            )

            if response.status_code != 200:
                return None

            xml_source = response.json().get("value", "")
            return ET.fromstring(xml_source)
        except Exception:
            return None

    def find_element_in_hierarchy(self, root, element_name: str):
        """Find element in UI hierarchy and return its info"""
        search_lower = element_name.lower()
        matches = []

        for elem in root.iter():
            name = elem.get('name', '')
            label = elem.get('label', '')
            value = elem.get('value', '')

            # Check if search text matches
            if (search_lower in name.lower() or
                search_lower in label.lower() or
                search_lower in value.lower()):

                x = elem.get('x')
                y = elem.get('y')
                width = elem.get('width')
                height = elem.get('height')

                if x and y and width and height:
                    x, y, width, height = int(x), int(y), int(width), int(height)
                    elem_type = elem.get('type', '').split('.')[-1]

                    matches.append({
                        'name': name,
                        'label': label,
                        'value': value,
                        'type': elem_type,
                        'x': x,
                        'y': y,
                        'width': width,
                        'height': height,
                        'center_x': x + (width // 2),
                        'center_y': y + (height // 2),
                        'visible': self.is_element_visible(x, y, width, height)
                    })

        return matches

    def tap_element(self, element_name: str, max_scrolls: int = 10) -> bool:
        """Find element by name and tap it (with auto-scrolling if needed)"""
        try:
            import xml.etree.ElementTree as ET

            print(f"{Colors.BLUE}[*]{Colors.NC} Looking for element: '{element_name}'...")

            scroll_count = 0
            last_element_count = -1

            while scroll_count <= max_scrolls:
                # Get current UI hierarchy
                root = self.get_ui_snapshot()
                if root is None:
                    print(f"{Colors.RED}[✗]{Colors.NC} Failed to get UI hierarchy")
                    return False

                # Find all matching elements
                matches = self.find_element_in_hierarchy(root, element_name)

                if matches:
                    # Show all matches found (for debugging)
                    if scroll_count == 0 and len(matches) > 1:
                        print(f"{Colors.CYAN}[i]{Colors.NC} Found {len(matches)} match(es):")
                        for i, m in enumerate(matches[:5], 1):  # Show first 5
                            elem_text = m['name'] or m['label'] or m['value'] or '(no text)'
                            vis_status = f"{Colors.GREEN}VISIBLE{Colors.NC}" if m['visible'] else f"{Colors.YELLOW}NOT VISIBLE{Colors.NC}"
                            print(f"    [{i}] {m['type']}: '{elem_text}' at ({m['center_x']}, {m['center_y']}) - {vis_status}")
                        if len(matches) > 5:
                            print(f"    ... and {len(matches) - 5} more")
                        print()

                    # First, try to find a visible match
                    visible_matches = [m for m in matches if m['visible']]

                    if visible_matches:
                        # Found visible element - tap it!
                        match = visible_matches[0]
                        elem_text = match['name'] or match['label'] or match['value']
                        print(f"{Colors.GREEN}[✓]{Colors.NC} Found visible: {match['type']} '{elem_text}'")
                        print(f"    Location: ({match['center_x']}, {match['center_y']}) in scrollable area")
                        print(f"    Tapping...")
                        return self.tap(match['center_x'], match['center_y'])

                    else:
                        # Element exists but not visible - need to scroll
                        if scroll_count == 0:
                            # Show where the non-visible elements are
                            print(f"{Colors.YELLOW}[!]{Colors.NC} Found {len(matches)} match(es) but none in scrollable area:")
                            for i, m in enumerate(matches[:3], 1):
                                elem_text = m['name'] or m['label'] or m['value'] or '(no text)'
                                print(f"    [{i}] at ({m['center_x']}, {m['center_y']}) - outside scrollable area")
                            print(f"{Colors.YELLOW}[!]{Colors.NC} Scrolling to find visible match...")

                        # Check if we found any new elements (to detect end of scroll)
                        total_elements = len(list(root.iter()))
                        if total_elements == last_element_count:
                            # No new elements after scroll - we've reached the end
                            print(f"{Colors.YELLOW}[!]{Colors.NC} Reached end of scrollable area")
                            print(f"{Colors.YELLOW}[!]{Colors.NC} Element '{element_name}' exists but couldn't be brought into view")
                            return False

                        last_element_count = total_elements

                        # Scroll down
                        print(f"{Colors.BLUE}[*]{Colors.NC} Scrolling down... (attempt {scroll_count + 1}/{max_scrolls})")
                        mid_x = self.screen_width // 2
                        swipe_success = self.swipe(mid_x, self.screen_height - 200, mid_x, 200, duration=0.3)

                        if not swipe_success:
                            print(f"{Colors.YELLOW}[!]{Colors.NC} Swipe failed, retrying after delay...")
                            time.sleep(2)  # Wait longer before retry
                            swipe_success = self.swipe(mid_x, self.screen_height - 200, mid_x, 200, duration=0.3)

                            if not swipe_success:
                                print(f"{Colors.RED}[✗]{Colors.NC} Scroll failed, cannot continue")
                                return False

                        time.sleep(0.5)  # Wait for scroll animation
                        scroll_count += 1
                        continue

                else:
                    # Element not found in hierarchy
                    if scroll_count == 0:
                        print(f"{Colors.YELLOW}[!]{Colors.NC} Element not found on current screen, scrolling to search...")

                    # Check for end of scroll
                    total_elements = len(list(root.iter()))
                    if total_elements == last_element_count:
                        print(f"{Colors.YELLOW}[!]{Colors.NC} Reached end - element '{element_name}' not found")
                        return False

                    last_element_count = total_elements

                    # Scroll down to see more elements
                    print(f"{Colors.BLUE}[*]{Colors.NC} Scrolling down... (attempt {scroll_count + 1}/{max_scrolls})")
                    mid_x = self.screen_width // 2
                    swipe_success = self.swipe(mid_x, self.screen_height - 200, mid_x, 200, duration=0.3)

                    if not swipe_success:
                        print(f"{Colors.YELLOW}[!]{Colors.NC} Swipe failed, retrying after delay...")
                        time.sleep(2)  # Wait longer before retry
                        swipe_success = self.swipe(mid_x, self.screen_height - 200, mid_x, 200, duration=0.3)

                        if not swipe_success:
                            print(f"{Colors.RED}[✗]{Colors.NC} Scroll failed, cannot continue")
                            return False

                    time.sleep(0.5)
                    scroll_count += 1

            print(f"{Colors.RED}[✗]{Colors.NC} Element '{element_name}' not found after {max_scrolls} scroll attempts")
            return False

        except Exception as e:
            print(f"{Colors.RED}[✗]{Colors.NC} Tap element failed: {e}")
            return False

    def list_elements(self, limit: int = 20) -> bool:
        """List all tappable elements on screen"""
        try:
            import xml.etree.ElementTree as ET

            print(f"{Colors.BLUE}[*]{Colors.NC} Getting all elements on screen...")

            response = requests.get(
                f"{self.wda_url}/session/{self.session_id}/source",
                timeout=15
            )

            if response.status_code != 200:
                print(f"{Colors.RED}[✗]{Colors.NC} Failed to get UI hierarchy")
                return False

            xml_source = response.json().get("value", "")
            root = ET.fromstring(xml_source)

            elements = []

            for elem in root.iter():
                name = elem.get('name', '')
                label = elem.get('label', '')
                elem_type = elem.get('type', '').split('.')[-1]

                if name or label:  # Only show elements with text
                    x = elem.get('x')
                    y = elem.get('y')
                    width = elem.get('width')
                    height = elem.get('height')

                    if x and y and width and height:
                        x, y, width, height = int(x), int(y), int(width), int(height)
                        center_x = x + (width // 2)
                        center_y = y + (height // 2)

                        elements.append({
                            'type': elem_type,
                            'name': name,
                            'label': label,
                            'center_x': center_x,
                            'center_y': center_y
                        })

            if elements:
                print(f"{Colors.GREEN}[✓]{Colors.NC} Found {len(elements)} tappable element(s):\n")

                for i, elem in enumerate(elements[:limit], 1):
                    text = elem['name'] or elem['label']
                    print(f"  [{i:2}] {Colors.CYAN}{elem['type']:20}{Colors.NC} '{text[:40]}'")
                    print(f"       {Colors.GREEN}→ tap {elem['center_x']} {elem['center_y']}{Colors.NC}")

                if len(elements) > limit:
                    print(f"\n  ... and {len(elements) - limit} more elements")
                    print(f"  Use: list-elements {len(elements)} to see all")

                return True
            else:
                print(f"{Colors.YELLOW}[!]{Colors.NC} No tappable elements found")
                return False

        except Exception as e:
            print(f"{Colors.RED}[✗]{Colors.NC} List failed: {e}")
            return False

    def device_info(self) -> bool:
        """Show device info"""
        print(f"\n{Colors.CYAN}Device Information:{Colors.NC}")
        print(f"  Name:         DHVT's iPhone")
        print(f"  Model:        iPhone 16 Pro")
        print(f"  iOS Version:  18.6")
        print(f"  UDID:         {self.device_udid}")
        print(f"  Screen:       {self.screen_width}x{self.screen_height}")
        print(f"  WDA URL:      {self.wda_url}")
        print(f"  Session:      {self.session_id}")
        if self.bundle_id:
            print(f"  Current App:  {self.bundle_id}")
        print()
        return True

    def show_help(self):
        """Show help"""
        help_text = f"""
{Colors.CYAN}═══════════════════════════════════════════════════════════
                    Available Commands
═══════════════════════════════════════════════════════════{Colors.NC}

{Colors.BOLD}🔍 Find Elements:{Colors.NC}
  {Colors.GREEN}find <text>{Colors.NC}                  Search for elements & show coordinates
  {Colors.GREEN}tap-element <name>{Colors.NC}           Find element and tap (auto-scrolls if needed)
  {Colors.GREEN}list-elements [limit]{Colors.NC}        Show all tappable elements

{Colors.BOLD}📍 Touch & Gestures:{Colors.NC}
  {Colors.GREEN}tap <x> <y>{Colors.NC}                  Tap at coordinates
  {Colors.GREEN}swipe <x1> <y1> <x2> <y2>{Colors.NC}    Swipe gesture
  {Colors.GREEN}swipe-up{Colors.NC}                     Quick swipe up
  {Colors.GREEN}swipe-down{Colors.NC}                   Quick swipe down
  {Colors.GREEN}swipe-left{Colors.NC}                   Quick swipe left
  {Colors.GREEN}swipe-right{Colors.NC}                  Quick swipe right

{Colors.BOLD}⌨️  Text Input & Keys:{Colors.NC}
  {Colors.GREEN}type <text>{Colors.NC}                  Type text
  {Colors.GREEN}press <key>{Colors.NC}                  Press keyboard key (enter, delete, space, etc.)
  {Colors.GREEN}hide-keyboard{Colors.NC}                Hide/dismiss keyboard
  {Colors.GREEN}clear{Colors.NC}                        Clear text field

{Colors.BOLD}🔘 Hardware Buttons:{Colors.NC}
  {Colors.GREEN}home{Colors.NC}                         Press home button
  {Colors.GREEN}volume-up{Colors.NC}                    Volume up
  {Colors.GREEN}volume-down{Colors.NC}                  Volume down

{Colors.BOLD}📱 App Control:{Colors.NC}
  {Colors.GREEN}launch <bundle-id>{Colors.NC}           Launch app
  {Colors.GREEN}kill{Colors.NC}                         Kill all background apps
  {Colors.GREEN}kill <app-name>{Colors.NC}              Kill specific app (e.g., kill settings)
  {Colors.GREEN}settings{Colors.NC}                     Open Settings app
  {Colors.GREEN}safari{Colors.NC}                       Open Safari

{Colors.BOLD}📸 Capture:{Colors.NC}
  {Colors.GREEN}screenshot [file]{Colors.NC}            Take screenshot
  {Colors.GREEN}dump-ui [file]{Colors.NC}               Get UI hierarchy (XML)

{Colors.BOLD}ℹ️  Information:{Colors.NC}
  {Colors.GREEN}info{Colors.NC}                         Show device info
  {Colors.GREEN}screen{Colors.NC}                       Show screen size
  {Colors.GREEN}help{Colors.NC}                         Show this help

{Colors.BOLD}🛠️  Utilities:{Colors.NC}
  {Colors.GREEN}wait <seconds>{Colors.NC}               Wait/sleep
  {Colors.GREEN}clear-screen{Colors.NC}                 Clear terminal
  {Colors.GREEN}exit{Colors.NC} or {Colors.GREEN}quit{Colors.NC}               Exit shell

{Colors.CYAN}═══════════════════════════════════════════════════════════{Colors.NC}

{Colors.YELLOW}Examples:{Colors.NC}
  {Colors.CYAN}ios>{Colors.NC} find "Wi-Fi"                    # Find WiFi and show coordinates
  {Colors.CYAN}ios>{Colors.NC} tap-element "Wi-Fi"             # Find and tap WiFi
  {Colors.CYAN}ios>{Colors.NC} list-elements                   # Show all elements
  {Colors.CYAN}ios>{Colors.NC} tap 200 400                     # Tap at coordinates
  {Colors.CYAN}ios>{Colors.NC} type "Hello iPhone!"            # Type text
  {Colors.CYAN}ios>{Colors.NC} press enter                     # Press Enter key
  {Colors.CYAN}ios>{Colors.NC} press delete                    # Press Delete key
  {Colors.CYAN}ios>{Colors.NC} screenshot myscreen.png         # Take screenshot
  {Colors.CYAN}ios>{Colors.NC} launch com.apple.mobilesafari
  {Colors.CYAN}ios>{Colors.NC} settings
  {Colors.CYAN}ios>{Colors.NC} kill                            # Kill all background apps
  {Colors.CYAN}ios>{Colors.NC} kill settings                   # Kill Settings app

{Colors.CYAN}═══════════════════════════════════════════════════════════{Colors.NC}

{Colors.YELLOW}Documentation:{Colors.NC}
  INSTALL.md            Complete installation & usage guide
  ARCHITECTURE.md       System architecture & design
  docs/quickstart.md    Command quick reference
  examples/             Working Python examples

{Colors.YELLOW}Launcher:{Colors.NC}
  ./ios                 Launch this shell (recommended)
  python3 ios_shell.py  Direct launch (alternative)
"""
        print(help_text)

    def process_command(self, cmd_line: str) -> bool:
        """Process a command"""
        parts = cmd_line.strip().split()
        if not parts:
            return True

        cmd = parts[0].lower()
        args = parts[1:]

        # Find elements
        if cmd == "find":
            if args:
                search_text = " ".join(args)
                return self.find_elements(search_text)
            else:
                print(f"{Colors.YELLOW}Usage:{Colors.NC} find <text>")

        # Tap element by name
        elif cmd == "tap-element" or cmd == "tap-elem":
            if args:
                element_name = " ".join(args)
                return self.tap_element(element_name)
            else:
                print(f"{Colors.YELLOW}Usage:{Colors.NC} tap-element <name>")

        # List elements
        elif cmd == "list-elements" or cmd == "list":
            limit = int(args[0]) if args else 20
            return self.list_elements(limit)

        # Tap at coordinates
        elif cmd == "tap":
            if len(args) >= 2:
                try:
                    x, y = int(args[0]), int(args[1])
                    return self.tap(x, y)
                except ValueError:
                    print(f"{Colors.RED}[✗]{Colors.NC} Invalid coordinates. Usage: tap <x> <y>")
            else:
                print(f"{Colors.YELLOW}Usage:{Colors.NC} tap <x> <y>")

        # Type
        elif cmd == "type":
            if args:
                text = " ".join(args)
                return self.type_text(text)
            else:
                print(f"{Colors.YELLOW}Usage:{Colors.NC} type <text>")

        # Press key
        elif cmd == "press" or cmd == "key":
            if args:
                key_name = args[0]
                return self.press_key(key_name)
            else:
                print(f"{Colors.YELLOW}Usage:{Colors.NC} press <key>")
                print(f"{Colors.YELLOW}Keys:{Colors.NC} enter, delete, space, tab, search, go, done, next, send")

        # Hide keyboard
        elif cmd == "hide-keyboard" or cmd == "dismiss-keyboard":
            return self.hide_keyboard()

        # Swipe
        elif cmd == "swipe":
            if len(args) >= 4:
                try:
                    x1, y1, x2, y2 = int(args[0]), int(args[1]), int(args[2]), int(args[3])
                    return self.swipe(x1, y1, x2, y2)
                except ValueError:
                    print(f"{Colors.RED}[✗]{Colors.NC} Invalid coordinates. Usage: swipe <x1> <y1> <x2> <y2>")
            else:
                print(f"{Colors.YELLOW}Usage:{Colors.NC} swipe <x1> <y1> <x2> <y2>")

        # Quick swipes
        elif cmd == "swipe-up":
            mid_x = self.screen_width // 2
            return self.swipe(mid_x, self.screen_height - 100, mid_x, 100)
        elif cmd == "swipe-down":
            mid_x = self.screen_width // 2
            return self.swipe(mid_x, 100, mid_x, self.screen_height - 100)
        elif cmd == "swipe-left":
            mid_y = self.screen_height // 2
            return self.swipe(self.screen_width - 50, mid_y, 50, mid_y)
        elif cmd == "swipe-right":
            mid_y = self.screen_height // 2
            return self.swipe(50, mid_y, self.screen_width - 50, mid_y)

        # Hardware buttons
        elif cmd in ["home", "volume-up", "volume-down", "volumeup", "volumedown"]:
            button_name = cmd.replace("-", "")
            return self.press_button(button_name)

        # Launch app
        elif cmd == "launch":
            if args:
                return self.launch_app(args[0])
            else:
                print(f"{Colors.YELLOW}Usage:{Colors.NC} launch <bundle-id>")

        # Kill/terminate apps
        elif cmd == "kill" or cmd == "terminate":
            if args:
                app_name = " ".join(args)
                return self.kill_app_by_name(app_name)
            else:
                # Kill all background apps
                return self.kill_all_apps()

        # Quick apps
        elif cmd == "settings":
            return self.launch_app("com.apple.Preferences")
        elif cmd == "safari":
            return self.launch_app("com.apple.mobilesafari")

        # Screenshot
        elif cmd == "screenshot":
            filename = args[0] if args else None
            return self.screenshot(filename)

        # UI dump
        elif cmd == "dump-ui" or cmd == "dump":
            filename = args[0] if args else None
            return self.dump_ui(filename)

        # Info
        elif cmd == "info":
            return self.device_info()

        elif cmd == "screen":
            print(f"\n{Colors.CYAN}Screen Size:{Colors.NC} {self.screen_width} x {self.screen_height}\n")
            return True

        # Help
        elif cmd == "help" or cmd == "?":
            self.show_help()
            return True

        # Wait
        elif cmd == "wait" or cmd == "sleep":
            if args:
                try:
                    seconds = float(args[0])
                    time.sleep(seconds)
                    print(f"{Colors.GREEN}[✓]{Colors.NC} Waited {seconds}s")
                    return True
                except ValueError:
                    print(f"{Colors.RED}[✗]{Colors.NC} Invalid duration")
            else:
                print(f"{Colors.YELLOW}Usage:{Colors.NC} wait <seconds>")

        # Clear screen
        elif cmd == "clear-screen" or cmd == "cls":
            os.system('clear' if os.name != 'nt' else 'cls')
            return True

        # Exit
        elif cmd in ["exit", "quit", "q"]:
            self.running = False
            return True

        else:
            print(f"{Colors.RED}[✗]{Colors.NC} Unknown command: {cmd}")
            print(f"{Colors.YELLOW}Type 'help' for available commands{Colors.NC}")

        return True

    def run(self):
        """Run interactive shell"""
        self.print_banner()

        if not self.connect():
            return

        print(f"\n{Colors.GREEN}Ready! Start automating your iPhone!{Colors.NC}\n")

        while self.running:
            try:
                # Prompt
                prompt = f"{Colors.CYAN}ios>{Colors.NC} "
                cmd = input(prompt)

                if cmd.strip():
                    self.process_command(cmd)

            except KeyboardInterrupt:
                print(f"\n\n{Colors.YELLOW}Use 'exit' to quit{Colors.NC}")
                continue
            except EOFError:
                break

        print(f"\n{Colors.CYAN}Goodbye! 👋{Colors.NC}\n")


def main():
    """Main entry point"""
    shell = iOSShell()
    shell.run()


if __name__ == "__main__":
    main()
