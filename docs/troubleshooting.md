# iOS Automation Framework - Troubleshooting Guide

## Common Issues and Solutions

### WebDriverAgent Issues

#### WebDriverAgent Not Running
**Symptom:** Shell launches but shows "WebDriverAgent not detected" or can't connect to device

**Check Status:**
```bash
curl http://localhost:8100/status
```

**Solution:**
```bash
# Start WebDriverAgent
./installer/run_wda.sh
```

Keep this terminal window open - WDA must run continuously.

#### "Could not launch WebDriverAgentRunner"
**Symptom:** WDA fails to launch on device

**Solutions:**

1. **Open in Xcode and Run Manually:**
   ```bash
   # Open WebDriverAgent project
   open ~/Library/Developer/Xcode/DerivedData/WebDriverAgent-*/Build/Products/Debug-iphoneos/WebDriverAgent.xcodeproj

   # Or navigate to WebDriverAgent directory
   cd ~/.appium/node_modules/appium-webdriveragent
   open WebDriverAgent.xcodeproj
   ```
   - Select your device in target dropdown
   - Product > Run
   - Watch for errors in Xcode console

2. **Trust Developer Certificate on Device:**
   - On your iPhone/iPad: Settings > General > VPN & Device Management
   - Find your Apple ID under "Developer App"
   - Tap "Trust [Your Apple ID]"
   - Confirm trust

3. **Check Code Signing:**
   ```bash
   ./installer/setup_signing.sh
   ```

#### "Signing for WebDriverAgentRunner requires a development team"
**Symptom:** Build fails with signing/provisioning error

**Solution:**
```bash
# 1. Add Apple ID to Xcode
# Open Xcode > Settings (Cmd+,) > Accounts > Click "+"
# Sign in with your Apple ID (free account works)

# 2. Re-run signing setup
./installer/setup_signing.sh

# 3. Rebuild WebDriverAgent
./installer/build_wda_now.sh
```

#### WDA Disconnects Randomly
**Symptom:** Shell works but WDA disconnects after a few minutes

**Solutions:**
- Keep device unlocked during automation
- Disable Auto-Lock: Settings > Display & Brightness > Auto-Lock > Never
- Keep WDA terminal window open
- Check USB cable quality (try a different cable)

---

### Device Connection Issues

#### Device Not Detected
**Symptom:** "No devices found" or empty device list

**Solutions:**

1. **Check USB Connection:**
   ```bash
   idevice_id -l
   ```
   Should show device UDID. If empty:
   - Try different USB port
   - Try different USB cable
   - Reconnect device

2. **Trust Computer:**
   - Disconnect and reconnect device
   - Unlock device
   - Tap "Trust" when prompted
   - Enter device passcode

3. **Restart usbmuxd:**
   ```bash
   sudo killall -9 usbmuxd
   # Service will automatically restart
   sleep 2
   idevice_id -l
   ```

4. **Check Device is Unlocked:**
   - Device must be unlocked for initial connection
   - Face ID/Touch ID must be completed

#### Device Connected But Not Responding
**Symptom:** Device appears in list but commands fail

**Solutions:**
```bash
# 1. Restart device
# Press and hold power button, slide to power off, wait 30s, turn on

# 2. Reinstall device pairing
idevicepair unpair
idevicepair pair

# 3. Check developer mode (iOS 16+)
# Settings > Privacy & Security > Developer Mode > Enable
```

---

### Installation Issues

#### Homebrew Installation Fails
**Symptom:** `install.sh` fails at Homebrew step

**Solution:**
```bash
# Install Homebrew manually
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Then run installer again
cd installer
./install.sh
```

#### Python Module Not Found
**Symptom:** `ModuleNotFoundError` when running scripts

**Solution:**
```bash
# Reinstall Python dependencies
pip3 install -r requirements.txt

# Or use specific Python version
python3.11 -m pip install -r requirements.txt

# Verify installation
python3 -c "import wda; print('WDA installed')"
```

