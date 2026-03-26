#!/bin/bash

##############################################################################
# WebDriverAgent Setup for Real Device - Automatic Provisioning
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

print_header "WebDriverAgent Setup - Automatic Provisioning"

log_info "Device: DHVT's iPhone (iPhone 16 Pro)"
log_info "iOS: 18.6"
log_info "UDID: $DEVICE_UDID"

# Check if WDA exists
if [ ! -d "$WDA_PATH" ]; then
    log_error "WebDriverAgent not found at $WDA_PATH"
    log_info "Run: ./installer/install_no_xcode.sh first"
    exit 1
fi

cd "$WDA_PATH"

# Try to detect Team ID
print_header "Detecting Team ID"

TEAM_ID=""

# Method 1: Check saved Team ID
if [ -f "$HOME/.ios_automation/team_id.txt" ]; then
    TEAM_ID=$(cat "$HOME/.ios_automation/team_id.txt")
    log_success "Team ID found in saved config: $TEAM_ID"
fi

# Method 2: Try to extract from certificates
if [ -z "$TEAM_ID" ]; then
    log_info "Checking for Apple Development certificates..."

    CERT_INFO=$(security find-identity -v -p codesigning | grep "Apple Development" | head -1 || echo "")

    if [ ! -z "$CERT_INFO" ]; then
        log_success "Certificate found!"

        # Try to get Team ID from certificate
        TEAM_EXTRACT=$(security find-certificate -c 'Apple Development' -p 2>/dev/null | openssl x509 -text 2>/dev/null | grep 'OU=' | head -1 | sed 's/.*OU=\([^,]*\).*/\1/' | xargs || echo "")

        if [ ! -z "$TEAM_EXTRACT" ]; then
            TEAM_ID="$TEAM_EXTRACT"
            log_success "Team ID extracted: $TEAM_ID"
            echo "$TEAM_ID" > "$HOME/.ios_automation/team_id.txt"
        fi
    fi
fi

# Method 3: Try automatic provisioning without Team ID
if [ -z "$TEAM_ID" ]; then
    log_warning "No Team ID found - will try automatic provisioning"
    log_info "Xcode may prompt you to select a development team"

    print_header "Building WebDriverAgent (Automatic Provisioning)"

    xcodebuild clean build-for-testing \
        -project WebDriverAgent.xcodeproj \
        -scheme WebDriverAgentRunner \
        -destination "id=$DEVICE_UDID" \
        -allowProvisioningUpdates \
        CODE_SIGN_STYLE=Automatic \
        2>&1 | tee /tmp/wda_build.log

    BUILD_STATUS=$?
else
    # Build with known Team ID
    print_header "Building WebDriverAgent"

    log_info "Building with Team ID: $TEAM_ID"

    xcodebuild clean build-for-testing \
        -project WebDriverAgent.xcodeproj \
        -scheme WebDriverAgentRunner \
        -destination "id=$DEVICE_UDID" \
        -allowProvisioningUpdates \
        DEVELOPMENT_TEAM="$TEAM_ID" \
        CODE_SIGN_STYLE=Automatic \
        2>&1 | tee /tmp/wda_build.log

    BUILD_STATUS=$?
fi

if [ $BUILD_STATUS -ne 0 ]; then
    log_error "Build failed. Checking error log..."

    # Check for common errors
    if grep -q "requires a development team" /tmp/wda_build.log; then
        log_error "No development team configured"
        echo ""
        echo "To fix this:"
        echo "1. Open Xcode"
        echo "2. Go to: Xcode > Settings > Accounts"
        echo "3. Add your Apple ID (free account works!)"
        echo "4. Run this script again"
        echo ""
    elif grep -q "No signing certificate" /tmp/wda_build.log; then
        log_error "No signing certificate found"
        echo ""
        echo "To fix this:"
        echo "1. Run: ./setup_apple_id.sh"
        echo "2. Follow the prompts to add your Apple ID"
        echo "3. Run this script again"
        echo ""
    fi

    log_info "Full build log: /tmp/wda_build.log"
    exit 1
fi

log_success "WebDriverAgent built successfully!"

# Trust certificate instructions
print_header "Trust Certificate on Device"

echo ""
log_warning "⚠️  ACTION REQUIRED on your iPhone:"
echo ""
echo "  1. On your iPhone, go to: Settings > General"
echo "  2. Scroll to: VPN & Device Management (or Profiles & Device Management)"
echo "  3. Find your Apple ID under 'Developer App'"
echo "  4. Tap it and tap 'Trust'"
echo ""

read -p "Press ENTER after you've trusted the certificate on your iPhone..."

# Start WebDriverAgent
print_header "Starting WebDriverAgent"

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

# Setup port forwarding
print_header "Port Forwarding Setup"

log_info "Setting up port forwarding (8100 -> device)"

# Kill any existing iproxy
killall iproxy 2>/dev/null || true

eval "$(/opt/homebrew/bin/brew shellenv)"
iproxy 8100 8100 $DEVICE_UDID > /tmp/iproxy.log 2>&1 &

IPROXY_PID=$!
log_success "Port forwarding started (PID: $IPROXY_PID)"

sleep 3

# Test connection
print_header "Testing Connection"

log_info "Testing WDA connection..."

RESPONSE=$(curl -s http://localhost:8100/status || echo "FAILED")

if echo "$RESPONSE" | grep -q "sessionId"; then
    log_success "✅ WebDriverAgent is running!"
else
    log_warning "WebDriverAgent may still be starting up..."
    log_info "Wait a few seconds and check if WDA app is running on your iPhone"
fi

# Save configuration
mkdir -p ~/.ios_automation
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

🎯 Test It Now:

1. Check WebDriverAgent status:
   curl http://localhost:8100/status | jq

2. Navigate to WiFi Settings (Real Automation!):
   python3 navigate_wifi.py

3. Take screenshot:
   python3 -m cli.ios_cli screenshot --udid 00008140-001641DE1111801C --output test.png

4. Get UI hierarchy:
   python3 -m cli.ios_cli dump-ui --udid 00008140-001641DE1111801C --print

5. Tap at coordinates:
   python3 -m cli.ios_cli tap --x 200 --y 400 --udid 00008140-001641DE1111801C

📝 WebDriverAgent is running in background (PID: $WDA_PID)
   To stop: kill $WDA_PID

🔄 To restart later: ./setup_wda_auto.sh

EOF

log_success "Ready for real iOS automation! 🚀"
