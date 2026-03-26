# iOS Automation Framework

Professional iOS automation framework for coordinate-based testing and UI interaction. Provides an interactive shell for iOS devices, similar to `adb` for Android.

## Quick Start

```bash
# 1. Install dependencies
cd installer && ./install.sh

# 2. Setup WebDriverAgent
./installer/build_wda_now.sh
./installer/run_wda.sh       # Keep running

# 3. Launch iOS shell (in new terminal)
./ios
```

## What It Does

- ✅ Interactive shell (like `adb shell`)
- ✅ Coordinate-based automation
- ✅ Element finding and tapping
- ✅ Keyboard operations
- ✅ UI hierarchy extraction
- ✅ Screenshot capture
- ✅ App launching and control

## Command Examples

```bash
ios> settings                  # Open Settings app
ios> find "Wi-Fi"              # Find elements by text
ios> tap-element "Wi-Fi"       # Tap by element name
ios> tap 200 400               # Tap at coordinates
ios> type "Hello"              # Type text
ios> press enter               # Press Enter key
ios> press delete              # Press Delete key
ios> screenshot wifi.png       # Capture screen
ios> dump-ui                   # Get UI hierarchy
ios> kill                      # Kill all background apps
ios> kill settings             # Kill specific app
ios> help                      # Show all commands
```

## Complete Workflow Example

```bash
ios> settings                  # Launch Settings
ios> wait 2                    # Wait for animation
ios> find "Wi-Fi"              # Locate Wi-Fi setting
ios> tap-element "Wi-Fi"       # Tap it
ios> screenshot result.png     # Capture result
ios> home                      # Return home
```

## Documentation

- **[INSTALL.md](INSTALL.md)** - Complete installation and usage guide
- **[ARCHITECTURE.md](ARCHITECTURE.md)** - Technical architecture and design
- **[docs/quickstart.md](docs/quickstart.md)** - Command quick reference
- **[examples/](examples/)** - Working Python examples

## Python API Usage

You can also use the framework programmatically:

```python
from core.device_manager import DeviceManager

# Initialize
dm = DeviceManager()

# Launch app
dm.launch_app("settings")

# Find and interact with elements
elements = dm.find_elements("Wi-Fi")
if elements:
    dm.tap_element("Wi-Fi")

# Coordinate-based actions
dm.tap(200, 400)
dm.swipe(100, 500, 100, 200)

# Keyboard operations
dm.type_text("Hello")

# Capture
dm.screenshot("test.png")
ui_data = dm.dump_hierarchy()
```

See `examples/` directory for complete working examples.

## Comparison: Android ADB → iOS

| Android | iOS (This Framework) |
|---------|---------------------|
| `adb shell` | `./ios` |
| `adb shell input tap x y` | `ios> tap x y` |
| `adb shell input text "hi"` | `ios> type "hi"` |
| `adb shell uiautomator dump` | `ios> dump-ui` |
| `adb shell screencap` | `ios> screenshot` |
| `adb shell am start` | `ios> settings` / `launch` |

## Project Structure

```
ios_automation_framework/
├── ios                    # Main launcher - use this!
├── README.md              # This file
├── INSTALL.md             # Complete installation guide
├── ARCHITECTURE.md        # Technical architecture
│
├── core/                  # Core automation library
├── cli/                   # Command-line interface
├── config/                # Configuration files
├── installer/             # Installation scripts
├── examples/              # Working Python examples
├── tests/                 # Test utilities
└── docs/                  # Additional documentation
```

## Requirements

- **macOS**: 10.15 (Catalina) or later
- **Xcode**: 12.0 or later (or Command Line Tools)
- **Python**: 3.8 or later
- **iOS Device**: iOS 13.0 or later
- **Apple ID**: Free developer account (for code signing)

## Features

### Interactive Shell
- Command-line interface for live device interaction
- Tab completion and command history
- Real-time feedback and error handling

### Element Interaction
- Find elements by text/label
- Tap elements by name or coordinates
- Swipe gestures (up, down, left, right, custom)
- Long press support

### Text Input
- Type text into active fields
- Special character support
- Keyboard control

### App Control
- Launch apps by name or bundle ID
- Quick access to common apps (Settings, Safari)
- App switching and management

### Capture & Inspection
- Screenshot capture (auto-named or custom)
- UI hierarchy dump (XML format)
- Element coordinate extraction
- Screen dimension info

### Hardware Control
- Home button press
- Volume control
- Device information

## Troubleshooting

Common issues and quick fixes:

**WebDriverAgent not running:**
```bash
./installer/run_wda.sh
```

**Device not detected:**
```bash
idevice_id -l
```

**Signing errors:**
```bash
# Add Apple ID in Xcode > Settings > Accounts
./installer/setup_signing.sh
```

See **[INSTALL.md](INSTALL.md)** for detailed troubleshooting.

## Team Collaboration

Designed for team-wide usage:
- ✅ Simple `./ios` command - easy to remember
- ✅ Clean file organization
- ✅ Comprehensive documentation
- ✅ Version-controlled configuration
- ✅ Easy onboarding (15 minutes)

## Getting Help

- Read `INSTALL.md` for step-by-step setup
- Check `examples/` for working code
- See `docs/` for additional guides
- Review `ARCHITECTURE.md` for technical details

## License

MIT License - see LICENSE file for details.
