#!/usr/bin/env python3
"""
Campus Energy-Use Dashboard
Main execution script
"""

import os
import sys
from pathlib import Path
from datetime import datetime

# Add src to path
sys.path.append(str(Path(__file__).parent / 'src'))

from src.data_loader import DataLoader
from src.analyzer import EnergyAnalyzer
from src.models import BuildingManager
from src.visualizer import DashboardVisualizer
from src.exporter import DataExporter
from src.main import run_complete_pipeline

def main():
    """Main execution function"""
    print("=" * 60)
    print("CAMPUS ENERGY-USE DASHBOARD")
    print("=" * 60)
    
    # Create necessary directories
    Path("data").mkdir(exist_ok=True)
    Path("output").mkdir(exist_ok=True)
    
    try:
        # Run complete pipeline
        results = run_complete_pipeline()
        
        print("\n✅ Pipeline completed successfully!")
        print("\nGenerated Outputs:")
        print("-" * 40)
        for output_file in ["dashboard.png", "cleaned_energy_data.csv", 
                           "building_summary.csv", "summary.txt"]:
            if Path(f"output/{output_file}").exists():
                print(f"  ✓ output/{output_file}")
        
        print("\n📊 Summary Statistics:")
        print("-" * 40)
        print(f"Total Campus Consumption: {results['total_consumption']:,.2f} kWh")
        print(f"Highest Consuming Building: {results['highest_building']}")
        print(f"Peak Load Time: {results['peak_time']}")
        print(f"Number of Buildings Analyzed: {results['building_count']}")
        
    except Exception as e:
        print(f"\n❌ Error during execution: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())