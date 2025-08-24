#!/usr/bin/env python3
"""
Fixed API Server for MatriqGo with Clean Data Format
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
                "message": "MatriqGo Testing API Server - FIXED VERSION",
                "status": "running",
                "endpoints": [
                    "GET /stats - Summary statistics",
                    "GET /search - Available metrics",
                    "POST /query - Grafana time series data",
                    "GET /table - Supplier comparison table"
                ]
            }
            self.wfile.write(json.dumps(response, indent=2).encode())
            
        elif self.path == '/search':
            # Return available metrics for Grafana
            metrics = [
                "Overall Pass Rate",
                "Daily Component Volume", 
                "Average Temperature"
            ]
            self.wfile.write(json.dumps(metrics).encode())
            
        elif self.path == '/query':
            try:
                data = self.get_clean_time_series_data()
                self.wfile.write(json.dumps(data).encode())
            except Exception as e:
                self.wfile.write(json.dumps({"error": str(e)}).encode())
                
        elif self.path == '/stats':
            try:
                stats = self.get_current_stats()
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
            try:
                # Read POST data
                content_length = int(self.headers['Content-Length'])
                post_data = self.rfile.read(content_length)
                
                # For Grafana queries, return clean time series data
                data = self.get_clean_time_series_data()
                self.wfile.write(json.dumps(data).encode())
                
            except Exception as e:
                error_response = {"error": str(e)}
                self.wfile.write(json.dumps(error_response).encode())

    def get_clean_time_series_data(self):
        """Get clean time series data without duplicates"""
        if not os.path.exists(DB_FILE):
            return []
            
        conn = sqlite3.connect(DB_FILE)
        
        # Get daily metrics - one row per date, no duplicates
        query = """
        SELECT date, total_components, overall_pass_rate, avg_temperature
        FROM daily_metrics 
        ORDER BY date
        """
        
        daily_data = pd.read_sql_query(query, conn)
        conn.close()
        
        # Create clean time series - ONE entry per metric per date
        series_data = []
        
        # Group data by date and create single entries
        for _, row in daily_data.iterrows():
            timestamp_ms = int(pd.to_datetime(row['date']).timestamp() * 1000)
            
            # Create separate series for each metric
            series_data.append({
                "target": "Overall Pass Rate",
                "datapoints": [[float(row['overall_pass_rate']), timestamp_ms]]
            })
            
            series_data.append({
                "target": "Daily Component Volume", 
                "datapoints": [[int(row['total_components']), timestamp_ms]]
            })
            
            series_data.append({
                "target": "Average Temperature",
                "datapoints": [[float(row['avg_temperature']), timestamp_ms]]
            })
        
        return series_data
    
    def get_current_stats(self):
        """Get current summary statistics"""
        if not os.path.exists(DB_FILE):
            return {"error": "Database not found"}
            
        conn = sqlite3.connect(DB_FILE)
        
        try:
            # Get overall stats
            overall_query = """
            SELECT 
                COUNT(*) as total_components,
                SUM(CASE WHEN pass_fail = 'PASS' THEN 1 ELSE 0 END) * 100.0 / COUNT(*) as pass_rate,
                COUNT(DISTINCT batch_id) as total_batches,
                COUNT(DISTINCT supplier) as suppliers,
                AVG(temperature_c) as avg_temp
            FROM component_tests
            """
            overall_df = pd.read_sql_query(overall_query, conn)
            
            # Get latest daily metrics
            daily_query = """
            SELECT total_components, overall_pass_rate, avg_temperature
            FROM daily_metrics 
            ORDER BY date DESC 
            LIMIT 1
            """
            daily_df = pd.read_sql_query(daily_query, conn)
            
            conn.close()
            
            stats = {
                "total_components_tested": int(overall_df.iloc[0]['total_components']),
                "overall_pass_rate": round(overall_df.iloc[0]['pass_rate'], 2),
                "total_batches_processed": int(overall_df.iloc[0]['total_batches']),
                "suppliers_tested": int(overall_df.iloc[0]['suppliers']),
                "average_temperature": round(overall_df.iloc[0]['avg_temp'], 1),
                "daily_components": int(daily_df.iloc[0]['total_components']) if len(daily_df) > 0 else 0,
                "current_pass_rate": round(daily_df.iloc[0]['overall_pass_rate'], 2) if len(daily_df) > 0 else 0,
                "lab_temperature": round(daily_df.iloc[0]['avg_temperature'], 1) if len(daily_df) > 0 else 25.0,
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
    """Start the fixed API server"""
    with socketserver.TCPServer(("", PORT), MatriqGoAPIHandler) as httpd:
        print(f"ðŸš€ MatriqGo FIXED API Server running on http://localhost:{PORT}")
        print("ðŸ“Š Clean endpoints available:")
        print(f"   â€¢ http://localhost:{PORT}/ - API status")
        print(f"   â€¢ http://localhost:{PORT}/stats - Single value statistics")
        print(f"   â€¢ http://localhost:{PORT}/query - Clean time series data")
        print(f"   â€¢ http://localhost:{PORT}/table - Supplier comparison")
        print(f"\nâœ… Fixed issues:")
        print(f"   â€¢ No data duplication")
        print(f"   â€¢ Clean time series format")
        print(f"   â€¢ Single values for stat panels")
        print(f"\nðŸ›‘ Press Ctrl+C to stop")
        
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nâ¹ï¸ Server stopped")

if __name__ == "__main__":
    # Check if database exists
    if not os.path.exists(DB_FILE):
        print(f"âš ï¸  Warning: Database file '{DB_FILE}' not found!")
        print("ðŸ”§ Please run the data pipeline first to generate the database")
        print("â–¶ï¸  Starting server anyway (some endpoints will return errors)...")
        print()
    
    start_server()