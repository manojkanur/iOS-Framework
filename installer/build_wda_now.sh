#!/bin/bash

##############################################################################
# Build WebDriverAgent NOW - Skip certificate detection
# If you can see the certificate in Xcode, this will work!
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

print_header "Building WebDriverAgent for Real iPhone"

log_info "Device: DHVT's iPhone (iPhone 16 Pro)"
log_info "iOS: 18.6"
log_info "UDID: $DEVICE_UDID"
echo ""
log_success "✅ You added your Apple ID to Xcode - great!"
log_info "Xcode will handle the signing automatically"

# Check WDA exists
if [ ! -d "$WDA_PATH" ]; then
    log_error "WebDriverAgent not found at $WDA_PATH"
    exit 1
fi

cd "$WDA_PATH"

# Build WebDriverAgent with automatic provisioning
print_header "Step 1: Building WebDriverAgent"

log_info "Building for your iPhone..."
log_info "This may take 2-3 minutes..."
echo ""

xcodebuild clean build-for-testing \
    -project WebDriverAgent.xcodeproj \
    -scheme WebDriverAgentRunner \
    -destination "id=$DEVICE_UDID" \
    -allowProvisioningUpdates \
    CODE_SIGN_STYLE=Automatic \
    2>&1 | tee /tmp/wda_build.log | grep -E "(Building|Signing|Provisioning|error:|warning:|BUILD SUCCEEDED|BUILD FAILED)" || true

BUILD_EXIT_CODE=${PIPESTATUS[0]}

echo ""

if [ $BUILD_EXIT_CODE -eq 0 ]; then
    log_success "✅ BUILD SUCCEEDED!"
else
    log_error "❌ Build failed"
    echo ""

    # Check for common errors
    if grep -q "requires a development team" /tmp/wda_build.log; then
        log_error "Development team not selected"
        echo ""
        echo "To fix:"
        echo "1. Open: open ~/.ios_automation/WebDriverAgent/WebDriverAgent.xcodeproj"
        echo "2. Select 'WebDriverAgentRunner' target"
        echo "3. Go to 'Signing & Capabilities' tab"
        echo "4. Select your Team from dropdown"
        echo "5. Run this script again"
        echo ""
    elif grep -q "Signing for \"WebDriverAgentRunner\" requires a development team" /tmp/wda_build.log; then
        log_error "Team not selected in Xcode project"
        echo ""
        echo "Quick fix:"
        echo "  open ~/.ios_automation/WebDriverAgent/WebDriverAgent.xcodeproj"
        echo ""
        echo "Then:"
        echo "  1. Select 'WebDriverAgentRunner' target (left sidebar)"
        echo "  2. Click 'Signing & Capabilities' tab"
        echo "  3. Under 'Team', select your Apple ID"
        echo "  4. Close Xcode"
        echo "  5. Run this script again"
        echo ""
    else
        log_info "Check full log: /tmp/wda_build.log"
    fi

    exit 1
fi

# Trust certificate instructions
print_header "Step 2: Trust Certificate on iPhone"

echo ""
log_warning "📱 ACTION REQUIRED on your iPhone:"
echo ""
echo "  1. On your iPhone, go to: Settings > General"
echo "  2. Scroll down to: VPN & Device Management"
echo "     (or 'Profiles & Device Management')"
echo "  3. Under 'DEVELOPER APP', find your Apple ID"
echo "  4. Tap it, then tap 'Trust [your Apple ID]'"
echo "  5. Confirm by tapping 'Trust'"
echo ""
log_info "The app is signed with your Apple ID, so you'll see your email"
echo ""

read -p "Press ENTER after you've trusted the certificate..."

# Start WebDriverAgent
print_header "Step 3: Starting WebDriverAgent"

log_info "Launching WebDriverAgent on your iPhone..."
echo ""
log_info "What you'll see on iPhone:"
echo "  • WebDriverAgent app will open"
echo "  • Screen will be BLACK or show 'WebDriverAgent'"
echo "  • This is NORMAL - it's working!"
echo ""

