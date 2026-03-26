# Android to iOS Automation - Migration Guide

Complete guide for teams transitioning from Android ADB automation to iOS automation.

## 🎯 Quick Command Reference

### Device Management

| Android (ADB) | iOS (This Framework) | Notes |
|---------------|---------------------|-------|
| `adb devices` | `ios_cli devices` | Lists connected devices |
| `adb -s <serial> <cmd>` | `ios_cli <cmd> --udid <udid>` | Target specific device |
| `adb shell getprop` | `ios_cli device-info --udid <udid>` | Device properties |
| `adb reboot` | `ios_cli restart --udid <udid>` | Restart device |
| `adb wait-for-device` | `dm.wait_for_device()` | Wait for connection |

### App Management

| Android (ADB) | iOS (This Framework) | Notes |
|---------------|---------------------|-------|
| `adb install app.apk` | `ios_cli install-app --path app.ipa --udid <udid>` | Install app |
| `adb uninstall com.pkg` | `ios_cli uninstall-app --bundle-id com.pkg --udid <udid>` | Uninstall app |
| `adb shell pm list packages` | `ios_cli list-apps --udid <udid>` | List installed apps |
| `adb shell am start` | `wda.launch_app(bundle_id)` | Launch app |
| `adb shell am force-stop` | `wda.terminate_app(bundle_id)` | Stop app |

### UI Automation

| Android (ADB) | iOS (This Framework) | Notes |
|---------------|---------------------|-------|
| `adb shell uiautomator dump` | `ios_cli dump-ui --udid <udid>` | Dump UI hierarchy |
| Parse XML hierarchy | Parse JSON hierarchy | Different format |
| Find element by text | `ui.find_element(text="Login")` | Same concept |
| Get element bounds | `element.x, element.y, element.width, element.height` | Direct properties |
| Get center coordinates | `element.center_x, element.center_y` | Built-in property |

### Touch Operations

| Android (ADB) | iOS (This Framework) | Notes |
|---------------|---------------------|-------|
| `adb shell input tap x y` | `ios_cli tap --x X --y Y --udid <udid>` | Tap at coordinates |
| `adb shell input swipe x1 y1 x2 y2` | `ios_cli swipe --from-x X1 --from-y Y1 --to-x X2 --to-y Y2 --udid <udid>` | Swipe gesture |
| Long press (sleep in script) | `ios_cli long-press --x X --y Y --duration 1.0 --udid <udid>` | Built-in long press |
| Custom gesture scripts | `touch.swipe_up()`, `touch.swipe_down()` | Helper methods |

### Keyboard Operations

| Android (ADB) | iOS (This Framework) | Notes |
|---------------|---------------------|-------|
| `adb shell input text "hello"` | `ios_cli type "hello" --udid <udid>` | Type text |
| `adb shell input keyevent 66` | `ios_cli press-key --key return --udid <udid>` | Press enter |
| `adb shell input keyevent 67` | `ios_cli press-key --key delete --udid <udid>` | Press backspace |
| `adb shell input keyevent 3` | `keyboard.press_home_button()` | Home button |

### Screenshot & Recording

| Android (ADB) | iOS (This Framework) | Notes |
|---------------|---------------------|-------|
| `adb shell screencap -p /sdcard/s.png` | `ios_cli screenshot --udid <udid> -o s.png` | Screenshot |
| `adb pull /sdcard/s.png` | (Not needed - saves locally) | Direct local save |
| `adb shell screenrecord` | (Not available yet) | Future feature |

## 🔄 Code Migration Examples

### Example 1: Simple Tap

**Android (Shell):**
```bash
adb shell input tap 100 200
```

**iOS (Shell):**
```bash
ios_cli tap --x 100 --y 200 --udid abc123
```

**Android (Python):**
```python
import subprocess
subprocess.run(['adb', 'shell', 'input', 'tap', '100', '200'])
```

**iOS (Python):**
```python
from core.touch import Touch
from core.device_manager import get_device_manager

dm = get_device_manager()
device = dm.get_device()
touch = Touch(device)
touch.tap(100, 200)
```

### Example 2: Find and Tap Button

**Android (Python with uiautomator2):**
```python
import uiautomator2 as u2

d = u2.connect()
d.dump_hierarchy()

# Find button
button = d(text="Login")
if button.exists:
    x, y = button.info['bounds']['left'], button.info['bounds']['top']
    d.click(x, y)
```

**iOS (Python):**
```python
from core.device_manager import get_device_manager
from core.ui_automator import UIAutomator
from core.touch import Touch

dm = get_device_manager()
device = dm.get_device()
ui = UIAutomator(device)
touch = Touch(device)

# Find button
button = ui.find_element(text="Login")
if button:
    touch.tap(button.center_x, button.center_y)
```