#### Permission Denied Errors
**Symptom:** "Permission denied" when running scripts

**Solution:**
```bash
# Make scripts executable
chmod +x ios
chmod +x installer/*.sh

# If specific script fails
chmod +x installer/run_wda.sh
```

#### Xcode Command Line Tools Not Found
**Symptom:** "xcrun: error: unable to find utility"

**Solution:**
```bash
# Install Command Line Tools
xcode-select --install

# Or if Xcode is installed, set path
sudo xcode-select --switch /Applications/Xcode.app/Contents/Developer

# Verify
xcode-select -p
```

---

### Runtime Issues

#### Element Not Found
**Symptom:** `find` or `tap-element` commands report "Element not found"

**Solutions:**

1. **Check Element Actually Exists:**
   ```bash
   ios> list-elements              # Show all elements
   ios> dump-ui ui.xml             # Save full hierarchy
   ```

2. **Wait for Element to Appear:**
   ```bash
   ios> settings
   ios> wait 2                     # Wait for animation
   ios> find "Wi-Fi"               # Now try finding
   ```

3. **Check Exact Text:**
   - Element text must match exactly (case-sensitive)
   - Look for extra spaces or special characters
   ```bash
   ios> find "Wi‑Fi"              # Note: hyphen vs en-dash
   ios> find "Wi-Fi"              # Correct hyphen
   ```

4. **Element Might Be Off-Screen:**
   ```bash
   ios> swipe-down                 # Scroll to reveal element
   ios> wait 1
   ios> find "Wi-Fi"
   ```

#### Tap Not Working
**Symptom:** `tap` command executes but nothing happens

**Solutions:**

1. **Verify Coordinates:**
   ```bash
   ios> dump-ui                    # Check element coordinates
   ios> screenshot before.png      # Visual verification
   ```

2. **Device Might Be Locked:**
   - Unlock device
   - Disable Auto-Lock

3. **App Might Be Transitioning:**
   ```bash
   ios> wait 2                     # Wait for animation
   ios> tap 200 400                # Then tap
   ```

4. **Use tap-element Instead:**
   ```bash
   # Instead of coordinates
   ios> tap-element "Wi-Fi"        # More reliable
   ```

#### Type Command Not Working
**Symptom:** `type` command doesn't enter text

**Solutions:**

1. **Focus Text Field First:**
   ```bash
   ios> tap 200 100                # Tap text field
   ios> wait 1                     # Wait for keyboard
   ios> type "Hello"               # Then type
   ```

2. **Clear Existing Text:**
   ```bash
   ios> tap 200 100                # Focus field
   ios> wait 1
   # Select all and delete (if needed)
   ```

3. **Check Keyboard is Visible:**
   ```bash
   ios> screenshot                 # Verify keyboard shown
   ```

#### Screenshot Command Fails
**Symptom:** "Failed to capture screenshot"

**Solutions:**
```bash
# 1. Check WDA is running
curl http://localhost:8100/status

# 2. Check disk space
df -h .

# 3. Check permissions
ls -la /Users/rdkb_automation/ios_automation_framework/

# 4. Try different filename
ios> screenshot test123.png
```

---

### Network Issues

#### Port Already in Use
**Symptom:** "Address already in use" when starting WDA

**Solution:**
```bash
# Find process using port 8100
lsof -ti:8100

# Kill the process
lsof -ti:8100 | xargs kill -9

# Restart WDA
./installer/run_wda.sh
```

#### Connection Timeout
**Symptom:** "Connection timeout" or "Failed to connect"

**Solutions:**

1. **Check WDA is Running:**
   ```bash
   curl http://localhost:8100/status
   # Should return JSON with device status
   ```

2. **Check Device is Connected:**
   ```bash
   idevice_id -l
   ```

3. **Restart WDA:**
   ```bash
   # Kill existing WDA
   pkill -f WebDriverAgent

   # Restart
   ./installer/run_wda.sh
   ```

4. **Check Firewall:**
   - System Settings > Network > Firewall
   - Allow incoming connections for WDA

