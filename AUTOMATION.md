# Automated Weekly Yield Curve Updates

This system automatically downloads and updates US Treasury yield curve data from the Federal Reserve every week.

## 📅 Schedule
- **Frequency**: Every Friday at 6:00 PM (after market close)
- **Source**: Federal Reserve Economic Data
- **Storage**: CSV files with versioning + DuckDB database

## 🚀 Quick Setup

### Option 1: macOS Launch Agent (Recommended for Mac)
```bash
./scripts/setup_launchd.sh
```

### Option 2: Cron Job (Linux/Mac)
```bash
./scripts/setup_cron.sh
```

## 📁 Files Created

```
scripts/
├── auto_update.sh        # Main update script
├── setup_launchd.sh      # macOS Launch Agent installer
└── setup_cron.sh         # Cron job installer

logs/
└── yield_curve_update_*.log  # Update logs

com.treasury.yieldcurve.plist  # macOS Launch Agent config
```

## 🔧 Manual Operations

### Run Update Now
```bash
./scripts/auto_update.sh
```

### Check Status (macOS)
```bash
launchctl list | grep treasury
```

### View Logs
```bash
tail -f logs/yield_curve_update_*.log
```

### Stop Automation

**macOS Launch Agent:**
```bash
launchctl unload ~/Library/LaunchAgents/com.treasury.yieldcurve.plist
```

**Cron:**
```bash
crontab -l | grep -v 'auto_update.sh' | crontab -
```

## 📊 What Gets Updated

1. **Downloads** latest yield curve CSV from Fed
2. **Cleans** data (interpolates missing values)
3. **Calculates** yield spreads (10Y-2Y, 30Y-5Y)
4. **Saves** in both formats:
   - Wide format CSV for compatibility
   - Long format in DuckDB for analytics
5. **Maintains** version history (keeps last 20)
6. **Logs** all operations

## 🔔 Notifications

On macOS, you'll receive a notification when updates complete.

## 📈 Database Access

Query the DuckDB database:
```python
import duckdb
conn = duckdb.connect('data/yields.duckdb', read_only=True)

# Get latest yields
df = conn.execute("SELECT * FROM latest_yields").df()

# Get yield curve on specific date
df = conn.execute("""
    SELECT * FROM yields 
    WHERE date = '2025-08-15'
    ORDER BY maturity_value
""").df()

# Get 10Y-2Y spread history
df = conn.execute("SELECT * FROM spread_10y_2y").df()
```

## 🛠️ Troubleshooting

### Check if automation is running
```bash
# macOS
launchctl list | grep treasury

# Cron
crontab -l
```

### View recent logs
```bash
ls -la logs/
tail -100 logs/yield_curve_update_*.log
```

### Test update manually
```bash
poetry run download-yield-curve
```

### Permissions issues
Make sure scripts are executable:
```bash
chmod +x scripts/*.sh
```

## 📝 Customization

Edit `scripts/auto_update.sh` to:
- Change retention period (currently 20 versions)
- Modify log retention (currently 10 logs)
- Add email notifications
- Change data processing options