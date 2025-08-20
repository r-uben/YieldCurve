# 📈 US Treasury Yield Curve Data Pipeline

[![Python](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![Poetry](https://img.shields.io/badge/poetry-1.0+-green.svg)](https://python-poetry.org/)
[![Data Source](https://img.shields.io/badge/data-Federal%20Reserve-navy.svg)](https://www.federalreserve.gov/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A sophisticated data pipeline for downloading, cleaning, and analyzing US Treasury yield curve data from the Federal Reserve Economic Data (FRED) system. Features beautiful Zen-inspired terminal aesthetics, automated weekly updates, and both wide and long format data storage.

## ✨ Features

- **🔄 Automated Data Collection**: Weekly downloads from Federal Reserve website
- **🧹 Data Cleaning**: Intelligent interpolation and missing value handling
- **📊 Yield Spreads**: Automatic calculation of key spreads (10Y-2Y, 30Y-5Y)
- **💾 Dual Storage**: CSV files for compatibility + DuckDB for analytics
- **📁 Version Control**: Historical data versioning with automatic cleanup
- **🎨 Beautiful Aesthetics**: Zen-style progress bars and elegant output
- **🔁 Long Format**: Tidy data structure for modern data analysis
- **⏰ Background Updates**: Automated weekly updates via cron or launchd

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd YieldCurve

# Install dependencies with Poetry
poetry install
```

### Basic Usage

```bash
# Download and process latest data
poetry run download-yield-curve

# Skip download, process existing data
poetry run download-yield-curve --skip-download

# Alternative commands
poetry run update-yield-curve
poetry run fetch-yields
```

## 📦 Data Structure

```
data/
├── yields.csv           # Latest yields (wide format)
├── spreads.csv          # Latest spreads only
├── yields.duckdb        # DuckDB database (long format)
├── raw/                 # Original Fed CSV files
├── yields/
│   └── versions/        # Historical yield versions
└── spreads/
    └── versions/        # Historical spread versions
```

### Wide Format (CSV)
Traditional format with dates as rows and maturities as columns:
```
Date        | 1Y    | 2Y    | 3Y    | ... | 30Y
------------|-------|-------|-------|-----|------
2025-08-15  | 3.91  | 3.73  | 3.69  | ... | 4.45
```

### Long Format (DuckDB)
Modern tidy format optimized for analysis:
```sql
date       | maturity | maturity_value | maturity_unit | yield
-----------|----------|----------------|---------------|-------
2025-08-15 | 1Y       | 1.0            | Y             | 3.91
2025-08-15 | 2Y       | 2.0            | Y             | 3.73
```

## 🔧 Configuration

### Command Line Options

```bash
poetry run download-yield-curve [OPTIONS]

Options:
  --raw-dir PATH        Directory for raw CSV files (default: data/raw)
  --data-dir PATH       Directory for all data files (default: data)
  --skip-download       Skip download, use existing raw file
  --input-file PATH     Specific raw CSV file to process
  --style STYLE         Visual style: zen, mount_fuji, sakura (default: zen)
```

## 📊 Data Analysis

### Using DuckDB

```python
import duckdb
import pandas as pd

# Connect to database
conn = duckdb.connect('data/yields.duckdb', read_only=True)

# Get latest yields
latest = conn.execute("SELECT * FROM latest_yields").df()

# Get yield curve for specific date
curve = conn.execute("""
    SELECT * FROM yields 
    WHERE date = '2025-08-15'
    ORDER BY maturity_value
""").df()

# Get 10Y-2Y spread history
spread = conn.execute("SELECT * FROM spread_10y_2y").df()

# Get data in wide format
wide = conn.execute("SELECT * FROM yields_wide").df()
```

### Available Views

- `latest_yields` - Most recent yield curve
- `yields_wide` - Pivot table (wide format)
- `spread_10y_2y` - 10Y-2Y spread time series
- `yield_curve_summary` - Database statistics

## 🤖 Automation

Set up automated weekly updates (Fridays at 6:00 PM):

### macOS (Recommended)
```bash
./scripts/setup_launchd.sh
```

### Linux/macOS Alternative
```bash
./scripts/setup_cron.sh
```

### Manual Update
```bash
./scripts/auto_update.sh
```

See [AUTOMATION.md](AUTOMATION.md) for detailed automation documentation.

## 🎨 Visual Design

The pipeline features beautiful terminal output with:

- **Zen Progress Bars**: Minimalist circle indicators
- **Color Themes**: Subtle, harmonious color schemes
- **Haiku Messages**: Poetic completion notifications
- **Artistic Banners**: Beautiful ASCII headers
- **Decorative Elements**: Seasonal visual symbols

Example output:
```
～～～～～～～～～～～～～～～～～～～～～～～～～～～～～～
        US Treasury Yield Curve Pipeline
     Federal Reserve Data Processing System
～～～～～～～～～～～～～～～～～～～～～～～～～～～～～～

[●●●●●●●●○○○○○○○○] 50.0% [2/4] Processing...

🌸 Pipeline Completed Successfully 🌸

    Data flows like water
    Through pipes of code and logic
    Clean yields emerge now
```

## 📁 Project Structure

```
YieldCurve/
├── src/yield_curve/
│   ├── scraper.py       # Web scraping module
│   ├── cleaner.py       # Data cleaning and processing
│   ├── storage.py       # Storage and versioning system
│   └── aesthetics.py    # Beautiful output formatting
├── mains/
│   └── download_and_clean.py  # Main orchestration script
├── scripts/
│   ├── auto_update.sh   # Automated update script
│   ├── setup_cron.sh    # Cron job installer
│   └── setup_launchd.sh # macOS launchd installer
├── data/                # Data storage directory
├── logs/                # Update logs
└── pyproject.toml       # Poetry configuration
```

## 🔍 Key Components

### YieldCurveScraper
Downloads CSV data from the Federal Reserve website with progress tracking.

### YieldCurveCleaner
- Cleans raw data (handles missing values, interpolation)
- Extracts key maturities (1M, 3M, 6M, 1Y, 2Y, 3Y, 5Y, 7Y, 10Y, 20Y, 30Y)
- Calculates yield spreads

### YieldCurveStorage
- Manages versioning system
- Converts between wide and long formats
- Maintains DuckDB database
- Handles automatic cleanup of old versions

### AestheticOutput
Beautiful terminal output with progress bars and decorative elements.

## 📈 Data Details

- **Source**: Federal Reserve Economic Data (FRED)
- **Frequency**: Daily observations
- **History**: 1961 to present
- **Maturities**: 1M, 3M, 6M, 1Y, 2Y, 3Y, 5Y, 7Y, 10Y, 20Y, 30Y
- **Spreads**: 10Y-2Y (recession indicator), 30Y-5Y, 5Y-3M

## 🛠️ Development

### Requirements
- Python 3.9+
- Poetry for dependency management
- ~100MB disk space for data storage

### Dependencies
- `pandas`: Data manipulation
- `numpy`: Numerical operations
- `requests`: HTTP requests
- `beautifulsoup4`: Web scraping
- `duckdb`: Analytical database
- `lxml`: XML/HTML processing

## 📝 License

MIT License

Copyright (c) 2024 Rubén Fernández-Fuertes

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

## 👤 Author

**Rubén Fernández-Fuertes**

- Email: fernandezfuertesruben@gmail.com
- GitHub: [@your-github-username](https://github.com/your-github-username)

## 📊 Sample Queries

```sql
-- Get current yield curve shape
SELECT maturity, yield 
FROM latest_yields 
ORDER BY maturity_value;

-- Find inverted yield curves (2Y > 10Y)
SELECT date, 
       (SELECT yield FROM yields WHERE date = y.date AND maturity = '2Y') as yield_2y,
       (SELECT yield FROM yields WHERE date = y.date AND maturity = '10Y') as yield_10y
FROM (SELECT DISTINCT date FROM yields) y
WHERE yield_2y > yield_10y
ORDER BY date DESC
LIMIT 10;

-- Average yields by year
SELECT 
    YEAR(date) as year,
    maturity,
    AVG(yield) as avg_yield
FROM yields
WHERE maturity IN ('2Y', '10Y', '30Y')
GROUP BY YEAR(date), maturity
ORDER BY year DESC, maturity_value;
```

---

*Built with Zen aesthetics and ❤️ for clean data*