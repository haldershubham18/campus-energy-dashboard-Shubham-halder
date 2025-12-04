"""
Task 4: Visual Output with Matplotlib
"""

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd
import numpy as np
from datetime import datetime
import seaborn as sns

class DashboardVisualizer:
    """Creates dashboard visualizations for energy data"""
    
    def __init__(self, style='seaborn'):
        """Initialize with style preference"""
        self.style = style
        plt.style.use(style)
        
        # Color palette
        self.colors = {
            'library': '#1f77b4',
            'science': '#ff7f0e',
            'admin': '#2ca02c',
            'dormitory': '#d62728',
            'other': '#9467bd'
        }
        
    def create_dashboard(self, df, output_path='output/dashboard.png'):
        """Create complete dashboard with multiple visualizations"""
        
        # Create figure with subplots
        fig = plt.figure(figsize=(16, 12))
        
        # Define subplot grid
        gs = fig.add_gridspec(3, 3)
        
        # 1. Trend Line - Daily consumption (top, full width)
        ax1 = fig.add_subplot(gs[0, :])
        self._plot_daily_trend(ax1, df)
        
        # 2. Bar Chart - Weekly averages by building (middle left)
        ax2 = fig.add_subplot(gs[1, 0])
        self._plot_weekly_bar_chart(ax2, df)
        
        # 3. Scatter Plot - Peak hour consumption (middle right)
        ax3 = fig.add_subplot(gs[1, 1])
        self._plot_peak_scatter(ax3, df)
        
        # 4. Pie Chart - Building consumption distribution (bottom left)
        ax4 = fig.add_subplot(gs[2, 0])
        self._plot_consumption_pie(ax4, df)
        
        # 5. Heatmap - Hourly patterns (bottom middle)
        ax5 = fig.add_subplot(gs[2, 1])
        self._plot_hourly_heatmap(ax5, df)
        
        # 6. Box Plot - Consumption distribution by building (bottom right)
        ax6 = fig.add_subplot(gs[2, 2])
        self._plot_box_plot(ax6, df)
        
        # Add title
        fig.suptitle('Campus Energy Consumption Dashboard', 
                    fontsize=20, fontweight='bold', y=0.98)
        
        # Add timestamp
        plt.figtext(0.5, 0.01, 
                   f'Generated on {datetime.now().strftime("%Y-%m-%d %H:%M")}',
                   ha='center', fontsize=10, style='italic')
        
        # Adjust layout
        plt.tight_layout(rect=[0, 0.02, 1, 0.96])
        
        # Save figure
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        print(f"✅ Dashboard saved to {output_path}")
        
        return fig
    
    def _plot_daily_trend(self, ax, df):
        """Plot daily consumption trend for all buildings"""
        # Ensure timestamp is datetime
        df = df.copy()
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df['date'] = df['timestamp'].dt.date
        
        # Group by date and building
        daily_data = df.groupby(['date', 'building'])['kwh'].sum().unstack()
        
        # Plot each building
        for building in daily_data.columns:
            color = self.colors.get(building.lower().split()[0], self.colors['other'])
            ax.plot(daily_data.index, daily_data[building], 
                   label=building, color=color, linewidth=2, marker='o', markersize=4)
        
        # Formatting
        ax.set_title('Daily Energy Consumption Trend', fontsize=14, fontweight='bold')
        ax.set_xlabel('Date', fontsize=12)
        ax.set_ylabel('Energy Consumption (kWh)', fontsize=12)
        ax.legend(loc='upper left', fontsize=10)
        ax.grid(True, alpha=0.3)
        
        # Format x-axis dates
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%m/%d'))
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)
        
    def _plot_weekly_bar_chart(self, ax, df):
        """Plot average weekly consumption by building"""
        # Calculate weekly averages
        df = df.copy()
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df['week'] = df['timestamp'].dt.isocalendar().week
        
        weekly_avg = df.groupby(['building', 'week'])['kwh'].mean().groupby('building').mean()
        
        # Create bar chart
        buildings = weekly_avg.index
        colors = [self.colors.get(b.lower().split()[0], self.colors['other']) for b in buildings]
        
        bars = ax.bar(buildings, weekly_avg.values, color=colors, alpha=0.8)
        
        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + 0.5,
                   f'{height:.1f}', ha='center', va='bottom', fontsize=9)
        
        # Formatting
        ax.set_title('Average Weekly Consumption by Building', fontsize=12, fontweight='bold')
        ax.set_xlabel('Building', fontsize=11)
        ax.set_ylabel('Average kWh', fontsize=11)
        ax.tick_params(axis='x', rotation=45)
        ax.grid(True, alpha=0.3, axis='y')
        
    def _plot_peak_scatter(self, ax, df):
        """Scatter plot of peak hour consumption"""
        # Find peak hours for each building
        df = df.copy()
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df['hour'] = df['timestamp'].dt.hour
        
        # Get top 3 readings per building
        top_readings = []
        for building in df['building'].unique():
            building_data = df[df['building'] == building]
            top_3 = building_data.nlargest(3, 'kwh')
            top_readings.append(top_3)
        
        if top_readings:
            top_df = pd.concat(top_readings)
            
            # Create scatter plot
            for building in top_df['building'].unique():
                bldg_data = top_df[top_df['building'] == building]
                color = self.colors.get(building.lower().split()[0], self.colors['other'])
                ax.scatter(bldg_data['hour'], bldg_data['kwh'], 
                          label=building, color=color, s=100, alpha=0.7,
                          edgecolors='black', linewidth=0.5)
        
        # Formatting
        ax.set_title('Peak Hour Consumption Analysis', fontsize=12, fontweight='bold')
        ax.set_xlabel('Hour of Day', fontsize=11)
        ax.set_ylabel('Energy Consumption (kWh)', fontsize=11)
        ax.legend(loc='upper right', fontsize=9)
        ax.grid(True, alpha=0.3)
        ax.set_xlim(-0.5, 23.5)
        
    def _plot_consumption_pie(self, ax, df):
        """Plot pie chart of consumption distribution"""
        # Calculate total consumption per building
        building_totals = df.groupby('building')['kwh'].sum()
        
        # Prepare colors
        colors = [self.colors.get(b.lower().split()[0], self.colors['other']) 
                 for b in building_totals.index]
        
        # Create pie chart
        wedges, texts, autotexts = ax.pie(building_totals.values, 
                                         labels=building_totals.index,
                                         colors=colors, autopct='%1.1f%%',
                                         startangle=90, shadow=False)
        
        # Format text
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontweight('bold')
        
        ax.set_title('Consumption Distribution by Building', 
                    fontsize=12, fontweight='bold')
        ax.axis('equal')  # Equal aspect ratio ensures pie is circular
        
    def _plot_hourly_heatmap(self, ax, df):
        """Plot heatmap of hourly consumption patterns"""
        # Prepare data for heatmap
        df = df.copy()
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df['hour'] = df['timestamp'].dt.hour
        df['day'] = df['timestamp'].dt.day
        
        # Create pivot table
        heatmap_data = df.pivot_table(values='kwh', index='hour', 
                                     columns='day', aggfunc='mean')
        
        # Plot heatmap
        im = ax.imshow(heatmap_data, cmap='YlOrRd', aspect='auto')
        
        # Formatting
        ax.set_title('Hourly Consumption Heatmap', fontsize=12, fontweight='bold')
        ax.set_xlabel('Day of Month', fontsize=11)
        ax.set_ylabel('Hour of Day', fontsize=11)
        
        # Add colorbar
        plt.colorbar(im, ax=ax, label='Average kWh')
        
    def _plot_box_plot(self, ax, df):
        """Plot box plot of consumption distribution by building"""
        # Prepare data
        data_to_plot = []
        labels = []
        
        for building in df['building'].unique():
            building_data = df[df['building'] == building]['kwh']
            if len(building_data) > 0:
                data_to_plot.append(building_data.values)
                labels.append(building)
        
        # Create box plot
        box = ax.boxplot(data_to_plot, labels=labels, patch_artist=True)
        
        # Color boxes
        for i, patch in enumerate(box['boxes']):
            building_key = labels[i].lower().split()[0]
            color = self.colors.get(building_key, self.colors['other'])
            patch.set_facecolor(color)
            patch.set_alpha(0.7)
        
        # Formatting
        ax.set_title('Consumption Distribution by Building', fontsize=12, fontweight='bold')
        ax.set_xlabel('Building', fontsize=11)
        ax.set_ylabel('Energy Consumption (kWh)', fontsize=11)
        ax.tick_params(axis='x', rotation=45)
        ax.grid(True, alpha=0.3, axis='y')