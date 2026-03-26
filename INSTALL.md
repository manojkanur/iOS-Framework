# iOS Automation Framework - Installation & Setup

## Overview
Complete guide from installation to launching the iOS automation shell. This framework provides an interactive shell for iOS device automation, similar to `adb` for Android.

## Prerequisites
- macOS 10.15 or later
- Xcode or Command Line Tools
- iPhone/iPad connected via USB
- Python 3.8 or later

## Quick Install (5-10 Minutes)

### Step 1: Install Dependencies
```bash
cd installer
./install.sh
```

This will install:
- Homebrew (if not present)
- Python dependencies
- WebDriverAgent dependencies
- Required system tools

### Step 2: Add Apple ID (First Time Only)
```bash
# Open Xcode > Settings > Accounts > Add Apple ID
# Or use the helper script:
./installer/setup_signing.sh
```

**Note:** A free Apple Developer account is sufficient for development/testing.

### Step 3: Build WebDriverAgent
```bash
./installer/build_wda_now.sh
```

This compiles WebDriverAgent with your signing identity. Takes 2-3 minutes on first build.

### Step 4: Start WebDriverAgent
```bash
./installer/run_wda.sh
```

**Keep this terminal window open!** WebDriverAgent must run continuously.

You should see: `ServerURLHere->http://[DEVICE_IP]:8100<-ServerURLHere`

### Step 5: Launch iOS Shell
```bash
# In a new terminal:
cd /Users/rdkb_automation/ios_automation_framework
./ios
```

You should see the interactive prompt:
```
ios>
```

## Usage Guide

### Interactive Shell Commands

#### Finding and Interacting with Elements
```bash
ios> find "Wi-Fi"              # Search for elements by text
ios> list-elements             # Show all visible elements
ios> tap-element "Wi-Fi"       # Tap element by name (auto-scrolls!)
```

**Smart Auto-Scrolling:**
The `tap-element` command automatically scrolls to find elements that are off-screen. Perfect for long lists like WiFi networks, contacts, or settings.

```bash
ios> settings
ios> tap-element "Wi-Fi"
ios> tap-element "MyNetwork"   # Automatically scrolls down to find it!
```

#### Coordinate-Based Actions
```bash
ios> tap 200 400               # Tap at specific coordinates
ios> swipe 100 500 100 200     # Swipe from (100,500) to (100,200)
ios> swipe-up                  # Quick swipe up gesture
ios> swipe-down                # Quick swipe down gesture
```

#### Text Input & Keyboard Keys
```bash
ios> type "Hello iPhone"       # Type text into active field
ios> press enter               # Press Enter/Return key
ios> press delete              # Press Delete/Backspace key
ios> press space               # Press Space bar
ios> press tab                 # Press Tab key
ios> press search              # Press Search button
ios> press go                  # Press Go button
ios> press done                # Press Done button
ios> hide-keyboard             # Hide/dismiss keyboard
```

#### App Control
```bash
ios> settings                  # Open Settings app
ios> safari                    # Open Safari
ios> launch com.apple.MobileSMS   # Launch app by bundle ID
ios> kill                      # Kill all background apps
ios> kill settings             # Kill Settings app
ios> kill safari               # Kill Safari app
```

#### Capture and Inspection
```bash
ios> screenshot                # Take screenshot (auto-named)
ios> screenshot wifi.png       # Take screenshot with custom name
ios> dump-ui                   # Display UI hierarchy
ios> dump-ui ui.xml            # Save UI hierarchy to file
```

#### Hardware Buttons
```bash
ios> home                      # Press home button
ios> volume-up                 # Volume up
ios> volume-down               # Volume down
```

#### System Information
```bash
ios> info                      # Show device information
ios> screen                    # Show screen dimensions
ios> help                      # Show all available commands
ios> exit                      # Exit the shell
```

#### Utility Commands
```bash
ios> wait 2                    # Wait 2 seconds
ios> clear                     # Clear screen
```

