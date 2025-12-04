"""
Task 2: Core Aggregation Logic
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

class EnergyAnalyzer:
    """Performs aggregation and analysis on energy data"""
    
    @staticmethod
    def calculate_daily_totals(df):
        """Calculate daily energy consumption totals"""
        if 'timestamp' not in df.columns:
            raise ValueError("DataFrame must contain 'timestamp' column")
        
        # Ensure timestamp is datetime
        df = df.copy()
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # Group by date
        df['date'] = df['timestamp'].dt.date
        daily_totals = df.groupby('date')['kwh'].sum().reset_index()
        
        return daily_totals
    
    @staticmethod
    def calculate_weekly_aggregates(df):
        """Calculate weekly aggregates"""
        df = df.copy()
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # Create week number
        df['week'] = df['timestamp'].dt.isocalendar().week
        df['year'] = df['timestamp'].dt.year
        
        # Group by week
        weekly_agg = df.groupby(['year', 'week']).agg({
            'kwh': ['sum', 'mean', 'min', 'max']
        }).round(2)
        
        # Flatten column names
        weekly_agg.columns = ['weekly_total', 'weekly_mean', 'weekly_min', 'weekly_max']
        
        return weekly_agg.reset_index()
    
    @staticmethod
    def building_wise_summary(df):
        """Generate summary statistics per building"""
        if 'building' not in df.columns:
            raise ValueError("DataFrame must contain 'building' column")
        
        building_summary = df.groupby('building').agg({
            'kwh': ['count', 'sum', 'mean', 'min', 'max', 'std']
        }).round(2)
        
        # Flatten column names
        building_summary.columns = ['readings_count', 'total_kwh', 
                                   'mean_kwh', 'min_kwh', 'max_kwh', 'std_kwh']
        
        return building_summary.reset_index()
    
    @staticmethod
    def calculate_hourly_patterns(df):
        """Calculate hourly consumption patterns"""
        df = df.copy()
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df['hour'] = df['timestamp'].dt.hour
        
        hourly_patterns = df.groupby('hour')['kwh'].agg(['mean', 'sum', 'count']).round(2)
        hourly_patterns.columns = ['hourly_mean', 'hourly_total', 'readings_count']
        
        return hourly_patterns.reset_index()
    
    @staticmethod
    def identify_peak_hours(df, building=None):
        """Identify peak consumption hours"""
        if building:
            df = df[df['building'] == building].copy()
        else:
            df = df.copy()
        
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df['hour'] = df['timestamp'].dt.hour
        
        # Find top 5 peak hours
        hourly_avg = df.groupby('hour')['kwh'].mean().reset_index()
        peak_hours = hourly_avg.nlargest(5, 'kwh')
        
        return peak_hours
    
    @staticmethod
    def calculate_efficiency_metrics(df):
        """Calculate energy efficiency metrics"""
        metrics = {}
        
        # Daily variance (lower is more consistent)
        daily_totals = EnergyAnalyzer.calculate_daily_totals(df)
        metrics['daily_variance'] = daily_totals['kwh'].var()
        
        # Peak to average ratio
        metrics['peak_to_avg_ratio'] = df['kwh'].max() / df['kwh'].mean()
        
        # Load factor (average load / peak load)
        metrics['load_factor'] = df['kwh'].mean() / df['kwh'].max()
        
        return metrics