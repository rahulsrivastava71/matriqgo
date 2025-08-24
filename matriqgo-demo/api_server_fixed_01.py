#!/usr/bin/env python3
"""
Fixed MatriqGo API Server - Returns data in correct SimpleJSON format for Grafana
"""

import http.server
import socketserver
import json
import sqlite3
import pandas as pd
import os
from datetime import datetime, timedelta
from urllib.parse import urlparse, parse_qs

PORT = 8080
DB_FILE = 'matriqgo_testing.db'

class FixedMatriqGoAPIHandler(http.server.BaseHTTPRequestHandler):
    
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
                "message": "MatriqGo API Server - Fixed for Grafana SimpleJSON",
                "status": "working"
            }
            self.wfile.write(json.dumps(response).encode())
            
        elif self.path == '/search':
            # Return available metrics - CRITICAL for SimpleJSON
            metrics = [
                "overall_pass_rate",
                "daily_component_volume",
                "average_temperature",
                "supplier_pass_rate"
            ]
            self.wfile.write(json.dumps(metrics).encode())
            
        else:
            self.wfile.write(json.dumps({"error": "Endpoint not found"}).encode())

    def do_POST(self):
        """Handle POST requests from Grafana - MOST IMPORTANT"""
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        
        try:
            content_length = int(self.headers.get('Content-Length', 0))
            if content_length > 0:
                post_data = self.rfile.read(content_length)
                request_data = json.loads(post_data.decode('utf-8'))
                
                print(f"[DEBUG] Received Grafana request: {request_data}")
                
                # Handle different types of requests
                if 'targets' in request_data:
                    # This is a query request
                    response = self.handle_query_request(request_data)
                else:
                    # This might be a search request
                    response = ["overall_pass_rate", "daily_component_volume", "average_temperature"]
                
                print(f"[DEBUG] Sending response: {response}")
                self.wfile.write(json.dumps(response).encode())
            else:
                # Empty POST body - return search results
                response = ["overall_pass_rate", "daily_component_volume", "average_temperature"]
                self.wfile.write(json.dumps(response).encode())
                
        except Exception as e:
            print(f"[ERROR] {e}")
            error_response = {"error": str(e)}
            self.wfile.write(json.dumps(error_response).encode())

    def handle_query_request(self, request_data):
        """Handle Grafana query requests"""
        targets = request_data.get('targets', [])
        time_range = request_data.get('range', {})
        
        # Get time range
        from_time = time_range.get('from', datetime.now() - timedelta(days=30))
        to_time = time_range.get('to', datetime.now())
        
        if isinstance(from_time, str):
            from_time = pd.to_datetime(from_time)
        if isinstance(to_time, str):
            to_time = pd.to_datetime(to_time)
        
        response_data = []
        
        for target in targets:
            target_name = target.get('target', '').lower().replace(' ', '_')
            
            if target_name == 'overall_pass_rate':
                data = self.get_pass_rate_data(from_time, to_time)
                response_data.extend(data)
            elif target_name == 'daily_component_volume':
                data = self.get_volume_data(from_time, to_time)
                response_data.extend(data)
            elif target_name == 'average_temperature':
                data = self.get_temperature_data(from_time, to_time)
                response_data.extend(data)
            else:
                # Default - return pass rate data
                data = self.get_pass_rate_data(from_time, to_time)
                response_data.extend(data)
        
        return response_data

    def get_pass_rate_data(self, from_time, to_time):
        """Get pass rate time series data"""
        if not os.path.exists(DB_FILE):
            # Return sample data if no database
            return [{
                "target": "overall_pass_rate",
                "datapoints": [
                    [90.15, int(datetime.now().timestamp() * 1000)],
                    [91.2, int((datetime.now() - timedelta(days=1)).timestamp() * 1000)],
                    [89.8, int((datetime.now() - timedelta(days=2)).timestamp() * 1000)]
                ]
            }]
        
        try:
            conn = sqlite3.connect(DB_FILE)
            
            # Get daily pass rates
            query = """
            SELECT 
                DATE(timestamp) as date,
                SUM(CASE WHEN pass_fail = 'PASS' THEN 1 ELSE 0 END) * 100.0 / COUNT(*) as pass_rate
            FROM component_tests 
            WHERE DATE(timestamp) BETWEEN ? AND ?
            GROUP BY DATE(timestamp)
            ORDER BY date
            """
            
            df = pd.read_sql_query(query, conn, params=[
                from_time.strftime('%Y-%m-%d'),
                to_time.strftime('%Y-%m-%d')
            ])
            
            conn.close()
            
            if df.empty:
                # Return sample data if no results
                return [{
                    "target": "overall_pass_rate",
                    "datapoints": [[90.15, int(datetime.now().timestamp() * 1000)]]
                }]
            
            # Convert to Grafana format
            datapoints = []
            for _, row in df.iterrows():
                timestamp_ms = int(pd.to_datetime(row['date']).timestamp() * 1000)
                datapoints.append([round(row['pass_rate'], 2), timestamp_ms])
            
            return [{
                "target": "overall_pass_rate",
                "datapoints": datapoints
            }]
            
        except Exception as e:
            print(f"[ERROR] Database query failed: {e}")
            # Return sample data on error
            return [{
                "target": "overall_pass_rate",
                "datapoints": [[90.15, int(datetime.now().timestamp() * 1000)]]
            }]

    def get_volume_data(self, from_time, to_time):
        """Get volume time series data"""
        if not os.path.exists(DB_FILE):
            return [{
                "target": "daily_component_volume",
                "datapoints": [[4000, int(datetime.now().timestamp() * 1000)]]
            }]
        
        try:
            conn = sqlite3.connect(DB_FILE)
            
            query = """
            SELECT 
                DATE(timestamp) as date,
                COUNT(*) as volume
            FROM component_tests 
            WHERE DATE(timestamp) BETWEEN ? AND ?
            GROUP BY DATE(timestamp)
            ORDER BY date
            """
            
            df = pd.read_sql_query(query, conn, params=[
                from_time.strftime('%Y-%m-%d'),
                to_time.strftime('%Y-%m-%d')
            ])
            
            conn.close()
            
            if df.empty:
                return [{
                    "target": "daily_component_volume",
                    "datapoints": [[4000, int(datetime.now().timestamp() * 1000)]]
                }]
            
            datapoints = []
            for _, row in df.iterrows():
                timestamp_ms = int(pd.to_datetime(row['date']).timestamp() * 1000)
                datapoints.append([int(row['volume']), timestamp_ms])
            
            return [{
                "target": "daily_component_volume",
                "datapoints": datapoints
            }]
            
        except Exception as e:
            print(f"[ERROR] Volume query failed: {e}")
            return [{
                "target": "daily_component_volume",
                "datapoints": [[4000, int(datetime.now().timestamp() * 1000)]]
            }]

    def get_temperature_data(self, from_time, to_time):
        """Get temperature time series data"""
        if not os.path.exists(DB_FILE):
            return [{
                "target": "average_temperature",
                "datapoints": [[25.0, int(datetime.now().timestamp() * 1000)]]
            }]
        
        try:
            conn = sqlite3.connect(DB_FILE)
            
            query = """
            SELECT 
                DATE(timestamp) as date,
                AVG(temperature_c) as avg_temp
            FROM component_tests 
            WHERE DATE(timestamp) BETWEEN ? AND ?
            GROUP BY DATE(timestamp)
            ORDER BY date
            """
            
            df = pd.read_sql_query(query, conn, params=[
                from_time.strftime('%Y-%m-%d'),
                to_time.strftime('%Y-%m-%d')
            ])
            
            conn.close()
            
            if df.empty:
                return [{
                    "target": "average_temperature",
                    "datapoints": [[25.0, int(datetime.now().timestamp() * 1000)]]
                }]
            
            datapoints = []
            for _, row in df.iterrows():
                timestamp_ms = int(pd.to_datetime(row['date']).timestamp() * 1000)
                datapoints.append([round(row['avg_temp'], 1), timestamp_ms])
            
            return [{
                "target": "average_temperature",
                "datapoints": datapoints
            }]
            
        except Exception as e:
            print(f"[ERROR] Temperature query failed: {e}")
            return [{
                "target": "average_temperature",
                "datapoints": [[25.0, int(datetime.now().timestamp() * 1000)]]
            }]
    
    def log_message(self, format, *args):
        """Custom log format with debug info"""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        print(f"[{timestamp}] {format % args}")

