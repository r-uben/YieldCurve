import duckdb
import pandas as pd
from pathlib import Path
from typing import Optional, Dict, Tuple
from datetime import datetime
import shutil
from .aesthetics import AestheticOutput, Colors, Symbols


class YieldCurveStorage:
    """
    Manages storage of yield curve data with versioning.
    
    Structure:
    data/
    ├── yields.csv           # Latest yields (no spreads)
    ├── spreads.csv          # Latest spreads only
    ├── yields.duckdb        # DuckDB database with all data
    ├── yields/
    │   └── versions/        # Historical versions with timestamps
    │       └── yields_20250820_164040.csv
    └── spreads/
        └── versions/        # Historical spread versions
            └── spreads_20250820_164040.csv
    """
    
    def __init__(self, base_dir: Path = Path("data")):
        self.base_dir = base_dir
        self.yields_dir = base_dir / "yields"
        self.spreads_dir = base_dir / "spreads"
        self.yields_versions = self.yields_dir / "versions"
        self.spreads_versions = self.spreads_dir / "versions"
        self.db_path = base_dir / "yields.duckdb"
        
        # Create directory structure
        self._create_directories()
        
    def _create_directories(self):
        """Create the directory structure if it doesn't exist."""
        for dir_path in [self.yields_versions, self.spreads_versions]:
            dir_path.mkdir(parents=True, exist_ok=True)
            
    def convert_to_long_format(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        Convert wide format to long/tidy format.
        
        Returns:
        - yields_long: DataFrame with columns [date, maturity_value, maturity_unit, yield]
        - spreads_long: DataFrame with columns [date, spread_type, value]
        """
        # Separate yields and spreads
        spread_columns = [col for col in df.columns if 'spread' in col.lower()]
        yield_columns = [col for col in df.columns if col not in spread_columns]
        
        # Convert yields to long format
        yields_wide = df[yield_columns].copy()
        yields_long = yields_wide.reset_index().melt(
            id_vars=['Date'],
            var_name='maturity',
            value_name='yield'
        )
        yields_long.rename(columns={'Date': 'date'}, inplace=True)
        
        # Parse maturity into value and unit
        yields_long['maturity_value'] = yields_long['maturity'].str.extract(r'(\d+)').astype(float)
        yields_long['maturity_unit'] = yields_long['maturity'].str.extract(r'([MY])')
        
        # Convert months to years for consistency
        month_mask = yields_long['maturity_unit'] == 'M'
        yields_long.loc[month_mask, 'maturity_value'] = yields_long.loc[month_mask, 'maturity_value'] / 12
        yields_long.loc[month_mask, 'maturity_unit'] = 'Y'
        
        # Keep original maturity label for reference
        yields_long = yields_long[['date', 'maturity', 'maturity_value', 'maturity_unit', 'yield']]
        yields_long = yields_long.dropna(subset=['yield'])
        
        # Convert spreads to long format if they exist
        if spread_columns:
            spreads_wide = df[spread_columns].copy()
            spreads_long = spreads_wide.reset_index().melt(
                id_vars=['Date'],
                var_name='spread_type',
                value_name='value'
            )
            spreads_long.rename(columns={'Date': 'date'}, inplace=True)
            spreads_long = spreads_long.dropna(subset=['value'])
        else:
            spreads_long = pd.DataFrame(columns=['date', 'spread_type', 'value'])
            
        return yields_long, spreads_long
        
    def save_with_versioning(self, df: pd.DataFrame, data_type: str = "yields") -> Dict[str, Path]:
        """
        Save data with versioning system.
        
        Returns dict with paths to:
        - latest: The main file without timestamp
        - version: The versioned file with timestamp
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        if data_type == "yields":
            latest_path = self.base_dir / "yields.csv"
            version_path = self.yields_versions / f"yields_{timestamp}.csv"
        elif data_type == "spreads":
            latest_path = self.base_dir / "spreads.csv"
            version_path = self.spreads_versions / f"spreads_{timestamp}.csv"
        else:
            raise ValueError(f"Unknown data_type: {data_type}")
            
        # Save versioned file
        df.to_csv(version_path)
        AestheticOutput.print_status(f"Saved version: {version_path.name}", "success", 4)
        
        # Save/update latest file (without timestamp)
        df.to_csv(latest_path)
        AestheticOutput.print_status(f"Updated latest: {latest_path.name}", "success", 4)
        
        return {
            "latest": latest_path,
            "version": version_path
        }
        
    def save_to_duckdb(self, yields_long: pd.DataFrame, spreads_long: pd.DataFrame, 
                       metadata: Optional[Dict] = None) -> None:
        """
        Save long-format data to DuckDB with proper schema and versioning.
        """
        AestheticOutput.print_status("Saving to DuckDB database", "processing")
        
        conn = duckdb.connect(str(self.db_path))
        
        try:
            # Create or replace main tables with proper schema
            conn.execute("DROP TABLE IF EXISTS yields")
            conn.execute("""
                CREATE TABLE yields (
                    date DATE,
                    maturity VARCHAR,
                    maturity_value DOUBLE,
                    maturity_unit VARCHAR(1),
                    yield DOUBLE
                )
            """)
            
            # Insert yields data
            conn.execute("INSERT INTO yields SELECT * FROM yields_long")
            
            # Create spreads table if data exists
            if not spreads_long.empty:
                conn.execute("DROP TABLE IF EXISTS spreads")
                conn.execute("""
                    CREATE TABLE spreads (
                        date DATE,
                        spread_type VARCHAR,
                        value DOUBLE
                    )
                """)
                conn.execute("INSERT INTO spreads SELECT * FROM spreads_long")
            
            # Add to history tables with version tracking
            version_date = datetime.now()
            
            # Create history table with long format
            conn.execute("""
                CREATE TABLE IF NOT EXISTS yields_history (
                    version_date TIMESTAMP,
                    date DATE,
                    maturity VARCHAR,
                    maturity_value DOUBLE,
                    maturity_unit VARCHAR(1),
                    yield DOUBLE
                )
            """)
            
            # Insert current version into history
            yields_with_version = yields_long.copy()
            yields_with_version['version_date'] = version_date
            conn.execute("""
                INSERT INTO yields_history 
                SELECT ?, date, maturity, maturity_value, maturity_unit, yield
                FROM yields_long
            """, [version_date])
            
            # Create metadata table
            if metadata:
                conn.execute("DROP TABLE IF EXISTS metadata")
                conn.execute("""
                    CREATE TABLE metadata (
                        key VARCHAR,
                        value VARCHAR,
                        updated_at TIMESTAMP
                    )
                """)
                
                for key, value in metadata.items():
                    conn.execute(
                        "INSERT INTO metadata VALUES (?, ?, ?)",
                        [key, str(value), version_date]
                    )
            
            # Create useful views
            conn.execute("""
                CREATE OR REPLACE VIEW latest_yields AS
                SELECT * FROM yields 
                WHERE date = (SELECT MAX(date) FROM yields)
                ORDER BY maturity_value
            """)
            
            conn.execute("""
                CREATE OR REPLACE VIEW yield_curve_summary AS
                SELECT 
                    MIN(date) as start_date,
                    MAX(date) as end_date,
                    COUNT(DISTINCT date) as observation_days,
                    COUNT(DISTINCT maturity) as maturities,
                    AVG(yield) as avg_yield
                FROM yields
            """)
            
            # Create pivot view for wide format (useful for analysis)
            conn.execute("""
                CREATE OR REPLACE VIEW yields_wide AS
                PIVOT yields 
                ON maturity 
                IN ('1Y', '2Y', '3Y', '5Y', '7Y', '10Y', '20Y', '30Y')
                USING first(yield)
                GROUP BY date
                ORDER BY date
            """)
            
            # Create 10Y-2Y spread view
            conn.execute("""
                CREATE OR REPLACE VIEW spread_10y_2y AS
                WITH y10 AS (SELECT date, yield as yield_10y FROM yields WHERE maturity = '10Y'),
                     y2 AS (SELECT date, yield as yield_2y FROM yields WHERE maturity = '2Y')
                SELECT y10.date, 
                       yield_10y - yield_2y as spread_10y_2y
                FROM y10
                JOIN y2 ON y10.date = y2.date
                ORDER BY y10.date
            """)
            
            # Get database info
            tables = conn.execute("SHOW TABLES").fetchall()
            table_names = [t[0] for t in tables]
            
            # Get row counts
            stats = {}
            for table in ['yields', 'spreads', 'yields_history']:
                if table in table_names:
                    count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
                    stats[table] = count
                    
            AestheticOutput.print_status(f"Database tables: {', '.join(table_names)}", "success", 4)
            AestheticOutput.print_status(f"Yields: {stats.get('yields', 0):,} rows (long format)", "info", 4)
            if 'spreads' in stats:
                AestheticOutput.print_status(f"Spreads: {stats.get('spreads', 0):,} rows", "info", 4)
            AestheticOutput.print_status(f"History: {stats.get('yields_history', 0):,} total records", "info", 4)
            
            # Show unique maturities
            maturities = conn.execute("SELECT DISTINCT maturity FROM yields ORDER BY maturity_value").fetchall()
            mat_list = [m[0] for m in maturities]
            AestheticOutput.print_status(f"Maturities: {', '.join(mat_list)}", "info", 4)
            
        finally:
            conn.close()
            
    def load_from_duckdb(self, query: Optional[str] = None) -> pd.DataFrame:
        """
        Load data from DuckDB using a query or get latest yields.
        """
        conn = duckdb.connect(str(self.db_path), read_only=True)
        
        try:
            if query:
                df = conn.execute(query).df()
            else:
                df = conn.execute("SELECT * FROM yields ORDER BY date").df()
                df.set_index('date', inplace=True)
            return df
        finally:
            conn.close()
            
    def get_versions(self, data_type: str = "yields", limit: int = 10) -> list:
        """Get list of available versions."""
        if data_type == "yields":
            version_dir = self.yields_versions
        else:
            version_dir = self.spreads_versions
            
        versions = sorted(version_dir.glob(f"{data_type}_*.csv"), reverse=True)
        return versions[:limit]
        
    def cleanup_old_versions(self, keep_last: int = 10):
        """Remove old versions, keeping only the most recent ones."""
        for data_type in ["yields", "spreads"]:
            versions = self.get_versions(data_type, limit=None)
            
            if len(versions) > keep_last:
                for old_file in versions[keep_last:]:
                    old_file.unlink()
                    AestheticOutput.print_status(f"Removed old version: {old_file.name}", "info", 4)
                    
    def get_storage_stats(self) -> Dict:
        """Get statistics about stored data."""
        stats = {
            "yields_versions": len(list(self.yields_versions.glob("*.csv"))),
            "spreads_versions": len(list(self.spreads_versions.glob("*.csv"))),
            "latest_yields": self.base_dir / "yields.csv",
            "latest_spreads": self.base_dir / "spreads.csv",
            "database": self.db_path,
            "database_size_mb": 0
        }
        
        if self.db_path.exists():
            stats["database_size_mb"] = self.db_path.stat().st_size / 1024 / 1024
            
        return stats