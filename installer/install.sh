#!/bin/bash

##############################################################################
# iOS Automation Framework - Master Installer
# This script automates the complete setup of the iOS automation environment
##############################################################################

set -e  # Exit on error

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

# Install Homebrew if not present
install_homebrew() {
    print_header "Installing Homebrew"

    if command -v brew &> /dev/null; then
        log_info "Homebrew already installed"
        brew --version
    else
        log_info "Installing Homebrew..."
        /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

        # Add Homebrew to PATH for Apple Silicon Macs
        if [[ $(uname -m) == "arm64" ]]; then
            echo 'eval "$(/opt/homebrew/bin/brew shellenv)"' >> ~/.zprofile
            eval "$(/opt/homebrew/bin/brew shellenv)"
        fi

        log_success "Homebrew installed"
    fi
}

# Install system dependencies
install_system_dependencies() {
    print_header "Installing System Dependencies"

    log_info "Installing libimobiledevice (iOS device communication)..."
    brew install libimobiledevice

    log_info "Installing ideviceinstaller (App installation)..."
    brew install ideviceinstaller

    log_info "Installing ios-deploy (App deployment)..."
    brew install ios-deploy

    log_info "Installing carthage (Dependency manager)..."
    brew install carthage

    log_info "Installing jq (JSON processor)..."
    brew install jq

    log_info "Installing Node.js (for Appium)..."
    brew install node

    log_success "System dependencies installed"
}

# Check Xcode installation
check_xcode() {
    print_header "Checking Xcode"

    if xcodebuild -version &> /dev/null; then
        local xcode_version=$(xcodebuild -version | grep Xcode | cut -d ' ' -f2)
        log_success "Xcode $xcode_version found"

        # Accept Xcode license
        if ! sudo xcodebuild -license check &> /dev/null; then
            log_warning "Xcode license not accepted"
            sudo xcodebuild -license accept
            log_success "Xcode license accepted"
        fi

        # Install Command Line Tools
        xcode-select --install 2>/dev/null || log_info "Command Line Tools already installed"

    else
        log_error "Xcode not found. Please install Xcode from the App Store"
        log_error "Visit: https://apps.apple.com/us/app/xcode/id497799835"
        exit 1
    fi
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
    python3 -m pip install --upgrade pip

    # Install virtualenv
    log_info "Installing virtualenv..."
    python3 -m pip install virtualenv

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

# Setup WebDriverAgent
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
    ./Scripts/bootstrap.sh

    log_success "WebDriverAgent setup complete"
    cd - > /dev/null
}

# Install Python dependencies
install_python_dependencies() {
    print_header "Installing Python Dependencies"

    cd "$(dirname "$0")/.."

    if [ -f "requirements.txt" ]; then
        log_info "Installing Python packages..."
        python3 -m pip install -r requirements.txt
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

    if [ ! -f "$config_file" ]; then
        log_info "Creating default configuration..."
        cat > "$config_file" << 'EOF'
# iOS Automation Framework Configuration

# WebDriverAgent Settings
wda:
  bundle_id: "com.facebook.WebDriverAgentRunner"
  port: 8100
  local_port: 8100
  connection_timeout: 60
  command_timeout: 120

# Device Settings
device:
  install_timeout: 180
  launch_timeout: 30
  implicit_wait: 10

# Appium Settings
appium:
  host: "127.0.0.1"
  port: 4723

# Logging
logging:
  level: "INFO"
  format: "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# Paths
paths:
  wda_path: "~/.ios_automation/WebDriverAgent"
  screenshots: "./screenshots"
  logs: "./logs"
  apps: "./apps"
EOF
        log_success "Configuration created at: $config_file"
    else
        log_info "Configuration already exists"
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
✅ iOS Automation Framework is now installed!

📱 Next Steps:

1. Connect your iOS device via USB

2. Trust the computer on your device when prompted

3. List connected devices:
   python3 -m cli.ios_cli devices

4. Setup code signing (one-time per device):
   python3 -m cli.ios_cli setup-device --udid <your-device-udid>

5. Start WebDriverAgent:
   python3 -m cli.ios_cli start-wda --udid <your-device-udid>

6. Run your first automation:
   python3 -m cli.ios_cli tap --x 100 --y 200 --udid <your-device-udid>

📚 For more information:
   - Read README.md
   - Check examples/ directory
   - Run: python3 -m cli.ios_cli --help

🎯 Optional: Add to PATH
   echo 'export PATH="$PATH:'"$(pwd)/bin"'"' >> ~/.zshrc
   source ~/.zshrc
   # Then you can use: ios-cli devices

Happy Automating! 🚀
EOF
}

# Main installation flow
main() {
    print_header "iOS Automation Framework Installer"

    log_info "Starting installation..."
    log_info "This may take 10-20 minutes depending on your internet connection"
    echo ""

    check_macos
    check_macos_version
    install_homebrew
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
