#!/usr/bin/env python3
"""Quick tap test"""
import sys
import requests
import time

WDA_URL = "http://localhost:8100"

def test_tap(x, y):
    """Quick tap test"""
    print(f"\n🔍 Testing tap at ({x}, {y})...\n")

    try:
        # Get session
        status = requests.get(f"{WDA_URL}/status", timeout=5)
        if status.status_code != 200:
            print("❌ WDA not connected")
            return False

        # Create session
        payload = {"capabilities": {"alwaysMatch": {}}}
        resp = requests.post(f"{WDA_URL}/session", json=payload, timeout=10)

        if resp.status_code != 200:
            print("❌ Failed to create session")
            return False

        data = resp.json()
        session_id = data.get("sessionId") or data.get("value", {}).get("sessionId")
        print(f"✅ Connected (Session: {session_id[:8]}...)")

        # Launch Settings
        print("\n📱 Opening Settings...")
        launch_payload = {"bundleId": "com.apple.Preferences"}
        requests.post(f"{WDA_URL}/session/{session_id}/wda/apps/launch", json=launch_payload, timeout=10)
        time.sleep(2)
        print("✅ Settings opened")

        # Method 1: WDA tap
        print(f"\n👆 Method 1: WDA tap at ({x}, {y})...")
        tap_payload = {"x": x, "y": y}
        tap_resp = requests.post(f"{WDA_URL}/session/{session_id}/wda/tap/0", json=tap_payload, timeout=5)
        print(f"   Status: {tap_resp.status_code}")

        if tap_resp.status_code == 200:
            print("   ✅ Tap command executed")
        else:
            print(f"   ❌ Failed: {tap_resp.text[:200]}")

        time.sleep(1)

        # Method 2: Actions API
        print(f"\n👆 Method 2: Actions API at ({x}, {y})...")
        actions_payload = {
            "actions": [{
                "type": "pointer",
                "id": "finger1",
                "parameters": {"pointerType": "touch"},
                "actions": [
                    {"type": "pointerMove", "duration": 0, "x": x, "y": y},
                    {"type": "pointerDown", "button": 0},
                    {"type": "pause", "duration": 50},
                    {"type": "pointerUp", "button": 0}
                ]
            }]
        }
        actions_resp = requests.post(f"{WDA_URL}/session/{session_id}/actions", json=actions_payload, timeout=5)
        print(f"   Status: {actions_resp.status_code}")

        if actions_resp.status_code == 200:
            print("   ✅ Actions tap executed")
        else:
            print(f"   ❌ Failed: {actions_resp.text[:200]}")

        time.sleep(1)

        # Method 3: Element tap
        print(f"\n👆 Method 3: Find Wi-Fi element and tap...")
        find_payload = {"using": "name", "value": "Wi-Fi"}
        find_resp = requests.post(f"{WDA_URL}/session/{session_id}/element", json=find_payload, timeout=5)

        if find_resp.status_code == 200:
            elem_data = find_resp.json()
            element_id = elem_data.get("value", {}).get("ELEMENT")

            if element_id:
                print(f"   ✅ Found element: {element_id}")
                elem_tap_resp = requests.post(f"{WDA_URL}/session/{session_id}/element/{element_id}/click", timeout=5)

                if elem_tap_resp.status_code == 200:
                    print("   ✅ Element tap executed")
                else:
                    print(f"   ❌ Element tap failed: {elem_tap_resp.text[:200]}")
            else:
                print("   ⚠️  Element ID not found")
        else:
            print(f"   ⚠️  Element not found: {find_resp.text[:200]}")

        print("\n" + "="*60)
        print("  Did any of the taps work on your iPhone?")
        print("="*60)
        print()

        return True

    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    if len(sys.argv) >= 3:
        x = int(sys.argv[1])
        y = int(sys.argv[2])
    else:
        print("Usage: python3 quick_tap_test.py <x> <y>")
        print("\nExample: python3 quick_tap_test.py 201 168")
        print("\nUsing default WiFi coordinates (201, 168)...")
        x, y = 201, 168

    test_tap(x, y)