### Example 3: Login Flow

**Android:**
```python
import uiautomator2 as u2

d = u2.connect()

# Type username
d(resourceId="username").click()
d.send_keys("user@example.com")

# Type password
d(resourceId="password").click()
d.send_keys("password123")

# Tap login
d(text="Login").click()
```

**iOS:**
```python
from core.device_manager import get_device_manager
from core.ui_automator import UIAutomator
from core.keyboard import Keyboard
from core.touch import Touch
import time

dm = get_device_manager()
device = dm.get_device()
ui = UIAutomator(device)
keyboard = Keyboard(device)
touch = Touch(device)

# Find and tap username field
username = ui.find_element(type="XCUIElementTypeTextField")
touch.tap(username.center_x, username.center_y)
time.sleep(0.3)
keyboard.type_text("user@example.com")

# Find and tap password field
password = ui.find_element(type="XCUIElementTypeSecureTextField")
touch.tap(password.center_x, password.center_y)
time.sleep(0.3)
keyboard.type_text("password123")

# Find and tap login button
login = ui.find_element(text="Login")
touch.tap(login.center_x, login.center_y)
```

### Example 4: Scroll to Element

**Android:**
```python
d = u2.connect()
d(scrollable=True).scroll.to(text="Settings")
```

**iOS:**
```python
touch = Touch(device)
success = touch.scroll_to_element(
    target_text="Settings",
    direction="up",
    max_swipes=10
)
```

### Example 5: Get All Buttons

**Android:**
```python
d = u2.connect()
buttons = d(className="android.widget.Button")
for button in buttons:
    info = button.info
    print(f"Button: {info['text']} at ({info['bounds']['left']}, {info['bounds']['top']})")
```

**iOS:**
```python
ui = UIAutomator(device)
buttons = ui.find_elements(type="XCUIElementTypeButton")
for button in buttons:
    print(f"Button: {button.name} at ({button.x}, {button.y})")
```

## 📊 Architecture Comparison

### Android Stack
```
Your Script
    ↓
ADB Client (Python/Shell)
    ↓
ADB Server (Port 5037)
    ↓
ADB Daemon (on device)
    ↓
Android System Services
    ↓
UI Automator / Input System
```

### iOS Stack
```
Your Script
    ↓
iOS Framework (Python)
    ↓
WDA Client (HTTP)
    ↓
iproxy (Port Forwarding)
    ↓
WebDriverAgent (on device)
    ↓
XCUITest Framework
    ↓
iOS System
```

## 🔑 Key Differences

### 1. **Setup Complexity**

**Android:**
- ✅ Plug & play
- ✅ USB debugging toggle
- ✅ Works immediately

**iOS:**
- ⚠️ Requires Xcode
- ⚠️ Requires code signing (Apple ID)
- ⚠️ Requires WebDriverAgent build
- ⚠️ First-time trust certificate on device

**Solution:** Our installer automates this!

### 2. **Element Identification**

**Android:**
- Resource ID: `android.widget.Button`
- Content description
- Text
- Class name

**iOS:**
- Element type: `XCUIElementTypeButton`
- Accessibility ID (name)
- Label
- Value

### 3. **Coordinate System**

**Android:**
- Bounds: `[left, top, right, bottom]`
- Need to calculate center

**iOS:**
- Direct: `x, y, width, height`
- Center provided: `center_x, center_y`

### 4. **Communication Protocol**

**Android:**
- Custom ADB protocol over USB/TCP
- Binary protocol

**iOS:**
- HTTP/JSON over USB (forwarded)
- WebDriver W3C standard

### 5. **Permissions**

**Android:**
- Can request any permission
- Can simulate any input
- Root for advanced operations

**iOS:**
- Sandboxed automation
- No root/jailbreak needed
- Limited system access

## 🎨 UI Hierarchy Format Comparison

### Android UI Hierarchy (XML)
```xml
<node index="0" text="" resource-id="" class="android.widget.FrameLayout" bounds="[0,0][1080,1920]">
  <node index="0" text="Login" class="android.widget.Button" bounds="[100,200][300,400]" clickable="true"/>
</node>
```

### iOS UI Hierarchy (JSON)
```json
{
  "hierarchy": {
    "type": "XCUIElementTypeApplication",
    "x": 0,
    "y": 0,
    "width": 375,
    "height": 812,
    "children": [
      {
        "type": "XCUIElementTypeButton",
        "name": "Login",
        "label": "Login",
        "x": 100,
        "y": 200,
        "width": 200,
        "height": 50,
        "enabled": true,
        "visible": true
      }
    ]
  }
}
```

