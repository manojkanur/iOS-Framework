#!/bin/bash
# Quick test of user's coordinates

echo "Testing your coordinates: (96, 622)"
echo ""

python3 << 'EOF'
import requests
import time

WDA_URL = "http://localhost:8100"

# Connect
print("🔌 Connecting...")
payload = {"capabilities": {"alwaysMatch": {}}}
resp = requests.post(f"{WDA_URL}/session", json=payload, timeout=10)
data = resp.json()
session_id = data.get("sessionId") or data.get("value", {}).get("sessionId")
print(f"✅ Connected: {session_id[:8]}...\n")

# Launch Settings
print("📱 Opening Settings...")
launch = {"bundleId": "com.apple.Preferences"}
requests.post(f"{WDA_URL}/session/{session_id}/wda/apps/launch", json=launch, timeout=10)
time.sleep(2)
print("✅ Settings opened\n")

# Tap at user's coordinates
print("👆 Tapping at (96, 622)...")
tap_payload = {
    "actions": [{
        "type": "pointer",
        "id": "finger1",
        "parameters": {"pointerType": "touch"},
        "actions": [
            {"type": "pointerMove", "duration": 0, "x": 96, "y": 622},
            {"type": "pointerDown", "button": 0},
            {"type": "pause", "duration": 100},
            {"type": "pointerUp", "button": 0}
        ]
    }]
}

resp = requests.post(f"{WDA_URL}/session/{session_id}/actions", json=tap_payload, timeout=5)

if resp.status_code == 200:
    print("✅ TAP SUCCESSFUL!")
    print("\n👀 Check your iPhone - did it tap the right element?")
else:
    print(f"❌ Failed: {resp.status_code}")

time.sleep(2)

# Take screenshot
print("\n📸 Taking screenshot...")
ss_resp = requests.get(f"{WDA_URL}/session/{session_id}/screenshot", timeout=10)
if ss_resp.status_code == 200:
    import base64
    img_data = ss_resp.json().get("value", "")
    with open("after_tap.png", "wb") as f:
        f.write(base64.b64decode(img_data))
    print("💾 Screenshot saved: after_tap.png")

print("\n✅ Test complete!")
EOF