---

### Performance Issues

#### Slow Response Times
**Symptom:** Commands take long time to execute

**Solutions:**

1. **Reduce Wait Times:**
   ```bash
   # Don't overuse wait
   ios> tap 200 300
   ios> wait 0.5                   # Use minimal wait
   ```

2. **Check Device Resources:**
   - Close unnecessary apps on device
   - Restart device if sluggish

3. **Use Coordinates Instead of Elements:**
   ```bash
   # Faster:
   ios> tap 200 300

   # Slower (searches entire UI tree):
   ios> tap-element "Button"
   ```

#### Memory Issues
**Symptom:** Python process consuming too much memory

**Solutions:**
```bash
# Restart the shell
ios> exit
./ios

# Or restart WDA
./installer/run_wda.sh
```

---

### macOS Specific Issues

#### "Developer Tools Access" Prompt
**Symptom:** Repeated password prompts for developer tools

**Solution:**
```bash
# Grant terminal access to developer tools
sudo DevToolsSecurity -enable

# Add your user to developer group
sudo dscl . append /Groups/_developer GroupMembership $(whoami)
```

#### Catalina/Big Sur Security
**Symptom:** "Operation not permitted" errors

**Solution:**
1. System Preferences > Security & Privacy > Privacy
2. Select "Developer Tools" from left sidebar
3. Check Terminal.app or your terminal emulator
4. Select "Accessibility" and do the same

---

### iOS Specific Issues

#### iOS 16+ Developer Mode
**Symptom:** WDA won't install on iOS 16 or later

**Solution:**
1. On device: Settings > Privacy & Security > Developer Mode
2. Toggle "Developer Mode" ON
3. Device will restart
4. Confirm enabling Developer Mode after restart
5. Retry WDA installation

#### iOS Version Too Old
**Symptom:** WDA fails to install on iOS 12 or earlier

**Solution:**
- Framework requires iOS 13.0 or later
- Update device to iOS 13+ if possible
- Or use older version of WebDriverAgent (not recommended)

---

## Debug Mode

### Enable Verbose Logging

**In Python Scripts:**
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

**Check WDA Logs:**
```bash
# WDA logs appear in terminal where run_wda.sh is running
# Look for error messages or warnings
```

### Test Individual Components

**Test Device Connection:**
```bash
python3 -c "from core.device_manager import DeviceManager; dm = DeviceManager(); print(dm.get_device_info())"
```

**Test WDA Connection:**
```bash
curl http://localhost:8100/status
```

**Test UI Hierarchy:**
```bash
curl http://localhost:8100/source
```

---

## Still Having Issues?

### Collect Debug Information

```bash
# System info
sw_vers

# Xcode version
xcodebuild -version

# Python version
python3 --version

# Device info
idevice_id -l
ideviceinfo | grep -E "ProductVersion|ProductType"

# WDA status
curl http://localhost:8100/status

# Framework status
./ios
ios> info
```

### Reset Everything

If all else fails, complete reset:

```bash
# 1. Kill all processes
pkill -f WebDriverAgent
sudo killall -9 usbmuxd

# 2. Disconnect device

# 3. Restart Mac (optional but often helps)

# 4. Reconnect device

# 5. Rebuild WDA
./installer/build_wda_now.sh

# 6. Start WDA
./installer/run_wda.sh

# 7. Launch shell
./ios
```

---

## Quick Diagnostic Checklist

- [ ] Device connected via USB
- [ ] Device unlocked
- [ ] Device trusted computer
- [ ] Developer mode enabled (iOS 16+)
- [ ] WDA running (`curl http://localhost:8100/status`)
- [ ] `idevice_id -l` shows device
- [ ] Python 3.8+ installed
- [ ] All dependencies installed (`pip3 list`)
- [ ] Scripts are executable (`chmod +x`)
- [ ] Apple ID added to Xcode
- [ ] Device auto-lock disabled

If all checkboxes are checked and still having issues, see "Collect Debug Information" above.
