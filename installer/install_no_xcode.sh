#!/bin/bash

##############################################################################
# iOS Automation Framework - Installer (Works without full Xcode)
# This version continues with Command Line Tools only
##############################################################################

set -e  # Exit on error

# Add Homebrew to PATH
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Logging functions
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_header() {
    echo ""
    echo "=============================================="
    echo "$1"
    echo "=============================================="
    echo ""
}

# Check if running on macOS
check_macos() {
    if [[ "$OSTYPE" != "darwin"* ]]; then
        log_error "This framework requires macOS. Current OS: $OSTYPE"
        exit 1
    fi
    log_success "Running on macOS"
}

# Check macOS version
check_macos_version() {
    local version=$(sw_vers -productVersion)
    local major_version=$(echo "$version" | cut -d '.' -f 1)

    if [[ $major_version -lt 10 ]]; then
        log_error "macOS 10.15 (Catalina) or later required. Current: $version"
        exit 1
    fi
    log_success "macOS version: $version"
}

# Check Xcode (optional)
check_xcode() {
    print_header "Checking Xcode / Command Line Tools"

    # Check for xcodebuild (full Xcode)
    if xcodebuild -version &> /dev/null 2>&1; then
        local xcode_version=$(xcodebuild -version 2>/dev/null | grep Xcode | cut -d ' ' -f2 || echo "Unknown")
        if [[ "$xcode_version" != "Unknown" ]]; then
            log_success "Xcode $xcode_version found"
        else
            log_warning "Command Line Tools found (not full Xcode)"
            log_info "Full Xcode is recommended for WebDriverAgent building"
            log_info "You can install later from: https://apps.apple.com/us/app/xcode/id497799835"
        fi
    else
        log_warning "Xcode not found"
        log_info "Checking for Command Line Tools..."

        # Check for Command Line Tools
        if xcode-select -p &> /dev/null; then
            log_success "Command Line Tools installed at: $(xcode-select -p)"
            log_info "This is sufficient for basic automation"
            log_warning "For WebDriverAgent, install full Xcode later"
        else
            log_info "Installing Command Line Tools..."
            xcode-select --install
            log_info "Please complete the installation and re-run this script"
            exit 0
        fi
    fi
}

# Install system dependencies
install_system_dependencies() {
    print_header "Installing System Dependencies"

    log_info "Installing libimobiledevice (iOS device communication)..."
    brew install libimobiledevice || log_warning "libimobiledevice may already be installed"

    log_info "Installing ideviceinstaller (App installation)..."
    brew install ideviceinstaller || log_warning "ideviceinstaller may already be installed"

    log_info "Installing ios-deploy (App deployment)..."
    brew install ios-deploy || log_warning "ios-deploy may already be installed"

    log_info "Installing carthage (Dependency manager)..."
    brew install carthage || log_warning "carthage may already be installed"

    log_info "Installing jq (JSON processor)..."
    brew install jq || log_warning "jq may already be installed"

    log_info "Installing Node.js (for Appium)..."
    brew install node || log_warning "node may already be installed"

    log_success "System dependencies installed"
}

# Setup Python environment
setup_python() {
    print_header "Setting up Python Environment"

    # Check Python version
    if command -v python3 &> /dev/null; then
        local python_version=$(python3 --version | cut -d ' ' -f2)
        log_success "Python $python_version found"
    else
        log_info "Installing Python via Homebrew..."
        brew install python3
    fi

    # Upgrade pip
    log_info "Upgrading pip..."
    python3 -m pip install --upgrade pip --user

    log_success "Python environment ready"
}

# Install Appium
install_appium() {
    print_header "Installing Appium"

    if command -v appium &> /dev/null; then
        log_info "Appium already installed"
        appium --version
    else
        log_info "Installing Appium globally..."
        npm install -g appium

        log_info "Installing Appium XCUITest driver..."
        appium driver install xcuitest

        log_success "Appium installed"
    fi
}

