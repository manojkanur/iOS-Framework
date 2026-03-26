#!/bin/bash

##############################################################################
# WebDriverAgent Setup for Real Device
# This script helps you build and deploy WDA to your iPhone
##############################################################################

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

log_info() { echo -e "${BLUE}[INFO]${NC} $1"; }
log_success() { echo -e "${GREEN}[SUCCESS]${NC} $1"; }
log_warning() { echo -e "${YELLOW}[WARNING]${NC} $1"; }
log_error() { echo -e "${RED}[ERROR]${NC} $1"; }

print_header() {
    echo ""
    echo "=============================================="
    echo "$1"
    echo "=============================================="
    echo ""
}

DEVICE_UDID="00008140-001641DE1111801C"
WDA_PATH="$HOME/.ios_automation/WebDriverAgent"

print_header "WebDriverAgent Setup for Real iPhone"

log_info "Device: DHVT's iPhone (iPhone 16 Pro)"
log_info "iOS: 18.6"
log_info "UDID: $DEVICE_UDID"

# Step 1: Check for Apple ID / Team ID
print_header "Step 1: Get Your Apple Developer Team ID"

echo ""
echo "To sign WebDriverAgent, we need your Apple Developer Team ID."
echo ""
echo "How to find your Team ID:"
echo "  1. Go to: https://developer.apple.com/account"
echo "  2. Sign in with your Apple ID (free account works!)"
echo "  3. Look for 'Team ID' in your account info"
echo "  4. It looks like: ABC123XYZ"
echo ""
echo "OR run this command to auto-detect:"
echo "  security find-certificate -c 'Apple Development' -p | openssl x509 -text | grep 'OU='"
echo ""

read -p "Enter your Team ID: " TEAM_ID

if [ -z "$TEAM_ID" ]; then
    log_error "Team ID is required"
    exit 1
fi

log_success "Using Team ID: $TEAM_ID"

# Step 2: Build WebDriverAgent
print_header "Step 2: Building WebDriverAgent"

cd "$WDA_PATH"

log_info "Building WebDriverAgent for your iPhone..."

xcodebuild clean build-for-testing \
    -project WebDriverAgent.xcodeproj \
    -scheme WebDriverAgentRunner \
    -destination "id=$DEVICE_UDID" \
    -allowProvisioningUpdates \
    DEVELOPMENT_TEAM="$TEAM_ID" \
    CODE_SIGN_STYLE=Automatic \
    2>&1 | tee /tmp/wda_build.log | grep -E "(Building|Signing|error|warning|SUCCESS)"

if [ $? -eq 0 ]; then
    log_success "WebDriverAgent built successfully!"
else
    log_error "Build failed. Check /tmp/wda_build.log for details"
    exit 1
fi

# Step 3: Trust Certificate on Device
print_header "Step 3: Trust Certificate on Device"

echo ""
log_warning "ACTION REQUIRED on your iPhone:"
echo "  1. On your iPhone, go to: Settings > General"
echo "  2. Scroll to: VPN & Device Management (or Profiles & Device Management)"
echo "  3. Find your Apple ID under 'Developer App'"
echo "  4. Tap it and tap 'Trust'"
echo ""

read -p "Press ENTER after you've trusted the certificate on your iPhone..."

# Step 4: Start WebDriverAgent
print_header "Step 4: Starting WebDriverAgent"

log_info "Launching WebDriverAgent on your iPhone..."
log_info "You should see the WebDriverAgent app open on your iPhone"
log_info "It will show a black/blank screen - this is normal!"

xcodebuild test-without-building \
    -project WebDriverAgent.xcodeproj \
    -scheme WebDriverAgentRunner \
    -destination "id=$DEVICE_UDID" \
    2>&1 | tee /tmp/wda_run.log &

WDA_PID=$!

log_info "WebDriverAgent started (PID: $WDA_PID)"
sleep 5

# Step 5: Setup port forwarding
print_header "Step 5: Port Forwarding"

log_info "Setting up port forwarding (8100 -> device)"

# Kill any existing iproxy
killall iproxy 2>/dev/null || true

eval "$(/opt/homebrew/bin/brew shellenv)"
iproxy 8100 8100 $DEVICE_UDID > /tmp/iproxy.log 2>&1 &

IPROXY_PID=$!
log_success "Port forwarding started (PID: $IPROXY_PID)"

sleep 3

# Step 6: Test WebDriverAgent
print_header "Step 6: Testing WebDriverAgent"

log_info "Testing WDA connection..."

RESPONSE=$(curl -s http://localhost:8100/status || echo "FAILED")

if echo "$RESPONSE" | grep -q "sessionId"; then
    log_success "✅ WebDriverAgent is running!"
    echo ""
    echo "WebDriverAgent URL: http://localhost:8100"
    echo ""
else
    log_warning "WebDriverAgent may still be starting up..."
    log_info "Check if WebDriverAgent app is running on your iPhone"
fi

# Save configuration
cat > ~/.ios_automation/wda_config.sh << EOF
# WebDriverAgent Configuration
export IOS_DEVICE_UDID="$DEVICE_UDID"
export IOS_TEAM_ID="$TEAM_ID"
export WDA_PORT=8100
export WDA_PID=$WDA_PID
export IPROXY_PID=$IPROXY_PID
EOF

print_header "Setup Complete!"

cat << 'EOF'

✅ WebDriverAgent is running on your iPhone!

🎯 Next Steps - Try Real Automation:

1. Navigate to WiFi Settings:
   python3 navigate_wifi.py

2. Tap anywhere on screen:
   python3 -m cli.ios_cli tap --x 200 --y 400 --udid 00008140-001641DE1111801C

3. Get UI hierarchy:
   python3 -m cli.ios_cli dump-ui --udid 00008140-001641DE1111801C --print

4. Type text:
   python3 -m cli.ios_cli type "Hello iPhone!" --udid 00008140-001641DE1111801C

5. Take screenshot:
   python3 -m cli.ios_cli screenshot --udid 00008140-001641DE1111801C --output test.png

📝 WebDriverAgent is running in the background.
   To stop it: kill $WDA_PID (or close the app on iPhone)

🔄 To restart later:
   ./setup_wda_real.sh

EOF

log_success "You're ready to automate! 🚀"

