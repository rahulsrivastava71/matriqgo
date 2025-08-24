#!/bin/bash

# MatriqGo Complete Setup Script
# This script sets up everything needed for the demo

set -e  # Exit on any error

echo "ðŸš€ MatriqGo Component Testing Demo - Complete Setup"
echo "=================================================="

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check prerequisites
echo "ðŸ” Checking prerequisites..."

if ! command_exists python3; then
    echo "âŒ Python 3 not found. Please install Python 3.6+"
    exit 1
fi

if ! command_exists podman; then
    echo "âŒ Podman not found. Installing Podman..."
    
    # Detect OS and install Podman
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        # Linux
        if command_exists apt-get; then
            # Ubuntu/Debian
            sudo apt-get update
            sudo apt-get install -y podman podman-compose
        elif command_exists dnf; then
            # Fedora/RHEL
            sudo dnf install -y podman podman-compose
        elif command_exists yum; then
            # CentOS/RHEL (older)
            sudo yum install -y podman podman-compose
        else
            echo "âŒ Cannot auto-install Podman. Please install manually."
            exit 1
        fi
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS
        if command_exists brew; then
            brew install podman
        else
            echo "âŒ Please install Homebrew first: https://brew.sh"
            exit 1
        fi
    else
        echo "âŒ Unsupported OS. Please install Podman manually."
        exit 1
    fi
fi

if ! command_exists podman-compose; then
    echo "âŒ podman-compose not found. Installing..."
    brew install podman-compose
fi

echo "âœ… Prerequisites checked"

# Create project directory structure
echo "ðŸ“ Creating project structure..."
mkdir -p matriqgo-demo
cd matriqgo-demo

mkdir -p grafana-config/datasources
mkdir -p grafana-config/dashboards

echo "âœ… Project structure created"

# Install Python dependencies
echo "ðŸ Installing Python dependencies..."
python3 -m venv path/to/venv
source path/to/venv/bin/activate
python3 -m pip install pandas numpy influxdb-client

echo "âœ… Python dependencies installed"

# Create configuration files
echo "âš™ï¸ Creating configuration files..."

# Grafana datasource configuration
cat > grafana-config/datasources/datasources.yml << 'EOF'
apiVersion: 1

datasources:
  - name: MatriqGo-InfluxDB
    type: influxdb
    access: proxy
    url: http://influxdb:8086
    jsonData:
      version: Flux
      organization: matriqgo
      defaultBucket: component-testing
      tlsSkipVerify: true
    secureJsonData:
      token: matriqgo-super-secret-auth-token
    isDefault: true
    
  - name: MatriqGo-API
    type: grafana-simple-json-datasource
    access: proxy
    url: http://host.containers.internal:8080
    isDefault: false
EOF

# Grafana dashboard provisioning
cat > grafana-config/dashboards/dashboards.yml << 'EOF'
apiVersion: 1

providers:
  - name: 'MatriqGo Dashboards'
    orgId: 1
    folder: ''
    type: file
    disableDeletion: false
    updateIntervalSeconds: 10
    allowUiUpdates: true
    options:
      path: /etc/grafana/provisioning/dashboards
EOF

echo "âœ… Configuration files created"

# Create enhanced data pipeline with InfluxDB support
cat > data_pipeline_complete.py << 'EOF'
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
EOF

# Create enhanced API server
cat > api_server_enhanced.py << 'EOF'
#!/usr/bin/env python3
"""
Enhanced API Server for MatriqGo with InfluxDB Support
"""

import http.server
import socketserver
import json
import sqlite3
import pandas as pd
import os
from datetime import datetime
from urllib.parse import urlparse, parse_qs

PORT = 8080
DB_FILE = 'matriqgo_testing.db'