# Setup WebDriverAgent (optional)
setup_webdriveragent() {
    print_header "Setting up WebDriverAgent"

    local wda_dir="$HOME/.ios_automation/WebDriverAgent"

    if [ -d "$wda_dir" ]; then
        log_info "WebDriverAgent directory exists"
    else
        log_info "Cloning WebDriverAgent..."
        mkdir -p "$HOME/.ios_automation"
        git clone https://github.com/appium/WebDriverAgent.git "$wda_dir"
    fi

    cd "$wda_dir"

    log_info "Fetching WebDriverAgent dependencies..."
    ./Scripts/bootstrap.sh || log_warning "Bootstrap may have had issues"

    log_warning "WebDriverAgent cloned but NOT built (requires full Xcode)"
    log_info "To build WDA later: Open ~/.ios_automation/WebDriverAgent/WebDriverAgent.xcodeproj in Xcode"

    cd - > /dev/null
}

# Install Python dependencies
install_python_dependencies() {
    print_header "Installing Python Dependencies"

    cd "$(dirname "$0")/.."

    if [ -f "requirements.txt" ]; then
        log_info "Installing Python packages..."
        python3 -m pip install -r requirements.txt --user
        log_success "Python dependencies installed"
    else
        log_warning "requirements.txt not found"
    fi
}

# Create configuration
create_config() {
    print_header "Creating Configuration"

    local config_dir="$(dirname "$0")/../config"
    local config_file="$config_dir/config.yaml"

    if [ -f "$config_file" ]; then
        log_info "Configuration already exists"
    else
        log_warning "config.yaml not found, but should exist"
    fi
}

# Create helper scripts
create_helper_scripts() {
    print_header "Creating Helper Scripts"

    local bin_dir="$(dirname "$0")/../bin"
    mkdir -p "$bin_dir"

    # Create ios_cli wrapper
    cat > "$bin_dir/ios-cli" << 'EOF'
#!/bin/bash
# iOS Automation Framework CLI Wrapper

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

cd "$PROJECT_ROOT"
python3 -m cli.ios_cli "$@"
EOF

    chmod +x "$bin_dir/ios-cli"
    log_success "Helper scripts created"
}

# Final setup instructions
print_final_instructions() {
    print_header "Installation Complete!"

    cat << 'EOF'
✅ iOS Automation Framework dependencies installed!

📱 Current Status:

  ✅ libimobiledevice installed (device communication)
  ✅ Python packages installed
  ✅ Appium installed
  ⚠️  WebDriverAgent cloned but not built (needs full Xcode)

📱 Next Steps:

1. Verify installation:
   python3 verify_setup.py

2. Test basic commands:
   python3 -m cli.ios_cli --help

3. For device automation (requires full Xcode):
   a. Install Xcode from App Store (10+ GB download)
   b. Open WebDriverAgent in Xcode:
      open ~/.ios_automation/WebDriverAgent/WebDriverAgent.xcodeproj
   c. Build and sign WebDriverAgent
   d. Run: ./installer/setup_signing.sh

4. Connect your iOS device via USB

5. List connected devices:
   python3 -m cli.ios_cli devices

6. Basic operations (may work without WDA):
   python3 -m cli.ios_cli screenshot --udid <udid> --output test.png

🎯 Optional: Install full Xcode for complete functionality
   - Download from: https://apps.apple.com/us/app/xcode/id497799835
   - Size: ~10-15 GB
   - Required for: WebDriverAgent building, full automation

📚 For more information:
   - Read README.md
   - Check INSTALL_DEPENDENCIES.md
   - Run: python3 demo_framework.py

Happy Automating! 🚀
EOF
}

# Main installation flow
main() {
    print_header "iOS Automation Framework Installer (No Xcode Required)"

    log_info "Starting installation..."
    log_info "This version works with Command Line Tools only"
    echo ""

    check_macos
    check_macos_version
    check_xcode
    install_system_dependencies
    setup_python
    install_appium
    setup_webdriveragent
    install_python_dependencies
    create_config
    create_helper_scripts

    print_final_instructions
}

# Run main installation
main "$@"
