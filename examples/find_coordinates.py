#!/usr/bin/env python3
"""
Find UI Element Coordinates
Parse UI hierarchy XML and find elements with coordinates
"""

import sys
import xml.etree.ElementTree as ET
from typing import List, Dict
import requests

# Device config
WDA_URL = "http://localhost:8100"


class CoordinateFinder:
    """Find coordinates of UI elements"""

    def __init__(self):
        self.session_id = None

    def connect(self) -> bool:
        """Connect to WDA and create session"""
        try:
            # Check connection
            response = requests.get(f"{WDA_URL}/status", timeout=5)
            if response.status_code != 200:
                print("❌ Cannot connect to WebDriverAgent")
                return False

            # Create session
            payload = {"capabilities": {"alwaysMatch": {}}}
            resp = requests.post(f"{WDA_URL}/session", json=payload, timeout=10)

            if resp.status_code == 200:
                data = resp.json()
                self.session_id = data.get("sessionId") or data.get("value", {}).get("sessionId")
                print(f"✅ Connected (Session: {self.session_id})")
                return True
            return False
        except Exception as e:
            print(f"❌ Connection failed: {e}")
            return False

    def get_ui_source(self) -> str:
        """Get UI hierarchy XML"""
        try:
            response = requests.get(
                f"{WDA_URL}/session/{self.session_id}/source",
                timeout=15
            )
            if response.status_code == 200:
                data = response.json()
                return data.get("value", "")
            return ""
        except Exception as e:
            print(f"❌ Failed to get UI source: {e}")
            return ""

    def parse_element(self, element: ET.Element, results: List[Dict], depth: int = 0):
        """Parse XML element recursively"""
        # Get element attributes
        elem_type = element.get('type', '')
        elem_name = element.get('name', '')
        elem_label = element.get('label', '')
        elem_value = element.get('value', '')

        # Get bounds
        x = element.get('x')
        y = element.get('y')
        width = element.get('width')
        height = element.get('height')

        if x and y and width and height:
            x, y, width, height = int(x), int(y), int(width), int(height)
            center_x = x + (width // 2)
            center_y = y + (height // 2)

            # Create element info
            elem_info = {
                'type': elem_type,
                'name': elem_name,
                'label': elem_label,
                'value': elem_value,
                'x': x,
                'y': y,
                'width': width,
                'height': height,
                'center_x': center_x,
                'center_y': center_y,
                'depth': depth
            }

            # Only add if it has useful text
            if elem_name or elem_label or elem_value:
                results.append(elem_info)

        # Process children
        for child in element:
            self.parse_element(child, results, depth + 1)

    def find_elements(self, xml_source: str) -> List[Dict]:
        """Parse XML and extract elements with coordinates"""
        try:
            root = ET.fromstring(xml_source)
            results = []
            self.parse_element(root, results)
            return results
        except Exception as e:
            print(f"❌ Failed to parse XML: {e}")
            return []

    def search_elements(self, elements: List[Dict], search_term: str) -> List[Dict]:
        """Search elements by name/label/value"""
        search_lower = search_term.lower()
        matches = []

        for elem in elements:
            text = f"{elem['name']} {elem['label']} {elem['value']}".lower()
            if search_lower in text:
                matches.append(elem)

        return matches

    def print_element(self, elem: Dict, show_all: bool = False):
        """Print element info"""
        indent = "  " * elem['depth']

        # Determine what text to show
        text = elem['name'] or elem['label'] or elem['value'] or '(no text)'

        if show_all or elem['name'] or elem['label']:
            print(f"{indent}📱 {elem['type']}: '{text}'")
            print(f"{indent}   Bounds: ({elem['x']}, {elem['y']}) - {elem['width']}x{elem['height']}")
            print(f"{indent}   ✨ TAP HERE: ({elem['center_x']}, {elem['center_y']})")
            print()


def main():
    """Main entry point"""
    import argparse

    parser = argparse.ArgumentParser(description='Find UI element coordinates')
    parser.add_argument('--search', '-s', help='Search for elements containing this text')
    parser.add_argument('--all', '-a', action='store_true', help='Show all elements')
    parser.add_argument('--save', help='Save UI hierarchy to XML file')
    args = parser.parse_args()

    print("\n🔍 iOS UI Coordinate Finder\n")

    # Connect
    finder = CoordinateFinder()
    if not finder.connect():
        print("\n💡 Make sure WebDriverAgent is running:")
        print("   ./run_wda.sh")
        return

    # Get UI source
    print("📥 Fetching UI hierarchy...")
    xml_source = finder.get_ui_source()

    if not xml_source:
        print("❌ Failed to get UI source")
        return

    # Save if requested
    if args.save:
        with open(args.save, 'w') as f:
            f.write(xml_source)
        print(f"💾 Saved to: {args.save}")

    # Parse elements
    print("🔍 Parsing elements...")
    elements = finder.find_elements(xml_source)
    print(f"✅ Found {len(elements)} elements with coordinates\n")

    # Search or show all
    if args.search:
        matches = finder.search_elements(elements, args.search)
        print(f"🎯 Found {len(matches)} matches for '{args.search}':\n")
        print("=" * 70)
        for elem in matches:
            finder.print_element(elem, show_all=True)

        if not matches:
            print("❌ No elements found")
            print(f"\n💡 Try searching for:")
            print("   - Element names (e.g., 'Wi-Fi', 'Settings', 'Button')")
            print("   - Element types (e.g., 'Cell', 'StaticText', 'Button')")

    elif args.all:
        print("📱 All UI Elements:\n")
        print("=" * 70)
        for elem in elements[:50]:  # Limit to first 50
            finder.print_element(elem, show_all=True)

        if len(elements) > 50:
            print(f"... and {len(elements) - 50} more elements")
            print(f"\n💡 Use --search to find specific elements")

    else:
        # Show summary by type
        print("📊 Element Summary:\n")

        type_counts = {}
        for elem in elements:
            elem_type = elem['type'].split('.')[-1]  # Get short type name
            type_counts[elem_type] = type_counts.get(elem_type, 0) + 1

        for elem_type, count in sorted(type_counts.items(), key=lambda x: x[1], reverse=True)[:15]:
            print(f"  {elem_type:30} {count:4} elements")

        print("\n" + "=" * 70)
        print("\n💡 Usage:")
        print("   --search 'Wi-Fi'     # Find elements containing 'Wi-Fi'")
        print("   --all                # Show all elements")
        print("   --save ui.xml        # Save UI hierarchy to file")
        print("\n🎯 Example:")
        print("   python3 find_coordinates.py --search 'Wi-Fi'")
        print()


if __name__ == "__main__":
    main()
