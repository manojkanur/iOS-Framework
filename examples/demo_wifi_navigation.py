#!/usr/bin/env python3
"""
Demo: Navigate to WiFi Settings and Find Coordinates
Complete example showing how to navigate and find elements
"""

import time
import requests
import xml.etree.ElementTree as ET

WDA_URL = "http://localhost:8100"
session_id = None


def connect():
    """Connect to WDA"""
    global session_id
    print("🔌 Connecting to WebDriverAgent...")

    payload = {"capabilities": {"alwaysMatch": {}}}
    resp = requests.post(f"{WDA_URL}/session", json=payload, timeout=10)

    if resp.status_code == 200:
        data = resp.json()
        session_id = data.get("sessionId") or data.get("value", {}).get("sessionId")
        print(f"✅ Connected! Session: {session_id}\n")
        return True
    return False


def launch_settings():
    """Launch Settings app"""
    print("📱 Launching Settings app...")
    payload = {"bundleId": "com.apple.Preferences"}
    resp = requests.post(
        f"{WDA_URL}/session/{session_id}/wda/apps/launch",
        json=payload,
        timeout=10
    )
    if resp.status_code == 200:
        print("✅ Settings opened!\n")
        time.sleep(2)
        return True
    return False


def tap(x, y):
    """Tap at coordinates"""
    payload = {"x": x, "y": y}
    resp = requests.post(
        f"{WDA_URL}/session/{session_id}/wda/tap/0",
        json=payload,
        timeout=5
    )
    return resp.status_code == 200


def get_ui_hierarchy():
    """Get UI hierarchy"""
    print("📥 Getting UI hierarchy...")
    resp = requests.get(
        f"{WDA_URL}/session/{session_id}/source",
        timeout=15
    )
    if resp.status_code == 200:
        data = resp.json()
        return data.get("value", "")
    return ""


def find_wifi_element(xml_source):
    """Find WiFi element in UI hierarchy"""
    print("🔍 Searching for Wi-Fi element...")

    try:
        root = ET.fromstring(xml_source)

        # Search for Wi-Fi element
        for elem in root.iter():
            name = elem.get('name', '').lower()
            label = elem.get('label', '').lower()
            value = elem.get('value', '').lower()

            # Look for WiFi
            if 'wi-fi' in name or 'wifi' in name or 'wi-fi' in label:
                x = int(elem.get('x', 0))
                y = int(elem.get('y', 0))
                width = int(elem.get('width', 0))
                height = int(elem.get('height', 0))

                center_x = x + (width // 2)
                center_y = y + (height // 2)

                elem_type = elem.get('type', '').split('.')[-1]

                print(f"\n✨ Found Wi-Fi Element!")
                print(f"   Type:     {elem_type}")
                print(f"   Name:     {elem.get('name', '')}")
                print(f"   Label:    {elem.get('label', '')}")
                print(f"   Bounds:   ({x}, {y}) - {width}x{height}")
                print(f"   🎯 Center: ({center_x}, {center_y})")

                return {'x': center_x, 'y': center_y}

        print("⚠️  Wi-Fi element not found in hierarchy")
        return None

    except Exception as e:
        print(f"❌ Error parsing XML: {e}")
        return None


def show_top_elements(xml_source):
    """Show top-level elements (for navigation)"""
    print("\n📋 Top-level elements in Settings:\n")

    try:
        root = ET.fromstring(xml_source)

        count = 0
        for elem in root.iter():
            name = elem.get('name', '')
            label = elem.get('label', '')

            if name and name.strip():
                x = elem.get('x')
                y = elem.get('y')
                width = elem.get('width')
                height = elem.get('height')

                if x and y and width and height:
                    x, y, width, height = int(x), int(y), int(width), int(height)
                    center_x = x + (width // 2)
                    center_y = y + (height // 2)

                    elem_type = elem.get('type', '').split('.')[-1]

                    print(f"  [{count+1}] {name[:40]:40} → Tap at ({center_x:3}, {center_y:3})")
                    count += 1

                    if count >= 15:  # Show first 15
                        break

        print()

    except Exception as e:
        print(f"❌ Error: {e}")


def main():
    """Main demo"""
    print("\n" + "="*70)
    print("  📱 Demo: Navigate to WiFi & Find Coordinates")
    print("="*70 + "\n")

    # Step 1: Connect
    if not connect():
        print("❌ Failed to connect to WebDriverAgent")
        print("💡 Make sure it's running: ./run_wda.sh")
        return

    # Step 2: Launch Settings
    if not launch_settings():
        print("❌ Failed to launch Settings")
        return

    # Step 3: Get UI hierarchy
    xml_source = get_ui_hierarchy()

    if not xml_source:
        print("❌ Failed to get UI hierarchy")
        return

    # Save to file
    with open('settings_ui.xml', 'w') as f:
        f.write(xml_source)
    print("💾 UI hierarchy saved to: settings_ui.xml\n")

    # Step 4: Show top elements
    show_top_elements(xml_source)

    # Step 5: Find WiFi
    wifi_coords = find_wifi_element(xml_source)

    if wifi_coords:
        print("\n" + "="*70)
        print("  🎯 Ready to Tap WiFi!")
        print("="*70 + "\n")

        response = input("Tap WiFi now? (y/n): ")

        if response.lower() == 'y':
            print(f"\n👆 Tapping at ({wifi_coords['x']}, {wifi_coords['y']})...")

            if tap(wifi_coords['x'], wifi_coords['y']):
                print("✅ Tapped! Check your iPhone - WiFi settings should open!")
                time.sleep(2)

                # Get WiFi page hierarchy
                print("\n📥 Getting WiFi page UI hierarchy...")
                wifi_xml = get_ui_hierarchy()

                with open('wifi_page_ui.xml', 'w') as f:
                    f.write(wifi_xml)
                print("💾 WiFi page UI saved to: wifi_page_ui.xml\n")

            else:
                print("❌ Tap failed")

    print("\n" + "="*70)
    print("  ✅ Demo Complete!")
    print("="*70 + "\n")

    print("📚 What you learned:")
    print("  1. Connect to WebDriverAgent")
    print("  2. Launch an app (Settings)")
    print("  3. Get UI hierarchy (XML)")
    print("  4. Parse XML to find elements")
    print("  5. Extract coordinates (center X, Y)")
    print("  6. Tap at those coordinates")
    print()

    print("🔍 Find more elements:")
    print("  python3 find_coordinates.py --search 'Wi-Fi'")
    print("  python3 find_coordinates.py --search 'Bluetooth'")
    print("  python3 find_coordinates.py --all")
    print()


if __name__ == "__main__":
    main()
