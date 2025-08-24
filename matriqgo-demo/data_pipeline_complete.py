#!/usr/bin/env python3
"""
Complete MatriqGo Data Pipeline with InfluxDB Integration
"""

import pandas as pd
import numpy as np
import sqlite3
import json
import os
import time
from datetime import datetime, timedelta
from influxdb_client import InfluxDBClient, Point
from influxdb_client.client.write_api import SYNCHRONOUS

class MatriqGoCompletePipeline:
    def __init__(self, csv_file='matriqgo_sample_data.csv'):
        self.csv_file = csv_file
        self.sqlite_db = 'matriqgo_testing.db'
        
        # InfluxDB configuration
        self.influx_url = "http://localhost:8086"
        self.influx_token = "matriqgo-super-secret-auth-token"
        self.influx_org = "matriqgo"
        self.influx_bucket = "component-testing"
        
    def wait_for_influxdb(self, timeout=60):
        """Wait for InfluxDB to be ready"""
        print("â³ Waiting for InfluxDB to be ready...")
        
        import requests
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            try:
                response = requests.get(f"{self.influx_url}/health", timeout=5)
                if response.status_code == 200:
                    print("âœ… InfluxDB is ready")
                    return True
            except:
                pass
            
            print("   Still waiting for InfluxDB...")
            time.sleep(5)
        
        print("âŒ InfluxDB not ready after timeout")
        return False
    
    def create_sqlite_database(self):
        """Create SQLite database"""
        print("ðŸ—„ï¸ Creating SQLite database...")
        
        conn = sqlite3.connect(self.sqlite_db)
        cursor = conn.cursor()
        
        # Drop existing tables
        cursor.execute('DROP TABLE IF EXISTS component_tests')
        cursor.execute('DROP TABLE IF EXISTS batch_statistics')
        cursor.execute('DROP TABLE IF EXISTS daily_metrics')
        
        # Component test results
        cursor.execute('''
        CREATE TABLE component_tests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            batch_id TEXT NOT NULL,
            component_id TEXT NOT NULL,
            component_type TEXT NOT NULL,
            supplier TEXT NOT NULL,
            nominal_value REAL NOT NULL,
            measured_value REAL NOT NULL,
            deviation_percent REAL NOT NULL,
            pass_fail TEXT NOT NULL,
            temperature_c REAL,
            humidity_percent REAL
        )
        ''')
        
        # Batch statistics
        cursor.execute('''
        CREATE TABLE batch_statistics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            batch_id TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            supplier TEXT NOT NULL,
            component_type TEXT NOT NULL,
            total_tested INTEGER NOT NULL,
            pass_count INTEGER NOT NULL,
            pass_rate REAL NOT NULL,
            mean_value REAL NOT NULL
        )
        ''')
        
        # Daily metrics
        cursor.execute('''
        CREATE TABLE daily_metrics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            total_components INTEGER NOT NULL,
            overall_pass_rate REAL NOT NULL,
            avg_temperature REAL NOT NULL
        )
        ''')
        
        conn.commit()
        conn.close()
        print("âœ… SQLite database created")
    
    def load_csv_data(self):
        """Load CSV data"""
        if not os.path.exists(self.csv_file):
            print(f"âŒ CSV file {self.csv_file} not found!")
            return None
            
        print(f"ðŸ“‚ Loading data from {self.csv_file}...")
        df = pd.read_csv(self.csv_file)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        print(f"âœ… Loaded {len(df):,} records")
        return df
    
    def store_in_sqlite(self, df):
        """Store data in SQLite"""
        print("ðŸ’¾ Storing data in SQLite...")
        
        conn = sqlite3.connect(self.sqlite_db)
        
        # Store raw data
        df_sqlite = df[['timestamp', 'batch_id', 'component_id', 'component_type', 
                       'supplier', 'nominal_value', 'measured_value', 'deviation_percent',
                       'pass_fail', 'temperature_c', 'humidity_percent']].copy()
        
        df_sqlite.to_sql('component_tests', conn, if_exists='append', index=False)
        
        # Calculate and store batch statistics
        batch_stats = []
        for batch_id in df['batch_id'].unique():
            batch_data = df[df['batch_id'] == batch_id]
            
            for comp_type in batch_data['component_type'].unique():
                type_data = batch_data[batch_data['component_type'] == comp_type]
                
                pass_count = (type_data['pass_fail'] == 'PASS').sum()
                total = len(type_data)
                pass_rate = (pass_count / total) * 100
                
                batch_stats.append({
                    'batch_id': batch_id,
                    'timestamp': type_data['timestamp'].iloc[0].strftime('%Y-%m-%d %H:%M:%S'),
                    'supplier': type_data['supplier'].iloc[0],
                    'component_type': comp_type,
                    'total_tested': total,
                    'pass_count': pass_count,
                    'pass_rate': round(pass_rate, 2),
                    'mean_value': round(type_data['measured_value'].mean(), 6)
                })
        
        pd.DataFrame(batch_stats).to_sql('batch_statistics', conn, if_exists='append', index=False)
        
        # Calculate daily metrics
        df['date'] = df['timestamp'].dt.date
        daily_stats = []
        
        for date in df['date'].unique():
            daily_data = df[df['date'] == date]
            total_components = len(daily_data)
            pass_rate = (daily_data['pass_fail'] == 'PASS').sum() / total_components * 100
            
            daily_stats.append({
                'date': str(date),
                'total_components': total_components,
                'overall_pass_rate': round(pass_rate, 2),
                'avg_temperature': round(daily_data['temperature_c'].mean(), 2)
            })
        
        pd.DataFrame(daily_stats).to_sql('daily_metrics', conn, if_exists='append', index=False)
        
        conn.close()
        print("âœ… Data stored in SQLite")
    
    def store_in_influxdb(self, df):
        """Store data in InfluxDB"""
        print("ðŸ“Š Storing data in InfluxDB...")
        
        try:
            client = InfluxDBClient(
                url=self.influx_url,
                token=self.influx_token,
                org=self.influx_org
            )
            
            write_api = client.write_api(write_options=SYNCHRONOUS)
            
            # Convert DataFrame to InfluxDB points
            points = []
            
            for _, row in df.iterrows():
                # Individual component test point
                point = Point("component_test") \
                    .tag("supplier", row['supplier']) \
                    .tag("component_type", row['component_type']) \
                    .tag("batch_id", row['batch_id']) \
                    .tag("pass_fail", row['pass_fail']) \
                    .field("measured_value", float(row['measured_value'])) \
                    .field("deviation_percent", float(row['deviation_percent'])) \
                    .field("temperature_c", float(row['temperature_c'])) \
                    .field("humidity_percent", float(row['humidity_percent'])) \
                    .time(row['timestamp'])
                
                points.append(point)
            
            # Write points in chunks to avoid memory issues
            chunk_size = 1000
            for i in range(0, len(points), chunk_size):
                chunk = points[i:i+chunk_size]
                write_api.write(bucket=self.influx_bucket, record=chunk)
                
                if i % 10000 == 0:
                    print(f"   Wrote {i:,} points to InfluxDB...")
            
            print(f"âœ… Stored {len(points):,} points in InfluxDB")
            
            client.close()
            
        except Exception as e:
            print(f"âŒ Failed to store in InfluxDB: {e}")
            print("   (This is okay - SQLite and API will still work)")
    
    def export_grafana_json(self):
        """Export Grafana JSON data"""
        print("ðŸ“Š Exporting Grafana JSON...")
        
        conn = sqlite3.connect(self.sqlite_db)
        
        # Get daily metrics
        daily_data = pd.read_sql_query("""
        SELECT date, total_components, overall_pass_rate, avg_temperature
        FROM daily_metrics ORDER BY date
        """, conn)
        
        # Convert to Grafana format
        grafana_series = []
        
        for _, row in daily_data.iterrows():
            timestamp_ms = int(pd.to_datetime(row['date']).timestamp() * 1000)
            
            grafana_series.extend([
                {
                    "target": "Overall Pass Rate",
                    "datapoints": [[row['overall_pass_rate'], timestamp_ms]]
                },
                {
                    "target": "Daily Component Volume",
                    "datapoints": [[row['total_components'], timestamp_ms]]
                },
                {
                    "target": "Average Temperature",
                    "datapoints": [[row['avg_temperature'], timestamp_ms]]
                }
            ])
        
        with open('grafana_data.json', 'w') as f:
            json.dump({"data": grafana_series}, f, indent=2)
        
        conn.close()
        print("âœ… Grafana JSON exported")
    
    def run_complete_pipeline(self):
        """Run the complete pipeline"""
        print("ðŸš€ Starting Complete MatriqGo Pipeline")
        print("=" * 50)
        
        # Create databases
        self.create_sqlite_database()
        
        # Load data
        df = self.load_csv_data()
        if df is None:
            return
        
        # Store in SQLite (always works)
        self.store_in_sqlite(df)
        
        # Try to store in InfluxDB (requires container)
        if self.wait_for_influxdb():
            self.store_in_influxdb(df)
        else:
            print("âš ï¸  InfluxDB not available - using SQLite only")
        
        # Export Grafana data
        self.export_grafana_json()
        
        print("=" * 50)
        print("ðŸŽ¯ Pipeline Complete!")
        print(f"ðŸ“Š Processed {len(df):,} component test records")
        print(f"ðŸ“ˆ Overall pass rate: {(df['pass_fail'] == 'PASS').sum() / len(df) * 100:.2f}%")
        print("ðŸ“ Files created:")
        print("  â€¢ matriqgo_testing.db - SQLite database")
        print("  â€¢ grafana_data.json - Dashboard data")
        print("âœ… Ready for demo!")

if __name__ == "__main__":
    pipeline = MatriqGoCompletePipeline()
    pipeline.run_complete_pipeline()