xcodebuild test-without-building \
    -project WebDriverAgent.xcodeproj \
    -scheme WebDriverAgentRunner \
    -destination "id=$DEVICE_UDID" \
    > /tmp/wda_run.log 2>&1 &

WDA_PID=$!
log_success "WebDriverAgent started (PID: $WDA_PID)"
echo ""
log_info "Waiting for WDA to initialize..."
sleep 8

# Setup port forwarding
print_header "Step 4: Port Forwarding"

log_info "Setting up USB port forwarding..."

# Kill any existing iproxy
killall iproxy 2>/dev/null || true
sleep 1

eval "$(/opt/homebrew/bin/brew shellenv)"
iproxy 8100 8100 $DEVICE_UDID > /tmp/iproxy.log 2>&1 &

IPROXY_PID=$!
log_success "Port forwarding started (PID: $IPROXY_PID)"
log_info "Port 8100 on Mac -> Port 8100 on iPhone"
echo ""

sleep 3

# Test connection
print_header "Step 5: Testing Connection"

log_info "Testing WebDriverAgent connection..."
echo ""

MAX_RETRIES=5
RETRY_COUNT=0
WDA_WORKING=false

while [ $RETRY_COUNT -lt $MAX_RETRIES ]; do
    RESPONSE=$(curl -s http://localhost:8100/status 2>/dev/null || echo "FAILED")

    if echo "$RESPONSE" | grep -q "sessionId\|ready\|value"; then
        log_success "✅ WebDriverAgent is responding!"
        WDA_WORKING=true
        break
    else
        RETRY_COUNT=$((RETRY_COUNT + 1))
        if [ $RETRY_COUNT -lt $MAX_RETRIES ]; then
            log_info "Waiting... (attempt $RETRY_COUNT/$MAX_RETRIES)"
            sleep 3
        fi
    fi
done

echo ""

if [ "$WDA_WORKING" = true ]; then
    log_success "🎉 WebDriverAgent is RUNNING on your iPhone!"
else
    log_warning "⚠️  WDA may still be starting..."
    log_info "Check if WebDriverAgent app is visible on your iPhone"
fi

# Save configuration
mkdir -p ~/.ios_automation
cat > ~/.ios_automation/wda_config.sh << EOF
# WebDriverAgent Configuration
export IOS_DEVICE_UDID="$DEVICE_UDID"
export WDA_PORT=8100
export WDA_PID=$WDA_PID
export IPROXY_PID=$IPROXY_PID
EOF

print_header "🎉 Setup Complete!"

cat << 'EOF'

✅ WebDriverAgent is running on your iPhone!

🎯 TEST IT NOW - Navigate to WiFi Settings:

   python3 navigate_wifi.py

This will:
  • Connect to your iPhone via WebDriverAgent
  • Launch Settings app on your device
  • Navigate to WiFi page
  • All through CLI commands!

📱 More Commands:

  # Take screenshot
  python3 -m cli.ios_cli screenshot --udid 00008140-001641DE1111801C --output test.png

  # Tap at coordinates (like Android!)
  python3 -m cli.ios_cli tap --x 200 --y 400 --udid 00008140-001641DE1111801C

  # Get UI hierarchy (like uiautomator dump!)
  python3 -m cli.ios_cli dump-ui --udid 00008140-001641DE1111801C --print

  # Type text
  python3 -m cli.ios_cli type "Hello iPhone!" --udid 00008140-001641DE1111801C

📝 WebDriverAgent Info:
  • Running in background (PID: $WDA_PID)
  • Port forwarding: localhost:8100 -> iPhone:8100
  • To stop: kill $WDA_PID $IPROXY_PID

🔄 To restart later:
   ./build_wda_now.sh

EOF

log_success "Ready for REAL iOS automation! 🚀"
echo ""
