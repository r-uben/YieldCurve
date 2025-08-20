#!/usr/bin/env python3

import sys
from pathlib import Path
import logging
import argparse
from datetime import datetime
import time

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.yield_curve.scraper import YieldCurveScraper
from src.yield_curve.cleaner import YieldCurveCleaner
from src.yield_curve.aesthetics import AestheticOutput, Colors, Symbols

# Suppress default logging for cleaner output
logging.basicConfig(level=logging.WARNING)
logger = logging.getLogger(__name__)


def main():
    parser = argparse.ArgumentParser(description='Download and clean US Treasury Yield Curve data')
    parser.add_argument('--raw-dir', type=Path, default=Path('data/raw'),
                        help='Directory to save raw CSV files (default: data/raw)')
    parser.add_argument('--data-dir', type=Path, default=Path('data'),
                        help='Directory to save all data files (default: data)')
    parser.add_argument('--skip-download', action='store_true',
                        help='Skip download and use existing raw file')
    parser.add_argument('--input-file', type=Path,
                        help='Path to existing raw CSV file (if skipping download)')
    parser.add_argument('--style', choices=['zen', 'mount_fuji', 'sakura'], default='zen',
                        help='Visual style for output (default: zen)')
    
    args = parser.parse_args()
    
    try:
        # Display banner
        AestheticOutput.create_banner(
            "US Treasury Yield Curve Pipeline",
            "Federal Reserve Data Processing System",
            style=args.style
        )
        
        if not args.skip_download:
            # Download section
            AestheticOutput.create_section("Phase 1: Data Acquisition", "box")
            
            scraper = YieldCurveScraper()
            raw_file = scraper.get_latest_data(args.raw_dir)
            
            if not raw_file:
                AestheticOutput.print_status("Failed to download data", "error")
                AestheticOutput.create_completion_message(success=False)
                return 1
                
            print()  # Add spacing
        else:
            if not args.input_file:
                raw_files = list(args.raw_dir.glob("yield_curve_*.csv"))
                if not raw_files:
                    AestheticOutput.print_status("No raw files found and --input-file not specified", "error")
                    AestheticOutput.create_completion_message(success=False)
                    return 1
                raw_file = max(raw_files, key=lambda p: p.stat().st_mtime)
                AestheticOutput.print_status(f"Using existing file: {raw_file.name}", "info")
            else:
                raw_file = args.input_file
                if not raw_file.exists():
                    AestheticOutput.print_status(f"Input file not found: {raw_file}", "error")
                    AestheticOutput.create_completion_message(success=False)
                    return 1
                AestheticOutput.print_status(f"Using specified file: {raw_file.name}", "info")
                    
        # Processing section
        AestheticOutput.create_section("Phase 2: Data Processing", "box")
        
        cleaner = YieldCurveCleaner()
        output_files = cleaner.process_file(raw_file, args.data_dir)
        
        print()  # Add spacing
        
        # Display file tree with new structure
        AestheticOutput.print_tree([
            ("data/", "Data directory"),
            ("├─ yields.csv", "Latest yield curves"),
            ("├─ spreads.csv", "Latest spreads"),
            ("├─ yields.duckdb", "DuckDB database"),
            ("├─ raw/", "Downloaded CSV files"),
            (f"│   └─ {raw_file.name}", "Raw data from Fed"),
            ("├─ yields/", "Yield curve data"),
            ("│   └─ versions/", "Historical versions"),
            ("└─ spreads/", "Spread data"),
            ("    └─ versions/", "Historical versions"),
        ], "Output Structure")
        
        # Success message
        AestheticOutput.create_completion_message(success=True)
        
        return 0
        
    except Exception as e:
        AestheticOutput.print_status(f"Pipeline failed: {e}", "error")
        AestheticOutput.create_completion_message(success=False)
        return 1


if __name__ == "__main__":
    sys.exit(main())