#!/usr/bin/env python3
"""
Debug Tap Issues - Test and verify tapping works correctly
"""

import time
import requests
import json

WDA_URL = "http://localhost:8100"
session_id = None


def connect():
    """Connect to WDA"""
    global session_id
    print("🔌 Connecting to WebDriverAgent...")

    try:
        # Check status
        resp = requests.get(f"{WDA_URL}/status", timeout=5)
        print(f"✅ WDA Status: {resp.status_code}")

        # Create session
        payload = {"capabilities": {"alwaysMatch": {}}}
        resp = requests.post(f"{WDA_URL}/session", json=payload, timeout=10)

        if resp.status_code == 200:
            data = resp.json()
            session_id = data.get("sessionId") or data.get("value", {}).get("sessionId")
            print(f"✅ Session: {session_id}\n")
            return True
    except Exception as e:
        print(f"❌ Connection failed: {e}")
    return False


def get_screen_size():
    """Get screen size"""
    try:
        resp = requests.get(f"{WDA_URL}/session/{session_id}/window/size", timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            size = data.get("value", {})
            width = size.get("width", 0)
            height = size.get("height", 0)
            print(f"📱 Screen Size: {width} x {height}")
            return width, height
    except Exception as e:
        print(f"⚠️  Could not get screen size: {e}")
    return 0, 0


def test_tap(x, y, method="wda"):
    """Test tap at coordinates"""
    print(f"\n👆 Testing tap at ({x}, {y}) using {method} method...")

    try:
        if method == "wda":
            # Method 1: WDA tap endpoint
            payload = {"x": x, "y": y}
            resp = requests.post(
                f"{WDA_URL}/session/{session_id}/wda/tap/0",
                json=payload,
                timeout=5
            )
            print(f"   Response: {resp.status_code}")
            if resp.status_code == 200:
                print(f"   ✅ Tap command sent successfully")
                return True
            else:
                print(f"   ❌ Tap failed: {resp.text}")

        elif method == "actions":
            # Method 2: W3C Actions API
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
            resp = requests.post(
                f"{WDA_URL}/session/{session_id}/actions",
                json=payload,
                timeout=5
            )
            print(f"   Response: {resp.status_code}")
            if resp.status_code == 200:
                print(f"   ✅ Actions API tap sent successfully")
                return True
            else:
                print(f"   ❌ Actions API failed: {resp.text}")

        elif method == "element":
            # Method 3: Try to find element and tap it
            print(f"   Attempting to tap element at location...")
            # This would require finding the element first

    except Exception as e:
        print(f"   ❌ Error: {e}")

    return False


def launch_settings():
    """Launch Settings"""
    print("\n📱 Launching Settings app...")
    payload = {"bundleId": "com.apple.Preferences"}
    resp = requests.post(
        f"{WDA_URL}/session/{session_id}/wda/apps/launch",
        json=payload,
        timeout=10
    )
    if resp.status_code == 200:
        print("✅ Settings launched")
        time.sleep(2)
        return True
    print("❌ Failed to launch Settings")
    return False


def find_and_tap_element(name):
    """Find element by name and tap it"""
    print(f"\n🔍 Looking for element: '{name}'...")

    try:
        # Try accessibility id
        payload = {"using": "accessibility id", "value": name}
        resp = requests.post(
            f"{WDA_URL}/session/{session_id}/element",
            json=payload,
            timeout=5
        )

        if resp.status_code == 200:
            data = resp.json()
            element_id = data.get("value", {}).get("ELEMENT")

            if element_id:
                print(f"✅ Found element: {element_id}")

                # Get element location
                loc_resp = requests.get(
                    f"{WDA_URL}/session/{session_id}/element/{element_id}/location",
                    timeout=5
                )

                if loc_resp.status_code == 200:
                    loc = loc_resp.json().get("value", {})
                    print(f"   Location: {loc}")

                # Get element size
                size_resp = requests.get(
                    f"{WDA_URL}/session/{session_id}/element/{element_id}/size",
                    timeout=5
                )

                if size_resp.status_code == 200:
                    size = size_resp.json().get("value", {})
                    print(f"   Size: {size}")

                # Tap element
                print(f"\n👆 Tapping element...")
                tap_resp = requests.post(
                    f"{WDA_URL}/session/{session_id}/element/{element_id}/click",
                    timeout=5
                )

                if tap_resp.status_code == 200:
                    print(f"✅ Element tapped successfully!")
                    return True
                else:
                    print(f"❌ Tap failed: {tap_resp.text}")

        else:
            print(f"⚠️  Element not found by accessibility id")

    except Exception as e:
        print(f"❌ Error: {e}")

    return False


def main():
    """Main debug script"""
    print("\n" + "="*70)
    print("  🐛 Tap Debug Tool")
    print("="*70 + "\n")

    # Connect
    if not connect():
        return

    # Get screen size
    width, height = get_screen_size()

    # Launch Settings
    if not launch_settings():
        return

    print("\n" + "="*70)
    print("  Test 1: Simple Tap Tests")
    print("="*70)

    # Test simple taps
    test_coords = [
        (200, 200, "Top area"),
        (200, 400, "Middle area"),
        (int(width/2), int(height/2), "Screen center"),
    ]

    for x, y, desc in test_coords:
        print(f"\n📍 Testing: {desc}")
        test_tap(x, y, method="wda")
        time.sleep(1)

    print("\n" + "="*70)
    print("  Test 2: Find and Tap WiFi Element")
    print("="*70)

    # Try to find and tap WiFi element
    find_and_tap_element("Wi-Fi")

    print("\n" + "="*70)
    print("  Test 3: Alternative Tap Method")
    print("="*70)

    # Try actions API
    print("\nTrying W3C Actions API...")
    test_tap(200, 200, method="actions")

    print("\n" + "="*70)
    print("  Debug Complete")
    print("="*70 + "\n")

    print("📝 Troubleshooting Tips:")
    print("  1. Check if taps are registered on iPhone screen")
    print("  2. Try tapping with fingers to verify element is tappable")
    print("  3. Check if iPhone is unlocked")
    print("  4. Verify Settings app is in foreground")
    print("  5. Some elements need scrolling into view first")
    print()

    print("💡 What are the coordinates you're trying?")
    print("   Let's test them:")
    print()

    try:
        x_input = input("   Enter X coordinate: ")
        y_input = input("   Enter Y coordinate: ")

        x = int(x_input)
        y = int(y_input)

        print(f"\n👆 Testing your coordinates: ({x}, {y})")
        test_tap(x, y, method="wda")
        time.sleep(1)

        print("\n👆 Trying with Actions API...")
        test_tap(x, y, method="actions")

    except KeyboardInterrupt:
        print("\n\n⚠️  Cancelled")
    except Exception as e:
        print(f"\n❌ Error: {e}")

    print()


if __name__ == "__main__":
    main()
