"""
Main pipeline that orchestrates all tasks
"""

import pandas as pd
from pathlib import Path
import sys

# Import custom modules
from .data_loader import DataLoader
from .analyzer import EnergyAnalyzer
from .models import BuildingManager
from .visualizer import DashboardVisualizer
from .exporter import DataExporter

def run_complete_pipeline(data_dir="data", output_dir="output"):
    """
    Run the complete energy dashboard pipeline
    """
    print("🚀 Starting Campus Energy Dashboard Pipeline")
    print("-" * 50)
    
    # Task 1: Data Ingestion and Validation
    print("\n📊 Task 1: Loading and Validating Data...")
    data_loader = DataLoader(data_dir)
    df_combined = data_loader.load_and_combine_data()
    
    print(f"✓ Loaded {len(df_combined)} records from {df_combined['building'].nunique()} buildings")
    
    # Task 2: Core Aggregation Logic
    print("\n📈 Task 2: Performing Aggregations...")
    analyzer = EnergyAnalyzer()
    
    # Calculate various aggregations
    daily_totals = analyzer.calculate_daily_totals(df_combined)
    weekly_aggregates = analyzer.calculate_weekly_aggregates(df_combined)
    building_summary = analyzer.building_wise_summary(df_combined)
    hourly_patterns = analyzer.calculate_hourly_patterns(df_combined)
    
    print(f"✓ Calculated daily totals for {len(daily_totals)} days")
    print(f"✓ Generated weekly aggregates for {len(weekly_aggregates)} weeks")
    print(f"✓ Created summary for {len(building_summary)} buildings")
    
    # Task 3: Object-Oriented Modeling
    print("\n🏢 Task 3: Creating Object-Oriented Models...")
    building_manager = BuildingManager()
    
    # Create building objects for each unique building
    for building_name in df_combined['building'].unique():
        building_data = df_combined[df_combined['building'] == building_name]
        building_manager.add_building_from_data(building_name, building_data)
    
    # Generate campus report
    campus_report = building_manager.generate_campus_report()
    
    print(f"✓ Created {len(building_manager.buildings)} building objects")
    print(f"✓ Total campus consumption: {campus_report['campus_summary']['total_campus_consumption_kwh']:,.2f} kWh")
    
    # Task 4: Visualization
    print("\n🎨 Task 4: Creating Dashboard Visualizations...")
    visualizer = DashboardVisualizer()
    
    dashboard_path = Path(output_dir) / "dashboard.png"
    dashboard_fig = visualizer.create_dashboard(df_combined, str(dashboard_path))
    
    print("✓ Dashboard visualization created successfully")
    
    # Task 5: Persistence and Summary
    print("\n💾 Task 5: Exporting Data and Generating Reports...")
    exporter = DataExporter(output_dir)
    
    export_results = exporter.export_all(df_combined, building_manager)
    
    print("✓ All data exported successfully")
    
    # Prepare results summary
    results = {
        'total_consumption': campus_report['campus_summary']['total_campus_consumption_kwh'],
        'highest_building': campus_report['highest_consuming_building']['building'],
        'peak_time': campus_report['peak_load']['timestamp'].strftime('%Y-%m-%d %H:%M'),
        'building_count': campus_report['building_count'],
        'export_files': export_results
    }
    
    print("\n" + "=" * 50)
    print("✅ PIPELINE COMPLETED SUCCESSFULLY")
    print("=" * 50)
    
    return results

if __name__ == "__main__":
    # Run the pipeline when executed directly
    results = run_complete_pipeline()