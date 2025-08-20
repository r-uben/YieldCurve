#!/bin/bash

# US Treasury Yield Curve Auto-Update Script
# Runs weekly to fetch latest data from Federal Reserve

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
LOG_DIR="$PROJECT_DIR/logs"
LOG_FILE="$LOG_DIR/yield_curve_update_$(date +%Y%m%d_%H%M%S).log"
POETRY_BIN="$HOME/.local/bin/poetry"

# Create log directory if it doesn't exist
mkdir -p "$LOG_DIR"

# Function to log messages
log_message() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" | tee -a "$LOG_FILE"
}

# Start logging
log_message "=========================================="
log_message "Starting US Treasury Yield Curve Update"
log_message "=========================================="

# Change to project directory
cd "$PROJECT_DIR" || {
    log_message "ERROR: Failed to change to project directory: $PROJECT_DIR"
    exit 1
}

# Check if poetry is available
if [ -f "$POETRY_BIN" ]; then
    POETRY_CMD="$POETRY_BIN"
elif command -v poetry &> /dev/null; then
    POETRY_CMD="poetry"
else
    log_message "ERROR: Poetry not found. Please install Poetry first."
    exit 1
fi

log_message "Using Poetry at: $POETRY_CMD"
log_message "Project directory: $PROJECT_DIR"

# Run the update
log_message "Fetching latest yield curve data..."
if $POETRY_CMD run download-yield-curve >> "$LOG_FILE" 2>&1; then
    log_message "SUCCESS: Yield curve data updated successfully"
    
    # Get statistics from DuckDB
    STATS=$($POETRY_CMD run python -c "
import duckdb
conn = duckdb.connect('data/yields.duckdb', read_only=True)
count = conn.execute('SELECT COUNT(DISTINCT date) FROM yields').fetchone()[0]
latest = conn.execute('SELECT MAX(date) FROM yields').fetchone()[0]
print(f'Total dates: {count}, Latest: {latest}')
conn.close()
" 2>/dev/null)
    
    log_message "Database stats: $STATS"
else
    log_message "ERROR: Failed to update yield curve data"
    exit 1
fi

# Clean up old logs (keep last 10)
log_message "Cleaning up old log files..."
ls -t "$LOG_DIR"/*.log 2>/dev/null | tail -n +11 | xargs -r rm -f

# Clean up old data versions (keep last 20)
log_message "Cleaning up old data versions..."
$POETRY_CMD run python -c "
from src.yield_curve.storage import YieldCurveStorage
from pathlib import Path
storage = YieldCurveStorage(Path('data'))
storage.cleanup_old_versions(keep_last=20)
print('Old versions cleaned up')
" >> "$LOG_FILE" 2>&1

log_message "Update completed successfully"
log_message "=========================================="

# Send notification (optional - macOS only)
if [[ "$OSTYPE" == "darwin"* ]]; then
    osascript -e 'display notification "Yield curve data has been updated" with title "Treasury Yield Update" sound name "Glass"' 2>/dev/null
fi

exit 0