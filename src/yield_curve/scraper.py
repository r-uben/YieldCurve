import requests
from bs4 import BeautifulSoup
import pandas as pd
from pathlib import Path
from typing import Optional
import logging
from datetime import datetime
import time
from .aesthetics import AestheticOutput, Colors, Symbols, ZenProgress

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class YieldCurveScraper:
    
    def __init__(self, base_url: str = "https://www.federalreserve.gov/econres/feds/the-us-treasury-yield-curve-1961-to-the-present.htm"):
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        
    def find_csv_link(self) -> Optional[str]:
        try:
            AestheticOutput.print_status("Connecting to Federal Reserve website", "processing")
            
            response = self.session.get(self.base_url)
            response.raise_for_status()
            
            AestheticOutput.print_status("Parsing webpage for data links", "processing")
            soup = BeautifulSoup(response.content, 'html.parser')
            
            csv_link = None
            for link in soup.find_all('a'):
                link_text = link.get_text(strip=True)
                if 'Data - Excel file (CSV)' in link_text or 'Data - Excel File (CSV)' in link_text:
                    csv_link = link.get('href')
                    break
            
            if not csv_link:
                AestheticOutput.print_status("CSV link not found in the page", "error")
                return None
                
            if not csv_link.startswith('http'):
                base_domain = '/'.join(self.base_url.split('/')[:3])
                if csv_link.startswith('/'):
                    csv_link = base_domain + csv_link
                else:
                    base_path = '/'.join(self.base_url.split('/')[:-1])
                    csv_link = base_path + '/' + csv_link
                    
            AestheticOutput.print_status(f"Found data source: {csv_link.split('/')[-1]}", "success")
            return csv_link
            
        except requests.RequestException as e:
            AestheticOutput.print_status(f"Connection error: {e}", "error")
            return None
            
    def download_csv(self, output_dir: Path = Path("data/raw")) -> Optional[Path]:
        csv_link = self.find_csv_link()
        if not csv_link:
            return None
            
        try:
            output_dir.mkdir(parents=True, exist_ok=True)
            
            AestheticOutput.print_status("Starting download", "processing")
            
            # Stream download with progress
            response = self.session.get(csv_link, stream=True)
            response.raise_for_status()
            
            total_size = int(response.headers.get('content-length', 0))
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = output_dir / f"yield_curve_{timestamp}.csv"
            
            if total_size > 0:
                # Show progress bar for download
                progress = ZenProgress(total_size, "Downloading")
                
                with open(output_file, 'wb') as f:
                    downloaded = 0
                    for chunk in response.iter_content(chunk_size=8192):
                        if chunk:
                            f.write(chunk)
                            downloaded += len(chunk)
                            progress.update(len(chunk), f"{downloaded/1024/1024:.1f}MB")
            else:
                # No content length, download without progress
                with open(output_file, 'wb') as f:
                    f.write(response.content)
                    
            file_size = output_file.stat().st_size / 1024 / 1024
            AestheticOutput.print_status(f"Download complete: {output_file.name} ({file_size:.2f}MB)", "success")
            return output_file
            
        except requests.RequestException as e:
            AestheticOutput.print_status(f"Download failed: {e}", "error")
            return None
            
    def get_latest_data(self, output_dir: Path = Path("data/raw")) -> Optional[Path]:
        return self.download_csv(output_dir)