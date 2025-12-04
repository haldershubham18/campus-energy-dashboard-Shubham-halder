"""
Task 5: Persistence and Executive Summary
"""

import pandas as pd
import json
from datetime import datetime
from pathlib import Path
import csv

class DataExporter:
    """Handles export of data and report generation"""
    
    def __init__(self, output_dir='output'):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
    
    def export_cleaned_data(self, df, filename='cleaned_energy_data.csv'):
        """Export cleaned dataset to CSV"""
        output_path = self.output_dir / filename
        
        # Sort by timestamp
        df_sorted = df.sort_values('timestamp').reset_index(drop=True)
        
        # Save to CSV
        df_sorted.to_csv(output_path, index=False)
        
        print(f"✅ Cleaned data exported to {output_path}")
        return output_path
    
    def export_building_summary(self, building_manager, filename='building_summary.csv'):
        """Export building summary statistics"""
        output_path = self.output_dir / filename
        
        # Generate summary data
        summary_data = []
        
        for building_name, building in building_manager.buildings.items():
            report = building.generate_report()
            summary_data.append({
                'Building': building_name,
                'Total_Readings': report['total_readings'],
                'Total_Consumption_kWh': report['total_consumption_kwh'],
                'Average_Consumption_kWh': report['average_consumption_kwh'],
                'Date_Range': report['date_range'],
                'Peak_kWh': report['peak_reading'].get('kwh', 0) if report['peak_reading'] else 0,
                'Lowest_kWh': report['lowest_reading'].get('kwh', 0) if report['lowest_reading'] else 0
            })
        
        # Create DataFrame and export
        summary_df = pd.DataFrame(summary_data)
        summary_df.to_csv(output_path, index=False)
        
        print(f"✅ Building summary exported to {output_path}")
        return output_path
    
    def generate_executive_summary(self, building_manager, df, filename='summary.txt'):
        """Generate comprehensive executive summary"""
        output_path = self.output_dir / filename
        
        # Calculate key metrics
        campus_report = building_manager.generate_campus_report()
        
        # Prepare summary text
        summary_lines = [
            "=" * 60,
            "CAMPUS ENERGY CONSUMPTION EXECUTIVE SUMMARY",
            "=" * 60,
            f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "",
            "1. OVERALL CAMPUS CONSUMPTION",
            "-" * 40,
            f"Total Campus Consumption: {campus_report['campus_summary']['total_campus_consumption_kwh']:,.2f} kWh",
            f"Total Readings Analyzed: {campus_report['campus_summary']['total_readings']:,}",
            f"Number of Buildings: {campus_report['building_count']}",
            "",
            "2. HIGHEST CONSUMING BUILDING",
            "-" * 40,
        ]
        
        highest = campus_report['highest_consuming_building']
        if highest:
            summary_lines.extend([
                f"Building: {highest['building']}",
                f"Total Consumption: {highest['total_consumption']:,.2f} kWh",
                f"Percentage of Total: {highest['percentage_of_total']}%"
            ])
        
        summary_lines.extend([
            "",
            "3. PEAK LOAD ANALYSIS",
            "-" * 40,
        ])
        
        peak_load = campus_report['peak_load']
        if peak_load:
            peak_time = peak_load['timestamp'].strftime('%Y-%m-%d %H:%M')
            summary_lines.extend([
                f"Peak Load Time: {peak_time}",
                f"Peak Consumption: {peak_load['kwh']:,.2f} kWh",
                f"Building at Peak: {peak_load['building']}"
            ])
        
        summary_lines.extend([
            "",
            "4. BUILDING-WISE SUMMARY",
            "-" * 40,
        ])
        
        # Add building details
        for building_name, building_report in campus_report['building_reports'].items():
            summary_lines.extend([
                f"\n{building_name}:",
                f"  • Total Consumption: {building_report['total_consumption_kwh']:,.2f} kWh",
                f"  • Average per Reading: {building_report['average_consumption_kwh']:,.2f} kWh",
                f"  • Number of Readings: {building_report['total_readings']:,}",
                f"  • Date Range: {building_report['date_range']}"
            ])
        
        summary_lines.extend([
            "",
            "5. RECOMMENDATIONS",
            "-" * 40,
            "1. Focus energy-saving initiatives on the highest consuming building.",
            "2. Investigate peak load times for potential load shifting.",
            "3. Implement monitoring for buildings with high consumption variance.",
            "4. Consider renewable energy integration for buildings with consistent high demand.",
            "5. Regular maintenance checks for equipment efficiency.",
            "",
            "6. DATA QUALITY METRICS",
            "-" * 40,
            f"Total Records Processed: {len(df):,}",
            f"Date Range: {df['timestamp'].min().date()} to {df['timestamp'].max().date()}",
            f"Data Completeness: {(1 - df['kwh'].isna().sum() / len(df)) * 100:.1f}%",
            "",
            "=" * 60,
            "END OF REPORT",
            "=" * 60
        ])
        
        # Write to file
        with open(output_path, 'w') as f:
            f.write('\n'.join(summary_lines))
        
        print(f"✅ Executive summary generated at {output_path}")
        
        # Also print to console
        print("\n" + "=" * 60)
        print("EXECUTIVE SUMMARY HIGHLIGHTS")
        print("=" * 60)
        print(f"Total Campus Consumption: {campus_report['campus_summary']['total_campus_consumption_kwh']:,.2f} kWh")
        print(f"Highest Consuming Building: {highest['building'] if highest else 'N/A'}")
        if peak_load:
            print(f"Peak Load: {peak_load['kwh']:,.2f} kWh at {peak_load['timestamp'].strftime('%H:%M')}")
        print(f"Buildings Analyzed: {campus_report['building_count']}")
        print("=" * 60)
        
        return output_path
    
    def export_all(self, df, building_manager, prefix=None):
        """Export all data and reports"""
        if prefix:
            cleaned_file = f"{prefix}_cleaned_energy_data.csv"
            summary_file = f"{prefix}_building_summary.csv"
            report_file = f"{prefix}_summary.txt"
        else:
            cleaned_file = "cleaned_energy_data.csv"
            summary_file = "building_summary.csv"
            report_file = "summary.txt"
        
        # Export all files
        cleaned_path = self.export_cleaned_data(df, cleaned_file)
        summary_path = self.export_building_summary(building_manager, summary_file)
        report_path = self.generate_executive_summary(building_manager, df, report_file)
        
        return {
            'cleaned_data': cleaned_path,
            'building_summary': summary_path,
            'executive_summary': report_path
        }