import pandas as pd
import numpy as np
from pathlib import Path
from typing import Optional, Dict, List
import logging
from datetime import datetime
from .aesthetics import AestheticOutput, Colors, Symbols, ZenProgress
from .storage import YieldCurveStorage

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class YieldCurveCleaner:
    
    def __init__(self):
        self.maturities = ['1M', '3M', '6M', '1Y', '2Y', '3Y', '5Y', '7Y', '10Y', '20Y', '30Y']
        
    def load_raw_data(self, file_path: Path) -> pd.DataFrame:
        try:
            AestheticOutput.print_status(f"Loading data: {file_path.name}", "processing")
            df = pd.read_csv(file_path, skiprows=9)
            AestheticOutput.print_status(f"Loaded {len(df):,} observations", "success")
            return df
        except Exception as e:
            AestheticOutput.print_status(f"Error loading data: {e}", "error")
            raise
            
    def clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        AestheticOutput.print_status("Starting data cleaning process", "processing")
        
        df = df.copy()
        
        # Process dates
        progress = ZenProgress(5, "Cleaning")
        progress.update(1, "Processing dates")
        
        if 'Date' in df.columns:
            df['Date'] = pd.to_datetime(df['Date'])
            df = df.set_index('Date')
        elif df.index.name != 'Date':
            AestheticOutput.print_status("Date column not found, parsing first column", "warning", 4)
            df.iloc[:, 0] = pd.to_datetime(df.iloc[:, 0])
            df = df.set_index(df.columns[0])
            
        # Convert to numeric
        progress.update(1, "Converting to numeric")
        numeric_columns = df.select_dtypes(include=[np.number]).columns.tolist()
        if not numeric_columns:
            for col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
                
        # Handle infinities
        progress.update(1, "Handling infinities")
        df = df.replace([np.inf, -np.inf], np.nan)
        
        # Fill missing values
        progress.update(1, "Filling missing values")
        missing_before = df.isnull().sum().sum()
        df = df.interpolate(method='linear', limit_direction='both')
        missing_after = df.isnull().sum().sum()
        
        # Drop empty rows
        progress.update(1, "Finalizing")
        df = df.dropna(how='all')
        
        AestheticOutput.print_status(f"Cleaned {missing_before - missing_after:,} missing values", "success", 4)
        AestheticOutput.print_status(f"Final shape: {df.shape[0]:,} rows × {df.shape[1]} columns", "success", 4)
        
        return df
        
    def extract_key_maturities(self, df: pd.DataFrame) -> pd.DataFrame:
        AestheticOutput.print_status("Extracting key maturity columns", "processing")
        
        available_cols = []
        column_mapping = {}
        found_maturities = []
        missing_maturities = []
        
        for maturity in self.maturities:
            found = False
            for col in df.columns:
                col_upper = str(col).upper()
                if maturity in col_upper:
                    available_cols.append(col)
                    column_mapping[col] = maturity
                    found_maturities.append(maturity)
                    found = True
                    break
                    
                maturity_years = maturity.replace('Y', '').replace('M', '')
                if maturity.endswith('Y') and f"SVENY{maturity_years.zfill(2)}" in col_upper:
                    available_cols.append(col)
                    column_mapping[col] = maturity
                    found_maturities.append(maturity)
                    found = True
                    break
                elif maturity.endswith('M'):
                    months = int(maturity_years)
                    if months == 1 and "SVENY0.08" in col_upper:
                        available_cols.append(col)
                        column_mapping[col] = maturity
                        found_maturities.append(maturity)
                        found = True
                        break
                    elif months == 3 and "SVENY0.25" in col_upper:
                        available_cols.append(col)
                        column_mapping[col] = maturity
                        found_maturities.append(maturity)
                        found = True
                        break
                    elif months == 6 and "SVENY0.5" in col_upper:
                        available_cols.append(col)
                        column_mapping[col] = maturity
                        found_maturities.append(maturity)
                        found = True
                        break
                        
            if not found:
                missing_maturities.append(maturity)
                
        if available_cols:
            df_subset = df[available_cols].copy()
            df_subset = df_subset.rename(columns=column_mapping)
            
            AestheticOutput.print_status(f"Found {len(found_maturities)} maturities: {', '.join(found_maturities)}", "success", 4)
            if missing_maturities:
                AestheticOutput.print_status(f"Missing: {', '.join(missing_maturities)}", "warning", 4)
            
            return df_subset
        else:
            AestheticOutput.print_status("No standard maturity columns found, using all numeric columns", "warning", 4)
            return df
            
    def calculate_spreads(self, df: pd.DataFrame) -> pd.DataFrame:
        AestheticOutput.print_status("Calculating yield spreads", "processing")
        df = df.copy()
        
        spreads_added = []
        
        if '10Y' in df.columns and '2Y' in df.columns:
            df['10Y-2Y_spread'] = df['10Y'] - df['2Y']
            spreads_added.append("10Y-2Y")
            
        if '30Y' in df.columns and '5Y' in df.columns:
            df['30Y-5Y_spread'] = df['30Y'] - df['5Y']
            spreads_added.append("30Y-5Y")
            
        if '5Y' in df.columns and '3M' in df.columns:
            df['5Y-3M_spread'] = df['5Y'] - df['3M']
            spreads_added.append("5Y-3M")
            
        if spreads_added:
            AestheticOutput.print_status(f"Added spreads: {', '.join(spreads_added)}", "success", 4)
        else:
            AestheticOutput.print_status("No spreads calculated (missing required maturities)", "warning", 4)
            
        return df
        
    def save_cleaned_data(self, df: pd.DataFrame, output_dir: Path = Path("data")) -> Dict[str, Path]:
        """
        Save cleaned data using the new storage system.
        Returns dict with paths to saved files.
        """
        AestheticOutput.create_section("Saving Data", "simple")
        
        storage = YieldCurveStorage(output_dir)
        
        # Convert to long format
        yields_long, spreads_long = storage.convert_to_long_format(df)
        
        # For CSV files, keep wide format for backward compatibility
        # But save long format to DuckDB for better querying
        spread_columns = [col for col in df.columns if 'spread' in col.lower()]
        yield_columns = [col for col in df.columns if col not in spread_columns]
        yields_wide = df[yield_columns].copy()
        spreads_wide = df[spread_columns].copy() if spread_columns else pd.DataFrame()
        
        # Save wide format CSVs with versioning
        yield_paths = storage.save_with_versioning(yields_wide, "yields")
        
        spread_paths = {}
        if not spreads_wide.empty and len(spreads_wide.columns) > 0:
            spread_paths = storage.save_with_versioning(spreads_wide, "spreads")
        
        # Save long format to DuckDB for better analytics
        metadata = {
            "source": "Federal Reserve",
            "last_updated": datetime.now().isoformat(),
            "observations": len(df),
            "unique_dates": yields_long['date'].nunique(),
            "maturities": list(yields_long['maturity'].unique())
        }
        storage.save_to_duckdb(yields_long, spreads_long, metadata)
        
        # Get storage statistics
        stats = storage.get_storage_stats()
        AestheticOutput.print_status(f"Total versions stored: {stats['yields_versions']} yields, {stats['spreads_versions']} spreads", "info", 4)
        
        return {
            "yields": yield_paths.get("latest"),
            "spreads": spread_paths.get("latest"),
            "database": storage.db_path
        }
        
    def get_summary_stats(self, df: pd.DataFrame) -> Dict:
        stats = {
            'start_date': str(df.index.min()),
            'end_date': str(df.index.max()),
            'num_observations': len(df),
            'columns': list(df.columns),
            'missing_values': df.isnull().sum().to_dict(),
            'basic_stats': df.describe().to_dict()
        }
        return stats
        
    def process_file(self, input_file: Path, output_dir: Path = Path("data")) -> Dict[str, Path]:
        df = self.load_raw_data(input_file)
        df = self.clean_data(df)
        df = self.extract_key_maturities(df)
        df = self.calculate_spreads(df)
        
        stats = self.get_summary_stats(df)
        
        # Display statistics
        AestheticOutput.print_stats({
            'Start Date': stats['start_date'][:10],
            'End Date': stats['end_date'][:10],
            'Observations': stats['num_observations'],
            'Columns': len(stats['columns']),
            'Missing Values': sum(stats['missing_values'].values())
        }, "Data Summary")
        
        output_files = self.save_cleaned_data(df, output_dir)
        return output_files