def start_server():
    """Start the fixed API server"""
    with socketserver.TCPServer(("", PORT), FixedMatriqGoAPIHandler) as httpd:
        print(f"🚀 MatriqGo FIXED API Server running on http://localhost:{PORT}")
        print("📊 Features:")
        print(f"   • Correct SimpleJSON format for Grafana")
        print(f"   • Real data from SQLite database")
        print(f"   • Fallback sample data if database missing")
        print(f"   • Debug logging enabled")
        print(f"\n📋 Endpoints:")
        print(f"   • GET  / - API status")
        print(f"   • GET  /search - Available metrics")
        print(f"   • POST /query - Grafana time series queries")
        print(f"\n🔧 For Grafana:")
        print(f"   • Data Source URL: http://host.containers.internal:{PORT}")
        print(f"   • Type: SimpleJSON")
        print(f"   • Metrics: overall_pass_rate, daily_component_volume, average_temperature")
        print(f"\n🛑 Press Ctrl+C to stop")
        
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n⏹️ Server stopped")

if __name__ == "__main__":
    # Check database status
    if os.path.exists(DB_FILE):
        try:
            conn = sqlite3.connect(DB_FILE)
            count = conn.execute("SELECT COUNT(*) FROM component_tests").fetchone()[0]
            conn.close()
            print(f"📊 Database found: {count:,} component test records")
        except:
            print("⚠️  Database found but may be corrupted")
    else:
        print("⚠️  No database found - will return sample data")
        print("   Run: python data_pipeline_complete.py")
    
    start_server()