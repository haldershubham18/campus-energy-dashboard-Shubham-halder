"""
Task 3: Object-Oriented Modeling
"""

from datetime import datetime
from typing import List, Dict, Optional
import pandas as pd

class MeterReading:
    """Represents a single meter reading"""
    
    def __init__(self, timestamp: datetime, kwh: float, building: str = None):
        self.timestamp = timestamp
        self.kwh = kwh
        self.building = building
        
    def __repr__(self):
        return f"MeterReading(timestamp={self.timestamp}, kwh={self.kwh})"
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'timestamp': self.timestamp,
            'kwh': self.kwh,
            'building': self.building
        }


class Building:
    """Represents a building with its energy consumption"""
    
    def __init__(self, name: str):
        self.name = name
        self.meter_readings: List[MeterReading] = []
        self.total_consumption: float = 0.0
        self.average_consumption: float = 0.0
        
    def add_reading(self, reading: MeterReading):
        """Add a meter reading to the building"""
        reading.building = self.name
        self.meter_readings.append(reading)
        
    def add_readings_from_dataframe(self, df: pd.DataFrame):
        """Add multiple readings from a pandas DataFrame"""
        for _, row in df.iterrows():
            reading = MeterReading(
                timestamp=row['timestamp'],
                kwh=row['kwh'],
                building=self.name
            )
            self.add_reading(reading)
    
    def calculate_total_consumption(self) -> float:
        """Calculate total energy consumption"""
        if not self.meter_readings:
            return 0.0
        
        self.total_consumption = sum(reading.kwh for reading in self.meter_readings)
        return self.total_consumption
    
    def calculate_average_consumption(self) -> float:
        """Calculate average energy consumption"""
        if not self.meter_readings:
            return 0.0
        
        self.average_consumption = self.calculate_total_consumption() / len(self.meter_readings)
        return self.average_consumption
    
    def get_daily_consumption(self) -> Dict[str, float]:
        """Get daily consumption summary"""
        daily_data = {}
        
        for reading in self.meter_readings:
            date_str = reading.timestamp.strftime('%Y-%m-%d')
            if date_str not in daily_data:
                daily_data[date_str] = 0.0
            daily_data[date_str] += reading.kwh
        
        return daily_data
    
    def generate_report(self) -> Dict:
        """Generate a comprehensive report for the building"""
        total = self.calculate_total_consumption()
        avg = self.calculate_average_consumption()
        
        report = {
            'building_name': self.name,
            'total_readings': len(self.meter_readings),
            'total_consumption_kwh': round(total, 2),
            'average_consumption_kwh': round(avg, 2),
            'date_range': self._get_date_range(),
            'peak_reading': self._get_peak_reading(),
            'lowest_reading': self._get_lowest_reading()
        }
        
        return report
    
    def _get_date_range(self) -> str:
        """Get date range of readings"""
        if not self.meter_readings:
            return "No readings"
        
        dates = [reading.timestamp for reading in self.meter_readings]
        return f"{min(dates).date()} to {max(dates).date()}"
    
    def _get_peak_reading(self) -> Dict:
        """Get peak reading details"""
        if not self.meter_readings:
            return {}
        
        peak_reading = max(self.meter_readings, key=lambda x: x.kwh)
        return {
            'timestamp': peak_reading.timestamp,
            'kwh': peak_reading.kwh
        }
    
    def _get_lowest_reading(self) -> Dict:
        """Get lowest reading details"""
        if not self.meter_readings:
            return {}
        
        lowest_reading = min(self.meter_readings, key=lambda x: x.kwh)
        return {
            'timestamp': lowest_reading.timestamp,
            'kwh': lowest_reading.kwh
        }
    
    def __repr__(self):
        return f"Building(name='{self.name}', readings={len(self.meter_readings)})"


class BuildingManager:
    """Manages multiple building objects"""
    
    def __init__(self):
        self.buildings: Dict[str, Building] = {}
        self.total_campus_consumption: float = 0.0
        
    def add_building(self, building: Building):
        """Add a building to the manager"""
        self.buildings[building.name] = building
        
    def add_building_from_data(self, name: str, df: pd.DataFrame):
        """Create and add a building from DataFrame"""
        building = Building(name)
        building.add_readings_from_dataframe(df)
        self.add_building(building)
    
    def get_building(self, name: str) -> Optional[Building]:
        """Get a building by name"""
        return self.buildings.get(name)
    
    def calculate_campus_totals(self) -> Dict:
        """Calculate total campus consumption"""
        total_consumption = 0.0
        total_readings = 0
        
        for building in self.buildings.values():
            total_consumption += building.calculate_total_consumption()
            total_readings += len(building.meter_readings)
        
        self.total_campus_consumption = total_consumption
        
        return {
            'total_campus_consumption_kwh': round(total_consumption, 2),
            'total_readings': total_readings,
            'average_building_consumption': round(total_consumption / len(self.buildings), 2)
        }
    
    def get_highest_consuming_building(self) -> Dict:
        """Get the building with highest consumption"""
        if not self.buildings:
            return {}
        
        highest_building = max(
            self.buildings.values(),
            key=lambda b: b.calculate_total_consumption()
        )
        
        return {
            'building': highest_building.name,
            'total_consumption': highest_building.calculate_total_consumption(),
            'percentage_of_total': round(
                highest_building.calculate_total_consumption() / 
                self.total_campus_consumption * 100, 2
            )
        }
    
    def get_peak_load_time(self) -> Dict:
        """Get the time of peak load across all buildings"""
        all_readings = []
        
        for building in self.buildings.values():
            all_readings.extend(building.meter_readings)
        
        if not all_readings:
            return {}
        
        peak_reading = max(all_readings, key=lambda x: x.kwh)
        
        return {
            'timestamp': peak_reading.timestamp,
            'kwh': peak_reading.kwh,
            'building': peak_reading.building
        }
    
    def generate_campus_report(self) -> Dict:
        """Generate comprehensive campus report"""
        campus_totals = self.calculate_campus_totals()
        highest_building = self.get_highest_consuming_building()
        peak_load = self.get_peak_load_time()
        
        report = {
            'campus_summary': campus_totals,
            'highest_consuming_building': highest_building,
            'peak_load': peak_load,
            'building_count': len(self.buildings),
            'building_reports': {}
        }
        
        for name, building in self.buildings.items():
            report['building_reports'][name] = building.generate_report()
        
        return report