#!/bin/bash

##############################################################################
# Start iOS Interactive Shell
##############################################################################

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'

log_info() { echo -e "${BLUE}[INFO]${NC} $1"; }
log_success() { echo -e "${GREEN}[✓]${NC} $1"; }
log_warning() { echo -e "${YELLOW}[!]${NC} $1"; }
log_error() { echo -e "${RED}[✗]${NC} $1"; }

DEVICE_UDID="00008140-001641DE1111801C"

echo ""
echo -e "${CYAN}╔═══════════════════════════════════════════════╗${NC}"
echo -e "${CYAN}║     Starting iOS Interactive Shell           ║${NC}"
echo -e "${CYAN}╚═══════════════════════════════════════════════╝${NC}"
echo ""

# Step 1: Check if WebDriverAgent is built
log_info "Checking WebDriverAgent..."

WDA_PATH="$HOME/.ios_automation/WebDriverAgent"
if [ ! -d "$WDA_PATH" ]; then
    log_error "WebDriverAgent not found"
    exit 1
fi

# Step 2: Check if device is connected
log_info "Checking device connection..."

eval "$(/opt/homebrew/bin/brew shellenv)"

if idevice_id -l | grep -q "$DEVICE_UDID"; then
    log_success "Device connected: $DEVICE_UDID"
else
    log_error "Device not connected"
    log_info "Please connect your iPhone via USB"
    exit 1
fi

# Step 3: Check if WebDriverAgent is running
log_info "Checking WebDriverAgent status..."

if curl -s http://localhost:8100/status > /dev/null 2>&1; then
    log_success "WebDriverAgent is running!"
else
    log_warning "WebDriverAgent is not running"
    echo ""
    echo -e "${YELLOW}To start WebDriverAgent:${NC}"
    echo ""
    echo -e "  1. In ${CYAN}Xcode${NC}, select ${GREEN}WebDriverAgentRunner${NC} target"
    echo -e "  2. Select your ${GREEN}iPhone${NC} as destination"
    echo -e "  3. Press ${GREEN}Command+U${NC} (Product > Test)"
    echo -e "  4. Wait for app to launch on iPhone (black screen is OK)"
    echo ""
    echo -e "${YELLOW}Or run from terminal:${NC}"
    echo ""
    echo -e "  ${CYAN}cd ~/.ios_automation/WebDriverAgent${NC}"
    echo -e "  ${CYAN}xcodebuild test-without-building \\${NC}"
    echo -e "    ${CYAN}-project WebDriverAgent.xcodeproj \\${NC}"
    echo -e "    ${CYAN}-scheme WebDriverAgentRunner \\${NC}"
    echo -e "    ${CYAN}-destination 'id=$DEVICE_UDID' &${NC}"
    echo ""

    read -p "Press ENTER after WebDriverAgent is running on your iPhone..."
fi

# Step 4: Setup port forwarding
log_info "Setting up port forwarding..."

# Kill existing iproxy
killall iproxy 2>/dev/null || true
sleep 1

# Start iproxy
iproxy -u $DEVICE_UDID 8100:8100 > /tmp/iproxy.log 2>&1 &
IPROXY_PID=$!

sleep 2

if ps -p $IPROXY_PID > /dev/null 2>&1; then
    log_success "Port forwarding active (PID: $IPROXY_PID)"
else
    log_warning "iproxy may not be running"
fi

# Step 5: Test connection
log_info "Testing connection..."

MAX_RETRIES=3
RETRY=0
CONNECTED=false

while [ $RETRY -lt $MAX_RETRIES ]; do
    if curl -s http://localhost:8100/status > /dev/null 2>&1; then
        log_success "Connection OK!"
        CONNECTED=true
        break
    fi
    RETRY=$((RETRY + 1))
    if [ $RETRY -lt $MAX_RETRIES ]; then
        log_info "Retrying... ($RETRY/$MAX_RETRIES)"
        sleep 2
    fi
done

if [ "$CONNECTED" != true ]; then
    log_error "Cannot connect to WebDriverAgent"
    log_info "Make sure WebDriverAgent app is running on your iPhone"
    exit 1
fi

# Step 6: Launch shell
echo ""
log_success "Everything ready!"
echo ""
echo -e "${GREEN}Starting iOS Interactive Shell...${NC}"
echo ""

python3 ios_shell.py

# Cleanup
log_info "Cleaning up..."
kill $IPROXY_PID 2>/dev/null || true

echo ""
log_success "Session ended. Goodbye! 👋"
echo ""
