# iOS Automation - Quick Reference

## Launch Shell
```bash
./ios
```

## Find Elements
```bash
ios> find "Wi-Fi"              # Search for elements by text
ios> list-elements             # Show all visible elements
ios> tap-element "Wi-Fi"       # Tap by element name (auto-scrolls if needed)
```

### Smart Scrolling
`tap-element` automatically scrolls to find elements:
- Searches current screen first
- If not visible, scrolls down automatically
- Continues scrolling until element is found
- Perfect for long lists (WiFi networks, contacts, etc.)

**Example: Finding WiFi in long list**
```bash
ios> settings
ios> tap-element "Wi-Fi"
ios> tap-element "MyHomeNetwork"    # Scrolls to find it automatically!
```

## Coordinate Actions
```bash
ios> tap 200 400               # Tap at specific coordinates
ios> swipe 100 500 100 200     # Swipe from (x1,y1) to (x2,y2)
ios> swipe-up                  # Quick swipe up gesture
ios> swipe-down                # Quick swipe down gesture
ios> swipe-left                # Quick swipe left gesture
ios> swipe-right               # Quick swipe right gesture
```

## Text Input & Keyboard Keys
```bash
ios> type "Hello iPhone"       # Type text into active field
ios> press enter               # Press Enter/Return key
ios> press delete              # Press Delete/Backspace key
ios> press space               # Press Space bar
ios> press tab                 # Press Tab key
ios> press search              # Press Search button (on keyboard)
ios> press go                  # Press Go button
ios> press done                # Press Done button
ios> press next                # Press Next button
ios> hide-keyboard             # Hide/dismiss keyboard
```

### Supported Keys:
- **enter** / **return** - Enter key
- **delete** / **backspace** - Delete key
- **space** - Space bar
- **tab** - Tab key
- **search**, **go**, **done**, **next**, **send** - Special keyboard buttons

## App Control
```bash
ios> settings                  # Open Settings app
ios> safari                    # Open Safari
ios> launch com.apple.MobileSMS   # Launch app by bundle ID
ios> kill                      # Kill all background apps
ios> kill settings             # Kill specific app (Settings)
ios> kill safari               # Kill specific app (Safari)
```

## Capture & Inspection
```bash
ios> screenshot                # Take screenshot (auto-named)
ios> screenshot wifi.png       # Take screenshot with custom name
ios> dump-ui                   # Display UI hierarchy in console
ios> dump-ui ui.xml            # Save UI hierarchy to file
```

## Hardware Buttons
```bash
ios> home                      # Press home button
ios> volume-up                 # Volume up
ios> volume-down               # Volume down
```

## System Information
```bash
ios> info                      # Show device information
ios> screen                    # Show screen dimensions
ios> help                      # Show all available commands
ios> exit                      # Exit the shell
```

## Utility Commands
```bash
ios> wait 2                    # Wait 2 seconds
ios> clear                     # Clear screen
```

## Complete Workflow Example

### Navigate to Wi-Fi Settings
```bash
ios> settings                  # Open Settings
ios> wait 2                    # Wait for animation
ios> find "Wi-Fi"              # Locate Wi-Fi element
ios> tap-element "Wi-Fi"       # Tap it
ios> screenshot wifi.png       # Capture result
ios> home                      # Return to home
```

### Type in Search Field
```bash
ios> safari                    # Open Safari
ios> wait 1                    # Wait for load
ios> tap 200 100               # Tap search bar
ios> type "anthropic.com"      # Type URL
ios> screenshot search.png     # Capture
```

### Find Element Coordinates
```bash
ios> settings                  # Open Settings
ios> dump-ui elements.xml      # Save UI tree
ios> find "Bluetooth"          # Find Bluetooth element
# Output shows: Element found at x=XXX, y=YYY
ios> tap XXX YYY              # Tap those coordinates
```

## Python API Quick Reference

### Basic Setup
```python
from core.device_manager import DeviceManager

dm = DeviceManager()
```

### Find and Tap Elements
```python
# Find by text
elements = dm.find_elements("Wi-Fi")
if elements:
    print(f"Found at: {elements[0]['x']}, {elements[0]['y']}")
    dm.tap_element("Wi-Fi")
```

### Coordinate Actions
```python
dm.tap(200, 400)
dm.swipe(100, 500, 100, 200)
dm.press_home()
```

### Text Input
```python
dm.type_text("Hello")
```

### Capture
```python
dm.screenshot("test.png")
hierarchy = dm.dump_hierarchy()
```

### Launch Apps
```python
dm.launch_app("settings")
dm.launch_app("safari")
```

## Common Patterns

### Wait for Element to Appear
```bash
ios> settings
ios> wait 1
ios> find "Wi-Fi"
# If not found, wait more
ios> wait 1
ios> find "Wi-Fi"
```

### Take Multiple Screenshots
```bash
ios> screenshot step1.png
ios> tap 200 300
ios> wait 1
ios> screenshot step2.png
```

### Navigate Nested Menus
```bash
ios> settings
ios> wait 2
ios> tap-element "General"
ios> wait 2
ios> tap-element "About"
ios> screenshot about.png
```

### Extract All Elements
```bash
ios> settings
ios> list-elements              # See all elements
ios> dump-ui full_tree.xml      # Save complete hierarchy
```

## Tips & Tricks

### 1. Use wait Between Actions
Always add small waits after taps to allow animations to complete:
```bash
ios> tap-element "Settings"
ios> wait 1                     # Wait for animation
ios> find "Wi-Fi"
```

### 2. Screenshot Before and After
Capture before/after for debugging:
```bash
ios> screenshot before.png
ios> tap 200 300
ios> wait 1
ios> screenshot after.png
```

### 3. Find First, Then Tap
Verify element exists before tapping:
```bash
ios> find "Submit"              # Check if exists
ios> tap-element "Submit"       # Then tap
```

### 4. Use dump-ui for Debugging
When elements aren't found, inspect the UI tree:
```bash
ios> dump-ui                    # View in console
# or
ios> dump-ui ui.xml             # Save to file
```

### 5. Check Screen Dimensions
Get device screen size for coordinate calculations:
```bash
ios> screen
# Output: Width: 390, Height: 844
```

### 6. Swipe to Scroll
Use swipes to scroll through lists:
```bash
ios> swipe-down                 # Scroll down
ios> swipe-up                   # Scroll up
```

## Troubleshooting Commands

### Check Connection
```bash
ios> info                       # Should show device details
```

### Verify WDA Running
```bash
# In another terminal:
curl http://localhost:8100/status
```

### Reset to Home Screen
```bash
ios> home
ios> wait 1
ios> home                       # Double home press
```

### Clear and Retry
```bash
ios> clear                      # Clear screen
ios> help                       # Show commands again
```

## Exit Shell
```bash
ios> exit
# or press Ctrl+C
# or press Ctrl+D
```

## Need More Help?

- **Installation:** See `../INSTALL.md`
- **Architecture:** See `../ARCHITECTURE.md`
- **Examples:** See `../examples/` directory
- **Full API:** Check Python files in `../core/`
