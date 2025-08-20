#!/bin/bash

# Setup cron job for weekly yield curve updates
# Run every Friday at 6:00 PM (after market close)

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
UPDATE_SCRIPT="$SCRIPT_DIR/auto_update.sh"

echo "Setting up weekly yield curve update..."

# Check if update script exists
if [ ! -f "$UPDATE_SCRIPT" ]; then
    echo "Error: Update script not found at $UPDATE_SCRIPT"
    exit 1
fi

# Create the cron job entry
# Runs every Friday at 6:00 PM
CRON_ENTRY="0 18 * * 5 $UPDATE_SCRIPT"

# Check if cron job already exists
if crontab -l 2>/dev/null | grep -q "$UPDATE_SCRIPT"; then
    echo "Cron job already exists. Updating..."
    # Remove existing entry
    crontab -l 2>/dev/null | grep -v "$UPDATE_SCRIPT" | crontab -
fi

# Add the new cron job
(crontab -l 2>/dev/null; echo "$CRON_ENTRY") | crontab -

echo "Cron job installed successfully!"
echo "Schedule: Every Friday at 6:00 PM"
echo ""
echo "Current cron jobs:"
crontab -l | grep yield

echo ""
echo "To view all cron jobs: crontab -l"
echo "To remove this cron job: crontab -l | grep -v 'auto_update.sh' | crontab -"
echo "To edit cron jobs: crontab -e"