class MatriqGoAPIHandler(http.server.BaseHTTPRequestHandler):
    
    def do_OPTIONS(self):
        """Handle CORS preflight requests"""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

    def do_GET(self):
        """Handle GET requests"""
        
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        
        if self.path == '/':
            response = {
                "message": "MatriqGo Testing API Server",
                "status": "running",
                "endpoints": [
                    "GET / - This status page",
                    "GET /search - Available metrics",
                    "GET /query - Time series data",
                    "GET /stats - Summary statistics",
                    "GET /table - Supplier comparison table",
                    "POST /query - Grafana queries"
                ]
            }
            self.wfile.write(json.dumps(response, indent=2).encode())
            
        elif self.path == '/search':
            metrics = [
                "Overall Pass Rate",
                "Daily Component Volume", 
                "Average Temperature",
                "Resistor Pass Rate",
                "Capacitor Pass Rate",
                "Inductor Pass Rate"
            ]
            self.wfile.write(json.dumps(metrics).encode())
            
        elif self.path == '/query':
            try:
                data = self.get_time_series_data()
                self.wfile.write(json.dumps(data).encode())
            except Exception as e:
                self.wfile.write(json.dumps({"error": str(e)}).encode())
                
        elif self.path == '/stats':
            try:
                stats = self.get_summary_stats()
                self.wfile.write(json.dumps(stats, default=str).encode())
            except Exception as e:
                self.wfile.write(json.dumps({"error": str(e)}).encode())
                
        elif self.path == '/table':
            try:
                table_data = self.get_table_data()
                self.wfile.write(json.dumps(table_data).encode())
            except Exception as e:
                self.wfile.write(json.dumps({"error": str(e)}).encode())
        else:
            self.wfile.write(json.dumps({"error": "Endpoint not found"}).encode())

    def do_POST(self):
        """Handle POST requests from Grafana"""
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        
        if self.path == '/query':
            # Return same data as GET /query for simplicity
            try:
                data = self.get_time_series_data()
                self.wfile.write(json.dumps(data).encode())
            except Exception as e:
                self.wfile.write(json.dumps({"error": str(e)}).encode())

    def get_time_series_data(self):
        """Get time series data from SQLite"""
        if not os.path.exists(DB_FILE):
            return []
            
        conn = sqlite3.connect(DB_FILE)
        
        query = """
        SELECT date, total_components, overall_pass_rate, avg_temperature
        FROM daily_metrics 
        ORDER BY date
        """
        
        daily_data = pd.read_sql_query(query, conn)
        conn.close()
        
        series_data = []
        
        for _, row in daily_data.iterrows():
            timestamp_ms = int(pd.to_datetime(row['date']).timestamp() * 1000)
            
            metrics = {
                "Overall Pass Rate": row['overall_pass_rate'],
                "Daily Component Volume": row['total_components'],
                "Average Temperature": row['avg_temperature']
            }
            
            for metric_name, value in metrics.items():
                if pd.notna(value):
                    series_data.append({
                        "target": metric_name,
                        "datapoints": [[float(value), timestamp_ms]]
                    })
        
        return series_data
    
    def get_summary_stats(self):
        """Get summary statistics"""
        if not os.path.exists(DB_FILE):
            return {"error": "Database not found"}
            
        conn = sqlite3.connect(DB_FILE)
        
        try:
            # Overall stats
            overall_query = """
            SELECT 
                COUNT(*) as total_components,
                SUM(CASE WHEN pass_fail = 'PASS' THEN 1 ELSE 0 END) * 100.0 / COUNT(*) as pass_rate,
                COUNT(DISTINCT batch_id) as total_batches,
                COUNT(DISTINCT supplier) as suppliers,
                AVG(temperature_c) as avg_temp,
                AVG(humidity_percent) as avg_humidity
            FROM component_tests
            """
            overall_df = pd.read_sql_query(overall_query, conn)
            
            conn.close()
            
            stats = {
                "total_components_tested": int(overall_df.iloc[0]['total_components']),
                "overall_pass_rate": round(overall_df.iloc[0]['pass_rate'], 2),
                "total_batches_processed": int(overall_df.iloc[0]['total_batches']),
                "suppliers_tested": int(overall_df.iloc[0]['suppliers']),
                "average_temperature": round(overall_df.iloc[0]['avg_temp'], 1),
                "average_humidity": round(overall_df.iloc[0]['avg_humidity'], 1),
                "last_updated": datetime.now().isoformat(),
                "api_status": "healthy"
            }
            
            return stats
            
        except Exception as e:
            conn.close()
            return {"error": str(e), "api_status": "error"}
    
    def get_table_data(self):
        """Get table data for supplier comparison"""
        if not os.path.exists(DB_FILE):
            return []
            
        conn = sqlite3.connect(DB_FILE)
        
        query = """
        SELECT 
            supplier,
            COUNT(*) as total_components,
            SUM(CASE WHEN pass_fail = 'PASS' THEN 1 ELSE 0 END) * 100.0 / COUNT(*) as pass_rate,
            AVG(deviation_percent) as avg_deviation,
            COUNT(DISTINCT batch_id) as batches_tested
        FROM component_tests
        GROUP BY supplier
        ORDER BY pass_rate DESC
        """
        
        supplier_df = pd.read_sql_query(query, conn)
        conn.close()
        
        table_data = []
        for _, row in supplier_df.iterrows():
            table_data.append({
                "Supplier": row['supplier'],
                "Components Tested": int(row['total_components']),
                "Pass Rate (%)": round(row['pass_rate'], 2),
                "Avg Deviation (%)": round(row['avg_deviation'], 3),
                "Batches Tested": int(row['batches_tested'])
            })
        
        return table_data
    
    def log_message(self, format, *args):
        """Custom log format"""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        print(f"[{timestamp}] {format % args}")

