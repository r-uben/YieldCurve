#!/bin/bash

# Setup Launch Agent for macOS (alternative to cron)
# This is the preferred method for macOS

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
PLIST_FILE="$PROJECT_DIR/com.treasury.yieldcurve.plist"
LAUNCH_AGENTS_DIR="$HOME/Library/LaunchAgents"
INSTALLED_PLIST="$LAUNCH_AGENTS_DIR/com.treasury.yieldcurve.plist"

echo "Setting up macOS Launch Agent for weekly yield curve updates..."

# Check if plist exists
if [ ! -f "$PLIST_FILE" ]; then
    echo "Error: Launch Agent plist not found at $PLIST_FILE"
    exit 1
fi

# Create LaunchAgents directory if it doesn't exist
mkdir -p "$LAUNCH_AGENTS_DIR"

# Update the plist file with correct user path
sed "s/\$USER/$USER/g" "$PLIST_FILE" > "$PLIST_FILE.tmp"
mv "$PLIST_FILE.tmp" "$PLIST_FILE"

# Unload existing agent if it exists
if [ -f "$INSTALLED_PLIST" ]; then
    echo "Unloading existing Launch Agent..."
    launchctl unload "$INSTALLED_PLIST" 2>/dev/null
fi

# Copy the plist to LaunchAgents
cp "$PLIST_FILE" "$INSTALLED_PLIST"

# Load the new agent
echo "Loading Launch Agent..."
launchctl load "$INSTALLED_PLIST"

# Verify it's loaded
if launchctl list | grep -q "com.treasury.yieldcurve"; then
    echo "✓ Launch Agent installed successfully!"
    echo ""
    echo "Schedule: Every Friday at 6:00 PM"
    echo "Logs: $PROJECT_DIR/logs/"
    echo ""
    echo "Useful commands:"
    echo "  View status:  launchctl list | grep treasury"
    echo "  Unload:       launchctl unload ~/Library/LaunchAgents/com.treasury.yieldcurve.plist"
    echo "  Reload:       launchctl unload ~/Library/LaunchAgents/com.treasury.yieldcurve.plist && launchctl load ~/Library/LaunchAgents/com.treasury.yieldcurve.plist"
    echo "  Run now:      launchctl start com.treasury.yieldcurve"
else
    echo "⚠ Warning: Launch Agent may not have loaded correctly"
    echo "Check console logs for errors: Console.app → system.log"
fi