## 🚀 Migration Checklist

### Phase 1: Setup
- [ ] Install iOS Automation Framework
- [ ] Run `./installer/install.sh`
- [ ] Setup code signing with Apple ID
- [ ] Connect test device and verify connection
- [ ] Start WebDriverAgent successfully

### Phase 2: Learn
- [ ] Run `ios_cli devices` command
- [ ] Take first screenshot
- [ ] Dump UI hierarchy and inspect
- [ ] Execute first tap command
- [ ] Type text and press keys

### Phase 3: Convert
- [ ] Identify Android test scripts to convert
- [ ] Map Android commands to iOS equivalents
- [ ] Rewrite element locators (resource-id → name/type)
- [ ] Adjust wait times (iOS may be slower/faster)
- [ ] Update coordinate calculations if needed

### Phase 4: Validate
- [ ] Run converted scripts on iOS device
- [ ] Compare behavior with Android version
- [ ] Adjust timing and waits as needed
- [ ] Handle iOS-specific edge cases
- [ ] Add error handling

### Phase 5: Scale
- [ ] Create reusable page objects
- [ ] Build test suite structure
- [ ] Setup CI/CD integration
- [ ] Document team workflows
- [ ] Train team members

## 💡 Best Practices

### 1. **Element Location Strategy**

**Android:** Prefer resource-id
```python
d(resourceId="com.app:id/login_button")
```

**iOS:** Prefer accessibility ID (name) or type
```python
ui.find_element(name="login_button")
ui.find_element(type="XCUIElementTypeButton", label="Login")
```

### 2. **Waits and Timing**

**Both platforms:** Use explicit waits, not fixed sleeps

**Android:**
```python
d(text="Login").wait(timeout=10)
```

**iOS:**
```python
element = ui.wait_for_element(text="Login", timeout=10)
```

### 3. **Error Handling**

Always handle element not found:

```python
# Good
element = ui.find_element(text="Login")
if element:
    touch.tap(element.center_x, element.center_y)
else:
    # Take screenshot for debugging
    dm.take_screenshot(device.udid, "error.png")
    raise Exception("Login button not found")
```

### 4. **Modular Design**

Create reusable functions:

```python
class LoginPage:
    def __init__(self, device):
        self.device = device
        self.ui = UIAutomator(device)
        self.keyboard = Keyboard(device)
        self.touch = Touch(device)

    def login(self, username, password):
        # Find and fill username
        username_field = self.ui.find_element(name="username")
        self.touch.tap(username_field.center_x, username_field.center_y)
        self.keyboard.type_text(username)

        # Find and fill password
        password_field = self.ui.find_element(name="password")
        self.touch.tap(password_field.center_x, password_field.center_y)
        self.keyboard.type_text(password)

        # Tap login
        login_btn = self.ui.find_element(text="Login")
        self.touch.tap(login_btn.center_x, login_btn.center_y)
```

## 🎓 Learning Resources

1. **Framework Documentation:**
   - `README.md` - Complete reference
   - `QUICKSTART.md` - Get started quickly
   - `ARCHITECTURE.md` - Understand internals

2. **Examples:**
   - `examples/basic_automation.py` - Simple operations
   - `examples/advanced_workflow.py` - Complex scenarios

3. **iOS Concepts:**
   - XCUITest framework documentation
   - WebDriverAgent GitHub repository
   - iOS accessibility identifiers

## 🤝 Team Adoption

### Training Plan

**Week 1: Introduction**
- Overview of iOS automation differences
- Setup framework on team machines
- Run first automation commands

**Week 2: Practice**
- Convert simple Android tests
- Practice element location strategies
- Build confidence with CLI

**Week 3: Advanced**
- Complex workflows
- Page object models
- CI/CD integration

**Week 4: Independence**
- Team members convert own tests
- Code reviews
- Best practices sharing

## 📈 Success Metrics

Track these metrics during migration:

- [ ] % of team members with working setup
- [ ] Number of tests successfully converted
- [ ] Test execution time (iOS vs Android)
- [ ] Test stability (pass rate)
- [ ] Team confidence level (survey)

## 🎉 Conclusion

Transitioning from Android to iOS automation requires learning new tools, but the core concepts remain the same:

- Find elements by attributes
- Interact using coordinates
- Automate user flows
- Verify expected behavior

This framework makes iOS automation as accessible as Android's ADB-based approach!

**You've got this! 🚀**
