"""
Task 1: Data Ingestion and Validation
"""

import pandas as pd
import numpy as np
from pathlib import Path
import logging
from datetime import datetime
import re

class DataLoader:
    """Handles loading and validation of energy consumption data"""
    
    def __init__(self, data_dir="data"):
        self.data_dir = Path(data_dir)
        self.logger = self._setup_logger()
        
    def _setup_logger(self):
        """Setup logging configuration"""
        logger = logging.getLogger(__name__)
        logger.setLevel(logging.INFO)
        
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
            handler.setFormatter(formatter)
            logger.addHandler(handler)
            
        return logger
    
    def extract_building_info(self, filename):
        """Extract building name and month from filename"""
        filename = str(filename).lower()
        
        # Common building names pattern
        building_patterns = {
            'library': r'library',
            'science': r'science|lab|research',
            'admin': r'admin|administration',
            'dorm': r'dorm|hostel|residence',
            'classroom': r'class|lecture|academic',
            'cafeteria': r'cafe|food|dining'
        }
        
        # Month patterns
        months = ['january', 'february', 'march', 'april', 'may', 'june',
                 'july', 'august', 'september', 'october', 'november', 'december']
        
        building_name = "Unknown"
        month = "Unknown"
        
        # Detect building name
        for bldg, pattern in building_patterns.items():
            if re.search(pattern, filename):
                building_name = bldg.capitalize()
                break
        
        # Detect month
        for m in months:
            if m in filename:
                month = m.capitalize()
                break
        
        return building_name, month
    
    def load_and_combine_data(self):
        """Load and combine all CSV files from data directory"""
        combined_data = []
        
        if not self.data_dir.exists():
            self.logger.error(f"Data directory '{self.data_dir}' not found!")
            raise FileNotFoundError(f"Data directory '{self.data_dir}' not found")
        
        csv_files = list(self.data_dir.glob("*.csv"))
        
        if not csv_files:
            self.logger.warning("No CSV files found in data directory")
            self._create_sample_data()
            csv_files = list(self.data_dir.glob("*.csv"))
        
        self.logger.info(f"Found {len(csv_files)} CSV files to process")
        
        for csv_file in csv_files:
            try:
                self.logger.info(f"Processing: {csv_file.name}")
                
                # Read CSV file
                df = pd.read_csv(csv_file, on_bad_lines='skip')
                
                # Extract building info from filename
                building_name, month = self.extract_building_info(csv_file.name)
                
                # Add metadata columns
                df['building'] = building_name
                df['source_file'] = csv_file.name
                df['month'] = month
                
                # Convert timestamp if exists
                if 'timestamp' in df.columns:
                    df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce')
                
                combined_data.append(df)
                
                self.logger.info(f"✓ Successfully loaded {len(df)} records from {csv_file.name}")
                
            except FileNotFoundError:
                self.logger.error(f"File not found: {csv_file}")
            except pd.errors.EmptyDataError:
                self.logger.error(f"Empty file: {csv_file}")
            except Exception as e:
                self.logger.error(f"Error processing {csv_file}: {e}")
        
        if not combined_data:
            self.logger.error("No data was successfully loaded!")
            raise ValueError("No valid data found")
        
        # Combine all dataframes
        df_combined = pd.concat(combined_data, ignore_index=True)
        
        # Data validation and cleaning
        df_combined = self._clean_data(df_combined)
        
        self.logger.info(f"✅ Combined dataset shape: {df_combined.shape}")
        
        return df_combined
    
    def _clean_data(self, df):
        """Clean and validate the combined dataframe"""
        # Drop rows with null timestamps or consumption
        initial_count = len(df)
        
        df = df.dropna(subset=['timestamp', 'kwh'])
        
        # Ensure kwh is numeric and positive
        df['kwh'] = pd.to_numeric(df['kwh'], errors='coerce')
        df = df[df['kwh'] >= 0]
        
        # Sort by timestamp
        df = df.sort_values('timestamp').reset_index(drop=True)
        
        cleaned_count = len(df)
        if initial_count > cleaned_count:
            self.logger.warning(f"Removed {initial_count - cleaned_count} invalid records")
        
        return df
    
    def _create_sample_data(self):
        """Create sample data if no CSV files exist"""
        self.logger.info("Creating sample data...")
        
        # Create sample data for different buildings
        buildings = ['Library', 'Science_Block', 'Admin_Building', 'Dormitory']
        months = ['January', 'February']
        
        np.random.seed(42)  # For reproducibility
        
        for building in buildings:
            for month in months:
                # Generate 30 days of hourly data
                dates = pd.date_range(f'2024-{months.index(month)+1:02d}-01', 
                                    periods=30*24, freq='H')
                
                # Different consumption patterns for different buildings
                if 'Library' in building:
                    base_consumption = 50
                    variance = 30
                elif 'Science' in building:
                    base_consumption = 80
                    variance = 50
                elif 'Admin' in building:
                    base_consumption = 40
                    variance = 20
                else:  # Dormitory
                    base_consumption = 60
                    variance = 40
                
                # Generate consumption data with daily patterns
                kwh_data = []
                for date in dates:
                    hour = date.hour
                    # Higher consumption during day, lower at night
                    hour_factor = 1.5 if 8 <= hour <= 20 else 0.5
                    
                    # Add some randomness
                    consumption = base_consumption * hour_factor + np.random.randn() * variance
                    consumption = max(10, consumption)  # Minimum 10 kWh
                    
                    kwh_data.append(consumption)
                
                # Create dataframe
                df = pd.DataFrame({
                    'timestamp': dates,
                    'kwh': kwh_data
                })
                
                # Save to CSV
                filename = f"{building.lower()}_{month.lower()}.csv"
                filepath = self.data_dir / filename
                df.to_csv(filepath, index=False)
                
                self.logger.info(f"Created sample file: {filename}")