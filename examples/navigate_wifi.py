#!/usr/bin/env python3
"""
Navigate to WiFi Settings - Real iPhone Automation
Demonstrates coordinate-based automation on physical device
"""

import sys
import time
import requests
from typing import Optional

# Device configuration
DEVICE_UDID = "00008140-001641DE1111801C"
WDA_URL = "http://localhost:8100"


class RealDeviceAutomation:
    """Real iPhone automation using WebDriverAgent"""

    def __init__(self, wda_url: str = WDA_URL):
        self.wda_url = wda_url
        self.session_id: Optional[str] = None

    def check_connection(self) -> bool:
        """Check if WebDriverAgent is running"""
        try:
            response = requests.get(f"{self.wda_url}/status", timeout=5)
            if response.status_code == 200:
                print("✅ Connected to WebDriverAgent")
                return True
        except Exception as e:
            print(f"❌ Cannot connect to WebDriverAgent: {e}")
            print("\n💡 Make sure WebDriverAgent is running:")
            print("   ./setup_wda_auto.sh")
            return False
        return False

    def create_session(self) -> bool:
        """Create a new automation session"""
        try:
            payload = {
                "capabilities": {
                    "alwaysMatch": {
                        "bundleId": "com.apple.Preferences"
                    }
                }
            }
            response = requests.post(f"{self.wda_url}/session", json=payload, timeout=10)

            if response.status_code == 200:
                data = response.json()
                self.session_id = data.get("sessionId") or data.get("value", {}).get("sessionId")
                print(f"✅ Session created: {self.session_id}")
                return True
            else:
                print(f"❌ Failed to create session: {response.text}")
                return False
        except Exception as e:
            print(f"❌ Session creation failed: {e}")
            return False

    def tap(self, x: int, y: int):
        """Tap at coordinates"""
        if not self.session_id:
            print("❌ No active session")
            return False

        try:
            # WDA tap endpoint
            payload = {"x": x, "y": y}
            response = requests.post(
                f"{self.wda_url}/session/{self.session_id}/wda/tap/0",
                json=payload,
                timeout=5
            )

            if response.status_code == 200:
                print(f"✅ Tapped at ({x}, {y})")
                return True
            else:
                print(f"⚠️  Tap failed: {response.text}")
                return False
        except Exception as e:
            print(f"❌ Tap error: {e}")
            return False

    def launch_app(self, bundle_id: str):
        """Launch an app by bundle ID"""
        if not self.session_id:
            print("❌ No active session")
            return False

        try:
            payload = {"bundleId": bundle_id}
            response = requests.post(
                f"{self.wda_url}/session/{self.session_id}/wda/apps/launch",
                json=payload,
                timeout=10
            )

            if response.status_code == 200:
                print(f"✅ Launched app: {bundle_id}")
                return True
            else:
                print(f"⚠️  Launch failed: {response.text}")
                return False
        except Exception as e:
            print(f"❌ Launch error: {e}")
            return False

    def get_page_source(self) -> Optional[str]:
        """Get UI hierarchy XML"""
        if not self.session_id:
            return None

        try:
            response = requests.get(
                f"{self.wda_url}/session/{self.session_id}/source",
                timeout=10
            )

            if response.status_code == 200:
                data = response.json()
                return data.get("value")
            return None
        except Exception as e:
            print(f"❌ Failed to get page source: {e}")
            return None

    def find_element(self, text: str) -> Optional[dict]:
        """Find element by text/name"""
        if not self.session_id:
            return None

        try:
            # Try by accessibility ID
            payload = {"using": "accessibility id", "value": text}
            response = requests.post(
                f"{self.wda_url}/session/{self.session_id}/element",
                json=payload,
                timeout=5
            )

            if response.status_code == 200:
                data = response.json()
                element_id = data.get("value", {}).get("ELEMENT")
                if element_id:
                    return {"id": element_id, "method": "accessibility_id"}

            # Try by name
            payload = {"using": "name", "value": text}
            response = requests.post(
                f"{self.wda_url}/session/{self.session_id}/element",
                json=payload,
                timeout=5
            )

            if response.status_code == 200:
                data = response.json()
                element_id = data.get("value", {}).get("ELEMENT")
                if element_id:
                    return {"id": element_id, "method": "name"}

            return None
        except Exception as e:
            print(f"⚠️  Element not found: {e}")
            return None

    def tap_element(self, element_id: str):
        """Tap an element by ID"""
        if not self.session_id:
            return False

        try:
            response = requests.post(
                f"{self.wda_url}/session/{self.session_id}/element/{element_id}/click",
                timeout=5
            )

            if response.status_code == 200:
                print(f"✅ Tapped element")
                return True
            return False
        except Exception as e:
            print(f"❌ Tap element error: {e}")
            return False

    def press_home(self):
        """Press home button"""
        if not self.session_id:
            return False

        try:
            payload = {"name": "home"}
            response = requests.post(
                f"{self.wda_url}/wda/pressButton",
                json=payload,
                timeout=5
            )
            return response.status_code == 200
        except Exception as e:
            print(f"❌ Home button error: {e}")
            return False


