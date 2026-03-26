"""
UI Automator - iOS UI Hierarchy and Coordinate Extraction

Provides UI element discovery and coordinate extraction similar to Android's UI Automator.
Uses WebDriverAgent to dump UI hierarchy and find elements.
"""

import xml.etree.ElementTree as ET
import json
import logging
from typing import Dict, List, Optional, Any
from .wda_client import WDAClient


class UIElement:
    """
    Represents a UI element with its properties and coordinates

    Similar to Android's AccessibilityNodeInfo
    """

    def __init__(self, attributes: Dict[str, Any]):
        self.type = attributes.get('type', '')
        self.name = attributes.get('name', '')
        self.label = attributes.get('label', '')
        self.value = attributes.get('value', '')
        self.x = attributes.get('x', 0)
        self.y = attributes.get('y', 0)
        self.width = attributes.get('width', 0)
        self.height = attributes.get('height', 0)
        self.enabled = attributes.get('enabled', True)
        self.visible = attributes.get('visible', True)
        self.accessible = attributes.get('accessible', True)
        self.raw_attributes = attributes

    @property
    def center_x(self) -> int:
        """Get center X coordinate"""
        return self.x + (self.width // 2)

    @property
    def center_y(self) -> int:
        """Get center Y coordinate"""
        return self.y + (self.height // 2)

    @property
    def bounds(self) -> Dict[str, int]:
        """Get element bounds"""
        return {
            'x': self.x,
            'y': self.y,
            'width': self.width,
            'height': self.height
        }

    def __repr__(self):
        return f"UIElement(type={self.type}, name={self.name}, x={self.x}, y={self.y})"

    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            'type': self.type,
            'name': self.name,
            'label': self.label,
            'value': self.value,
            'x': self.x,
            'y': self.y,
            'width': self.width,
            'height': self.height,
            'center_x': self.center_x,
            'center_y': self.center_y,
            'enabled': self.enabled,
            'visible': self.visible,
        }


class UIAutomator:
    """
    iOS UI Automator

    Provides functionality similar to Android's UI Automator:
    - Dump UI hierarchy with coordinates
    - Find elements by various criteria
    - Extract element coordinates
    - Navigate UI tree
    """

    def __init__(self, device, wda_port: int = 8100):
        """
        Initialize UI Automator

        Args:
            device: Device instance from DeviceManager
            wda_port: WebDriverAgent port
        """
        self.device = device
        self.wda = WDAClient(port=wda_port)
        self.logger = logging.getLogger(f"UIAutomator[{device.udid[:8]}]")

    def dump_hierarchy(self, compressed: bool = False) -> Dict:
        """
        Dump complete UI hierarchy with coordinates

        Similar to: adb shell uiautomator dump

        Args:
            compressed: If True, return simplified structure

        Returns:
            Dictionary with UI hierarchy
        """
        try:
            # Get page source XML
            xml_source = self.wda.get_page_source()

            # Parse XML
            root = ET.fromstring(xml_source)

            # Convert to structured format
            hierarchy = self._parse_element(root, compressed=compressed)

            return {
                'hierarchy': hierarchy,
                'screen_size': self.get_screen_size(),
                'device': self.device.udid
            }

        except Exception as e:
            self.logger.error(f"Failed to dump hierarchy: {e}")
            raise

    def _parse_element(self, element: ET.Element, compressed: bool = False) -> Dict:
        """
        Parse XML element into dictionary

        Args:
            element: XML element
            compressed: Simplify output

        Returns:
            Element dictionary
        """
        # Extract attributes
        attribs = element.attrib
        node = {
            'type': attribs.get('type', ''),
            'name': attribs.get('name', ''),
            'label': attribs.get('label', ''),
            'value': attribs.get('value', ''),
            'enabled': attribs.get('enabled') == 'true',
            'visible': attribs.get('visible') == 'true',
            'accessible': attribs.get('accessible') == 'true',
        }

        # Parse coordinates
        if 'x' in attribs and 'y' in attribs:
            node['x'] = int(float(attribs['x']))
            node['y'] = int(float(attribs['y']))
            node['width'] = int(float(attribs.get('width', 0)))
            node['height'] = int(float(attribs.get('height', 0)))

        # Parse children
        children = []
        for child in element:
            children.append(self._parse_element(child, compressed=compressed))

        if children:
            node['children'] = children

        # Compressed mode - only include essential info
        if compressed:
            node = {k: v for k, v in node.items() if v and k in [
                'type', 'name', 'label', 'x', 'y', 'width', 'height', 'children'
            ]}

        return node

    def find_element(self, text: str = None, name: str = None, type: str = None,
                    label: str = None, accessibility_id: str = None) -> Optional[UIElement]:
        """
        Find a UI element by various criteria

        Args:
            text: Element text/value
            name: Element name
            type: Element type (XCUIElementTypeButton, etc.)
            label: Element label
            accessibility_id: Accessibility identifier

        Returns:
            UIElement if found, None otherwise
        """
        elements = self.find_elements(
            text=text,
            name=name,
            type=type,
            label=label,
            accessibility_id=accessibility_id
        )

        return elements[0] if elements else None

    def find_elements(self, text: str = None, name: str = None, type: str = None,
                     label: str = None, accessibility_id: str = None) -> List[UIElement]:
        """
        Find multiple UI elements

        Args:
            text: Element text/value
            name: Element name
            type: Element type
            label: Element label
            accessibility_id: Accessibility identifier

        Returns:
            List of UIElements
        """
        try:
            hierarchy = self.dump_hierarchy(compressed=False)
            matches = []

            def search_recursive(node: Dict):
                """Recursively search hierarchy"""
                # Check if node matches criteria
                if self._matches_criteria(node, text, name, type, label, accessibility_id):
                    matches.append(UIElement(node))

                # Search children
                for child in node.get('children', []):
                    search_recursive(child)

            search_recursive(hierarchy['hierarchy'])

            self.logger.info(f"Found {len(matches)} matching elements")
            return matches

        except Exception as e:
            self.logger.error(f"Failed to find elements: {e}")
            return []

    def _matches_criteria(self, node: Dict, text: str = None, name: str = None,
                         type: str = None, label: str = None,
                         accessibility_id: str = None) -> bool:
        """
        Check if node matches search criteria

        Args:
            node: Node dictionary
            text, name, type, label, accessibility_id: Search criteria

        Returns:
            True if matches
        """
        if text and text not in str(node.get('value', '')):
            return False

        if name and name != node.get('name', ''):
            return False

        if type and type != node.get('type', ''):
            return False

        if label and label not in str(node.get('label', '')):
            return False

        if accessibility_id and accessibility_id != node.get('name', ''):
            return False

        return True

    def find_element_by_coordinates(self, x: int, y: int) -> Optional[UIElement]:
        """
        Find element at specific coordinates

        Args:
            x: X coordinate
            y: Y coordinate

        Returns:
            UIElement at coordinates, or None
        """
        try:
            hierarchy = self.dump_hierarchy(compressed=False)

            def search_recursive(node: Dict) -> Optional[UIElement]:
                """Find deepest element containing coordinates"""
                node_x = node.get('x', 0)
                node_y = node.get('y', 0)
                node_width = node.get('width', 0)
                node_height = node.get('height', 0)

                # Check if coordinates are within bounds
                if (node_x <= x <= node_x + node_width and
                    node_y <= y <= node_y + node_height):

                    # Check children first (deepest match)
                    for child in node.get('children', []):
                        result = search_recursive(child)
                        if result:
                            return result

                    # Return this node if no child matches
                    return UIElement(node)

                return None

            return search_recursive(hierarchy['hierarchy'])

        except Exception as e:
            self.logger.error(f"Failed to find element at ({x}, {y}): {e}")
            return None

    def get_all_clickable_elements(self) -> List[UIElement]:
        """
        Get all clickable/tappable elements

        Returns:
            List of clickable UIElements with coordinates
        """
        clickable_types = [
            'XCUIElementTypeButton',
            'XCUIElementTypeLink',
            'XCUIElementTypeCell',
            'XCUIElementTypeSwitch',
            'XCUIElementTypeTextField',
            'XCUIElementTypeSecureTextField',
            'XCUIElementTypeSearchField',
        ]

        all_elements = []
        hierarchy = self.dump_hierarchy(compressed=False)

        def collect_elements(node: Dict):
            """Collect clickable elements"""
            if node.get('enabled') and node.get('type') in clickable_types:
                all_elements.append(UIElement(node))

            for child in node.get('children', []):
                collect_elements(child)

        collect_elements(hierarchy['hierarchy'])

        return all_elements

    def get_screen_size(self) -> Dict[str, int]:
        """
        Get screen dimensions

        Returns:
            Dictionary with width and height
        """
        try:
            size = self.wda.get_window_size()
            return {
                'width': size.get('width', 0),
                'height': size.get('height', 0)
            }
        except Exception as e:
            self.logger.error(f"Failed to get screen size: {e}")
            return {'width': 0, 'height': 0}

    def wait_for_element(self, timeout: int = 10, **kwargs) -> Optional[UIElement]:
        """
        Wait for element to appear

        Args:
            timeout: Maximum wait time in seconds
            **kwargs: Element search criteria (text, name, type, etc.)

        Returns:
            UIElement if found within timeout, None otherwise
        """
        import time
        start_time = time.time()

        while time.time() - start_time < timeout:
            element = self.find_element(**kwargs)
            if element:
                return element
            time.sleep(0.5)

        self.logger.warning(f"Element not found within {timeout}s: {kwargs}")
        return None

    def print_hierarchy(self, indent: int = 0, node: Dict = None):
        """
        Print UI hierarchy in readable format

        Similar to: adb shell uiautomator dump && cat dump.xml

        Args:
            indent: Indentation level
            node: Node to print (uses root if None)
        """
        if node is None:
            hierarchy = self.dump_hierarchy(compressed=True)
            node = hierarchy['hierarchy']

        # Print current node
        type_name = node.get('type', 'Unknown')
        name = node.get('name', '')
        label = node.get('label', '')
        coords = f"({node.get('x', 0)}, {node.get('y', 0)})"

        info = f"{type_name}"
        if name:
            info += f" name='{name}'"
        if label:
            info += f" label='{label}'"
        info += f" {coords}"

        print("  " * indent + info)

        # Print children
        for child in node.get('children', []):
            self.print_hierarchy(indent + 1, child)

    def save_hierarchy_to_file(self, output_file: str):
        """
        Save UI hierarchy to JSON file

        Similar to: adb shell uiautomator dump /sdcard/window_dump.xml

        Args:
            output_file: Output file path
        """
        try:
            hierarchy = self.dump_hierarchy(compressed=False)

            with open(output_file, 'w') as f:
                json.dump(hierarchy, f, indent=2)

            self.logger.info(f"Hierarchy saved to: {output_file}")

        except Exception as e:
            self.logger.error(f"Failed to save hierarchy: {e}")
            raise