def start_server():
    """Start the API server"""
    with socketserver.TCPServer(("", PORT), MatriqGoAPIHandler) as httpd:
        print(f"ðŸš€ MatriqGo API Server running on http://localhost:{PORT}")
        print("ðŸ“Š Endpoints available:")
        print(f"   â€¢ http://localhost:{PORT}/ - API status")
        print(f"   â€¢ http://localhost:{PORT}/stats - Summary statistics")
        print(f"   â€¢ http://localhost:{PORT}/query - Time series data")
        print(f"   â€¢ http://localhost:{PORT}/table - Supplier comparison")
        print("\nðŸ›‘ Press Ctrl+C to stop")
        
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nâ¹ï¸ Server stopped")

if __name__ == "__main__":
    start_server()
EOF

echo "âœ… Enhanced scripts created"

# Create the Grafana dashboard JSON
cat > grafana-config/dashboards/matriqgo-dashboard.json << 'EOF'
{
  "dashboard": {
    "id": null,
    "uid": "matriqgo-main",
    "title": "MatriqGo Component Testing Dashboard",
    "tags": ["matriqgo", "testing", "quality"],
    "timezone": "browser",
    "refresh": "30s",
    "time": {
      "from": "now-30d",
      "to": "now"
    },
    "panels": [
      {
        "id": 1,
        "title": "Overall Pass Rate",
        "type": "stat",
        "gridPos": {"h": 8, "w": 8, "x": 0, "y": 0},
        "targets": [
          {
            "datasource": {"type": "influxdb", "uid": "MatriqGo-InfluxDB"},
            "query": "from(bucket: \"component-testing\") |> range(start: -30d) |> filter(fn: (r) => r._measurement == \"component_test\") |> filter(fn: (r) => r.pass_fail == \"PASS\") |> count() / from(bucket: \"component-testing\") |> range(start: -30d) |> filter(fn: (r) => r._measurement == \"component_test\") |> count() * 100",
            "refId": "A"
          }
        ],
        "fieldConfig": {
          "defaults": {
            "unit": "percent",
            "thresholds": {
              "steps": [
                {"color": "red", "value": 0},
                {"color": "yellow", "value": 85},
                {"color": "green", "value": 95}
              ]
            }
          }
        }
      },
      {
        "id": 2,
        "title": "Components Tested Today",
        "type": "stat",
        "gridPos": {"h": 8, "w": 8, "x": 8, "y": 0},
        "targets": [
          {
            "datasource": {"type": "influxdb", "uid": "MatriqGo-InfluxDB"},
            "query": "from(bucket: \"component-testing\") |> range(start: -1d) |> filter(fn: (r) => r._measurement == \"component_test\") |> count()",
            "refId": "B"
          }
        ],
        "fieldConfig": {
          "defaults": {
            "unit": "short"
          }
        }
      },
      {
        "id": 3,
        "title": "Average Temperature",
        "type": "stat",
        "gridPos": {"h": 8, "w": 8, "x": 16, "y": 0},
        "targets": [
          {
            "datasource": {"type": "influxdb", "uid": "MatriqGo-InfluxDB"},
            "query": "from(bucket: \"component-testing\") |> range(start: -1d) |> filter(fn: (r) => r._measurement == \"component_test\") |> filter(fn: (r) => r._field == \"temperature_c\") |> mean()",
            "refId": "C"
          }
        ],
        "fieldConfig": {
          "defaults": {
            "unit": "celsius"
          }
        }
      },
      {
        "id": 4,
        "title": "Pass Rate Trend (30 Days)",
        "type": "timeseries",
        "gridPos": {"h": 10, "w": 24, "x": 0, "y": 8},
        "targets": [
          {
            "datasource": {"type": "influxdb", "uid": "MatriqGo-InfluxDB"},
            "query": "from(bucket: \"component-testing\") |> range(start: -30d) |> filter(fn: (r) => r._measurement == \"component_test\") |> group(columns: [\"pass_fail\"]) |> aggregateWindow(every: 1d, fn: count) |> yield()",
            "refId": "A"
          }
        ]
      }
    ]
  }
}
EOF

echo "âœ… Grafana dashboard created"

# Copy the sample data file (if it exists in parent directory)
if [ -f "../matriqgo_sample_data.csv" ]; then
    cp ../matriqgo_sample_data.csv .
    echo "âœ… Sample data copied"
else
    echo "âš ï¸  Sample data not found - will need to be copied manually"
fi

echo ""
echo "ðŸŽ‰ SETUP COMPLETE!"
echo ""
echo "ðŸ“ Project structure created in: $(pwd)"
echo ""
echo "ðŸš€ To start the demo:"
echo "  1. Start containers: podman-compose up -d"
echo "  2. Run data pipeline: python3 data_pipeline_complete.py"
echo "  3. Start API server: python3 api_server_enhanced.py"
echo "  4. Access Grafana: http://localhost:3000 (admin/matriqgo123)"
echo "  5. Access API: http://localhost:8080/stats"
echo ""
echo "âœ… All files are ready for MatriqGo demo!"
EOF