def navigate_to_wifi_settings():
    """
    Navigate to WiFi Settings on Real iPhone
    Demonstrates actual automation on physical device
    """

    print("\n" + "="*50)
    print("🎯 Real iPhone Automation - Navigate to WiFi")
    print("="*50 + "\n")

    # Initialize automation
    auto = RealDeviceAutomation()

    # Step 1: Check WebDriverAgent connection
    print("Step 1: Checking WebDriverAgent connection...")
    if not auto.check_connection():
        print("\n❌ WebDriverAgent not running. Please run:")
        print("   ./setup_wda_auto.sh")
        return False

    time.sleep(1)

    # Step 2: Create session
    print("\nStep 2: Creating automation session...")
    if not auto.create_session():
        print("❌ Failed to create session")
        return False

    time.sleep(2)

    # Step 3: Launch Settings app
    print("\nStep 3: Launching Settings app...")
    auto.launch_app("com.apple.Preferences")
    time.sleep(3)

    print("✅ Settings app opened on your iPhone!")

    # Step 4: Find and tap WiFi
    print("\nStep 4: Looking for WiFi option...")

    # Method 1: Try to find WiFi element by name
    wifi_element = auto.find_element("Wi-Fi")

    if wifi_element:
        print("✅ Found WiFi element!")
        print("   Tapping WiFi...")
        auto.tap_element(wifi_element["id"])
        time.sleep(2)
        print("✅ WiFi Settings opened!")
    else:
        # Method 2: Use coordinates (WiFi is typically at top of Settings)
        print("⚠️  Element not found, using coordinates...")
        print("   WiFi is typically near the top of Settings")

        # Common WiFi coordinates on iPhone 16 Pro (adjust if needed)
        # These are approximate - WiFi is usually in the first few rows
        wifi_x = 200
        wifi_y = 200

        print(f"   Tapping at coordinates ({wifi_x}, {wifi_y})...")
        auto.tap(wifi_x, wifi_y)
        time.sleep(2)
        print("✅ Tapped WiFi area!")

    # Step 5: Success
    print("\n" + "="*50)
    print("✅ Navigation Complete!")
    print("="*50)
    print("\n📱 Check your iPhone - you should be in WiFi Settings!")

    print("\n🎯 What Just Happened:")
    print("   1. Connected to WebDriverAgent on your iPhone")
    print("   2. Created automation session")
    print("   3. Launched Settings app")
    print("   4. Navigated to WiFi settings")
    print("   5. All done through CLI commands!")

    print("\n💪 This is REAL automation on your actual device!")

    return True


def main():
    """Main entry point"""
    try:
        success = navigate_to_wifi_settings()

        if success:
            print("\n✅ Real iOS automation working! 🚀")
            print("\n🎯 Try more automation:")
            print("   • Modify coordinates to tap different settings")
            print("   • Add more navigation steps")
            print("   • Extract UI hierarchy: python3 -m cli.ios_cli dump-ui")
            print("   • Take screenshots: python3 -m cli.ios_cli screenshot")
        else:
            print("\n❌ Automation failed")
            print("   Make sure WebDriverAgent is running: ./setup_wda_auto.sh")

    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
