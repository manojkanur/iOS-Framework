#!/bin/bash

##############################################################################
# Add Apple ID to Xcode - Interactive Guide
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

print_header "Apple ID Setup for iOS Automation"

echo ""
log_info "To automate iOS devices, you need to add your Apple ID to Xcode."
log_info "This allows Xcode to sign apps that run on your iPhone."
echo ""

print_header "Step 1: Add Apple ID to Xcode"

cat << 'EOF'
📱 Follow these steps in Xcode:

1. Open Xcode (click the Xcode icon in Applications or Dock)

2. Go to: Xcode > Settings (or Preferences) > Accounts

3. Click the '+' button in bottom-left corner

4. Select "Apple ID" and click "Continue"

5. Enter your Apple ID credentials:
   - Email: your@email.com
   - Password: your Apple ID password

6. After signing in, you should see your account listed

7. Click on your Apple ID, then click "Manage Certificates..."

8. Click the '+' button and select "Apple Development"

9. Close the preferences window

EOF

read -p "Press ENTER after you've added your Apple ID in Xcode..."

# Verify certificate
print_header "Step 2: Verify Certificate"

log_info "Checking for Apple Development certificate..."

if security find-identity -v -p codesigning | grep -q "Apple Development"; then
    log_success "✅ Apple Development certificate found!"

    # Get Team ID
    TEAM_INFO=$(security find-certificate -c 'Apple Development' -p | openssl x509 -text 2>/dev/null | grep 'OU=' | head -1)

    if [ ! -z "$TEAM_INFO" ]; then
        TEAM_ID=$(echo "$TEAM_INFO" | sed 's/.*OU=\([^,]*\).*/\1/' | xargs)
        log_success "Team ID detected: $TEAM_ID"

        # Save for later use
        echo "$TEAM_ID" > ~/.ios_automation/team_id.txt
        log_success "Team ID saved to ~/.ios_automation/team_id.txt"
    fi
else
    log_warning "⚠️  Certificate not found yet"
    log_info "Please make sure you completed all steps above"
    log_info "Then run this script again"
    exit 1
fi

print_header "Setup Complete!"

cat << 'EOF'

✅ Apple ID configured successfully!

🎯 Next Step: Build WebDriverAgent

Run this command:
  ./setup_wda_real.sh

EOF

log_success "You're ready to build WebDriverAgent! 🚀"
