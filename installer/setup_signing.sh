#!/bin/bash

##############################################################################
# WebDriverAgent Code Signing Setup
# Automates the code signing process for WebDriverAgent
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

WDA_PATH="$HOME/.ios_automation/WebDriverAgent"
WDA_PROJECT="$WDA_PATH/WebDriverAgent.xcodeproj"

# Get Apple Developer Team ID
get_team_id() {
    echo ""
    log_info "To sign WebDriverAgent, we need your Apple Developer Team ID"
    echo ""
    echo "To find your Team ID:"
    echo "  1. Go to https://developer.apple.com/account"
    echo "  2. Sign in with your Apple ID (free account works!)"
    echo "  3. Look for 'Team ID' in your membership details"
    echo "  4. Or run: security find-certificate -c 'Apple Development' -p | openssl x509 -text | grep 'OU='"
    echo ""

    # Try to auto-detect Team ID
    local auto_team_id=$(security find-certificate -c "Apple Development" -p 2>/dev/null | \
                         openssl x509 -text 2>/dev/null | \
                         grep "OU=" | \
                         head -1 | \
                         sed 's/.*OU=\([^,]*\).*/\1/' | \
                         xargs)

    if [ -n "$auto_team_id" ]; then
        log_success "Auto-detected Team ID: $auto_team_id"
        read -p "Use this Team ID? (Y/n): " use_auto
        if [[ "$use_auto" != "n" && "$use_auto" != "N" ]]; then
            TEAM_ID="$auto_team_id"
            return
        fi
    fi

    read -p "Enter your Apple Developer Team ID: " TEAM_ID

    if [ -z "$TEAM_ID" ]; then
        log_error "Team ID is required"
        exit 1
    fi

    log_success "Using Team ID: $TEAM_ID"
}

# Get Bundle ID (optional, for unique signing)
get_bundle_id() {
    echo ""
    log_info "WebDriverAgent Bundle ID Configuration"
    echo ""
    echo "Default: com.facebook.WebDriverAgentRunner"
    echo "For multiple developers/machines, use unique IDs like:"
    echo "  com.yourcompany.WebDriverAgentRunner"
    echo ""

    read -p "Enter custom Bundle ID (or press Enter for default): " BUNDLE_ID

    if [ -z "$BUNDLE_ID" ]; then
        BUNDLE_ID="com.facebook.WebDriverAgentRunner"
    fi

    log_success "Using Bundle ID: $BUNDLE_ID"
}

# Update Xcode project with Team ID
update_xcode_project() {
    log_info "Configuring WebDriverAgent project..."

    cd "$WDA_PATH"

    # Use xcodebuild to set the development team
    xcodebuild -project "$WDA_PROJECT" \
               -target WebDriverAgentRunner \
               -configuration Debug \
               DEVELOPMENT_TEAM="$TEAM_ID" \
               CODE_SIGN_IDENTITY="Apple Development" \
               CODE_SIGN_STYLE=Automatic \
               PRODUCT_BUNDLE_IDENTIFIER="$BUNDLE_ID" \
               clean build-for-testing \
               2>&1 | tee /tmp/wda_build.log || {
        log_error "Build failed. Check /tmp/wda_build.log for details"
        exit 1
    }

    log_success "WebDriverAgent configured and built successfully"
}

# Save configuration for reuse
save_config() {
    local config_file="$HOME/.ios_automation/signing_config.sh"

    mkdir -p "$HOME/.ios_automation"

    cat > "$config_file" << EOF
# iOS Automation Framework - Code Signing Configuration
export IOS_TEAM_ID="$TEAM_ID"
export IOS_BUNDLE_ID="$BUNDLE_ID"
export WDA_PATH="$WDA_PATH"
EOF

    log_success "Configuration saved to: $config_file"
}

# Setup provisioning profiles
setup_provisioning() {
    log_info "Setting up provisioning profiles..."

    # Xcode will automatically create free provisioning profiles
    # when building with a development team

    log_success "Provisioning profiles will be created automatically during first build"
}

# Test signing setup
test_signing() {
    echo ""
    log_info "Testing code signing setup..."

    if xcodebuild -project "$WDA_PROJECT" \
                  -target WebDriverAgentRunner \
                  -showBuildSettings 2>&1 | grep -q "DEVELOPMENT_TEAM = $TEAM_ID"; then
        log_success "Code signing configured correctly"
    else
        log_warning "Code signing may need manual verification"
    fi
}

# Print device deployment instructions
print_device_instructions() {
    cat << 'EOF'

📱 Deploying WebDriverAgent to Device:

1. Connect your iOS device via USB

2. List devices:
   idevice_id -l

3. Get device UDID:
   ideviceinfo -k UniqueDeviceID

4. Deploy WebDriverAgent:
   python3 -m cli.ios_cli start-wda --udid <device-udid>

5. On device:
   - Go to Settings > General > VPN & Device Management
   - Trust your Apple ID developer certificate

6. Verify deployment:
   - WebDriverAgent app should launch on device
   - Terminal should show "WebDriverAgent started"

🔧 Troubleshooting:

- "No provisioning profiles found":
  Open WebDriverAgent.xcodeproj in Xcode and build manually once

- "Untrusted developer":
  Trust the certificate in device Settings

- "Code signing error":
  Verify Team ID is correct: security find-identity -v -p codesigning

EOF
}

# Main setup flow
main() {
    echo "=============================================="
    echo "WebDriverAgent Code Signing Setup"
    echo "=============================================="
    echo ""

    # Check if WDA exists
    if [ ! -d "$WDA_PATH" ]; then
        log_error "WebDriverAgent not found at: $WDA_PATH"
        log_error "Run ./install.sh first"
        exit 1
    fi

    # Check Xcode
    if ! command -v xcodebuild &> /dev/null; then
        log_error "Xcode not found. Please install Xcode from App Store"
        exit 1
    fi

    get_team_id
    get_bundle_id
    update_xcode_project
    save_config
    test_signing
    print_device_instructions

    log_success "Code signing setup complete!"
}

main "$@"
