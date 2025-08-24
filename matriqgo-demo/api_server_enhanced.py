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