### Complete Workflow Example
```bash
ios> settings                  # Open Settings
ios> wait 2                    # Wait for animation
ios> find "Wi-Fi"              # Locate Wi-Fi element
ios> tap-element "Wi-Fi"       # Tap it
ios> screenshot wifi.png       # Capture result
ios> home                      # Return to home
```

### Python API Usage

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

# Capture
dm.screenshot("test.png")
ui_data = dm.dump_hierarchy()
```

See `examples/` directory for complete working examples.

## Troubleshooting

### WebDriverAgent Not Running
**Symptom:** Shell launches but can't connect to device

**Solution:**
```bash
# Check WDA is running:
curl http://localhost:8100/status

# If not, start it:
./installer/run_wda.sh
```

### "Could not launch WebDriverAgentRunner"
**Symptom:** WDA fails to launch on device

**Solutions:**
1. Open WebDriverAgent.xcodeproj in Xcode
2. Select your device in target dropdown
3. Product > Run
4. Trust the developer certificate on device: Settings > General > VPN & Device Management

### Device Not Detected
**Symptom:** "No devices found" error

**Solutions:**
1. Check USB connection
2. Trust computer on device (popup appears on first connect)
3. Check device is unlocked
4. Run: `idevice_id -l` to verify detection

### "Signing for WebDriverAgentRunner requires a development team"
**Symptom:** Build fails with signing error

**Solution:**
1. Open Xcode > Settings > Accounts
2. Add your Apple ID
3. Re-run: `./installer/build_wda_now.sh`

### Permission Denied Errors
**Symptom:** Can't execute scripts

**Solution:**
```bash
chmod +x installer/*.sh
chmod +x ios
```

### Port Already in Use
**Symptom:** "Address already in use" when starting WDA

**Solution:**
```bash
# Find and kill the process:
lsof -ti:8100 | xargs kill -9

# Restart WDA:
./installer/run_wda.sh
```

### Python Module Not Found
**Symptom:** "ModuleNotFoundError" when running scripts

**Solution:**
```bash
# Reinstall dependencies:
pip3 install -r requirements.txt

# Or use the installer:
cd installer && ./install.sh
```

## Advanced Setup

### Auto-Start WebDriverAgent
To automatically start WDA on device connection:
```bash
./installer/setup_wda_auto.sh
```

### Multiple Devices
To work with multiple devices:
```bash
# List devices:
idevice_id -l

# Specify device UDID in config/config.yaml:
ios:
  udid: "00008030-XXXXXXXXXXXX"
```

### Custom WDA Port
To use a different port (default 8100):

Edit `config/config.yaml`:
```yaml
wda:
  port: 8200
```

Then restart WDA with the new port.

## Project Structure

```
ios_automation_framework/
├── ios                    # Main launcher (use this!)
├── README.md              # Project overview
├── INSTALL.md             # This file
├── ARCHITECTURE.md        # Technical architecture
│
├── core/                  # Core automation library
├── cli/                   # Command-line interface
├── config/                # Configuration files
├── installer/             # Installation scripts
├── examples/              # Working examples
├── tests/                 # Test utilities
└── docs/                  # Additional documentation
```

## Next Steps

1. **Read Examples:** Check `examples/` for working code
2. **Read Architecture:** See `ARCHITECTURE.md` for technical details
3. **Quick Reference:** See `docs/quickstart.md` for command cheatsheet
4. **Join the Team:** Share your automations!

## Getting Help

- **Documentation:** See `docs/` directory
- **Examples:** See `examples/` directory
- **Troubleshooting:** See section above
- **Architecture:** See `ARCHITECTURE.md`

## Comparison: Android ADB → iOS

| Android | iOS (This Framework) |
|---------|---------------------|
| `adb shell` | `./ios` |
| `adb shell input tap x y` | `ios> tap x y` |
| `adb shell input text "hi"` | `ios> type "hi"` |
| `adb shell uiautomator dump` | `ios> dump-ui` |
| `adb shell screencap` | `ios> screenshot` |

## License
MIT License - see LICENSE file for details.
