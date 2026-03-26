#!/bin/bash

##############################################################################
# Run WebDriverAgent on iPhone
##############################################################################

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'

log_info() { echo -e "${BLUE}[*]${NC} $1"; }
log_success() { echo -e "${GREEN}[✓]${NC} $1"; }
log_error() { echo -e "${RED}[✗]${NC} $1"; }

DEVICE_UDID="00008140-001641DE1111801C"
WDA_PATH="$HOME/.ios_automation/WebDriverAgent"

echo ""
echo -e "${CYAN}═══════════════════════════════════════════════${NC}"
echo -e "${CYAN}   Starting WebDriverAgent on iPhone${NC}"
echo -e "${CYAN}═══════════════════════════════════════════════${NC}"
echo ""

# Check device
log_info "Checking device connection..."
eval "$(/opt/homebrew/bin/brew shellenv)"

if ! idevice_id -l | grep -q "$DEVICE_UDID"; then
    log_error "Device not connected"
    exit 1
fi

log_success "Device connected"

# Kill any existing WDA
log_info "Stopping any existing WebDriverAgent..."
killall xcodebuild 2>/dev/null || true
sleep 2

# Start WDA
log_info "Starting WebDriverAgent on iPhone..."
log_info "Keep your iPhone UNLOCKED"
echo ""

cd "$WDA_PATH"

xcodebuild test-without-building \
    -project WebDriverAgent.xcodeproj \
    -scheme WebDriverAgentRunner \
    -destination "id=$DEVICE_UDID" \
    2>&1 | tee /tmp/wda_run.log &

WDA_PID=$!
log_success "WebDriverAgent starting (PID: $WDA_PID)"
echo ""

# Wait and check
log_info "Waiting for app to launch on iPhone..."
echo -e "${YELLOW}  → You should see WebDriverAgent app open on iPhone${NC}"
echo -e "${YELLOW}  → Black/blank screen is NORMAL${NC}"
echo ""

sleep 15

# Check if still running
if ! ps -p $WDA_PID > /dev/null 2>&1; then
    log_error "WebDriverAgent process died"
    echo ""
    echo "Common issues:"
    echo "  1. Developer Mode not enabled (Settings → Privacy & Security)"
    echo "  2. iPhone is locked (keep it unlocked)"
    echo "  3. Certificate not trusted (Settings → General → VPN & Device Management)"
    echo ""
    echo "Check log: /tmp/wda_run.log"
    exit 1
fi

# Check if running on device
if grep -q "Developer Mode disabled" /tmp/wda_run.log; then
    log_error "Developer Mode is disabled!"
    echo ""
    echo "Enable Developer Mode:"
    echo "  1. iPhone: Settings → Privacy & Security → Developer Mode"
    echo "  2. Toggle ON"
    echo "  3. iPhone will restart (twice)"
    echo "  4. Run this script again"
    echo ""
    kill $WDA_PID 2>/dev/null || true
    exit 1
fi

log_success "WebDriverAgent is running on iPhone!"

# Setup port forwarding
log_info "Setting up port forwarding..."

killall iproxy 2>/dev/null || true
sleep 1

iproxy -u $DEVICE_UDID 8100:8100 > /tmp/iproxy.log 2>&1 &
IPROXY_PID=$!

sleep 3
log_success "Port forwarding active (PID: $IPROXY_PID)"

# Test connection
log_info "Testing connection..."
sleep 5

MAX_RETRIES=5
for i in $(seq 1 $MAX_RETRIES); do
    if curl -s http://localhost:8100/status > /dev/null 2>&1; then
        log_success "WebDriverAgent is responding!"
        break
    fi
    if [ $i -lt $MAX_RETRIES ]; then
        echo -e "${YELLOW}  Waiting... ($i/$MAX_RETRIES)${NC}"
        sleep 3
    fi
done

# Final status
echo ""
echo -e "${GREEN}═══════════════════════════════════════════════${NC}"
echo -e "${GREEN}   ✅ WebDriverAgent is RUNNING!${NC}"
echo -e "${GREEN}═══════════════════════════════════════════════${NC}"
echo ""

echo -e "${CYAN}Next Steps:${NC}"
echo ""
echo -e "  ${GREEN}1. Start iOS Shell:${NC}"
echo -e "     ${CYAN}./start_ios_shell.sh${NC}"
echo ""
echo -e "  ${GREEN}2. Or navigate to WiFi:${NC}"
echo -e "     ${CYAN}python3 navigate_wifi.py${NC}"
echo ""
echo -e "  ${GREEN}3. Or use CLI commands:${NC}"
echo -e "     ${CYAN}python3 -m cli.ios_cli tap --x 200 --y 400 --udid $DEVICE_UDID${NC}"
echo ""

echo -e "${YELLOW}Keep this terminal open (or run in background)${NC}"
echo -e "${YELLOW}WebDriverAgent PID: $WDA_PID${NC}"
echo -e "${YELLOW}iproxy PID: $IPROXY_PID${NC}"
echo ""

# Keep running
echo "Press Ctrl+C to stop WebDriverAgent"
echo ""

# Save PIDs
cat > ~/.ios_automation/wda_pids.sh << EOF
export WDA_PID=$WDA_PID
export IPROXY_PID=$IPROXY_PID
EOF

# Wait
wait $WDA_PID
