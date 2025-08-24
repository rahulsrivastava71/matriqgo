#!/usr/bin/env python3
"""
Advanced MatriqGo API Server with Filtering Support
Provides granular data for Grafana with proper filtering capabilities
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

class MatriqGoAdvancedAPIHandler(http.server.BaseHTTPRequestHandler):
    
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
        
        parsed_url = urlparse(self.path)
        path = parsed_url.path
        params = parse_qs(parsed_url.query)
        
        if path == '/':
            response = {
                "message": "MatriqGo Advanced API Server with Filtering",
                "status": "running",
                "endpoints": [
                    "GET /search - Available metrics and filters",
                    "POST /query - Grafana queries with filtering",
                    "GET /suppliers - List of suppliers",
                    "GET /components - List of component types",
                    "GET /batches - List of batch IDs",
                    "GET /summary - Overall summary statistics"
                ]
            }
            self.wfile.write(json.dumps(response, indent=2).encode())
            
        elif path == '/search':
            # Return metrics for Grafana variable dropdowns
            response = [
                "Overall Pass Rate",
                "Daily Component Volume",
                "Average Temperature",
                "Supplier Pass Rate",
                "Component Type Pass Rate",
                "Batch Pass Rate"
            ]
            self.wfile.write(json.dumps(response).encode())
            
        elif path == '/suppliers':
            try:
                suppliers = self.get_suppliers()
                self.wfile.write(json.dumps(suppliers).encode())
            except Exception as e:
                self.wfile.write(json.dumps({"error": str(e)}).encode())
                
        elif path == '/components':
            try:
                components = self.get_component_types()
                self.wfile.write(json.dumps(components).encode())
            except Exception as e:
                self.wfile.write(json.dumps({"error": str(e)}).encode())
                
        elif path == '/batches':
            try:
                batches = self.get_batches()
                self.wfile.write(json.dumps(batches).encode())
            except Exception as e:
                self.wfile.write(json.dumps({"error": str(e)}).encode())
                
        elif path == '/summary':
            try:
                summary = self.get_summary_stats()
                self.wfile.write(json.dumps(summary, default=str).encode())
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
                content_length = int(self.headers.get('Content-Length', 0))
                if content_length > 0:
                    post_data = self.rfile.read(content_length)
                    query_data = json.loads(post_data.decode('utf-8'))
                else:
                    query_data = {}
                
                data = self.handle_grafana_query(query_data)
                self.wfile.write(json.dumps(data).encode())
                
            except Exception as e:
                error_response = {"error": str(e)}
                self.wfile.write(json.dumps(error_response).encode())

    def handle_grafana_query(self, query_data):
        """Handle Grafana query with filtering"""
        if not os.path.exists(DB_FILE):
            return []
        
        # Extract filters from query
        targets = query_data.get('targets', [])
        range_from = query_data.get('range', {}).get('from')
        range_to = query_data.get('range', {}).get('to')
        
        # Get template variables (filters)
        template_vars = {}
        scoped_vars = query_data.get('scopedVars', {})
        for var_name, var_data in scoped_vars.items():
            template_vars[var_name] = var_data.get('value')
        
        # Also check adhocFilters
        adhoc_filters = query_data.get('adhocFilters', [])
        for filter_item in adhoc_filters:
            template_vars[filter_item.get('key')] = filter_item.get('value')
        
        results = []
        
        for target in targets:
            target_metric = target.get('target', '')
            
            if target_metric == 'Overall Pass Rate':
                data = self.get_pass_rate_time_series(template_vars, range_from, range_to)
                results.extend(data)
            elif target_metric == 'Daily Component Volume':
                data = self.get_volume_time_series(template_vars, range_from, range_to)
                results.extend(data)
            elif target_metric == 'Average Temperature':
                data = self.get_temperature_time_series(template_vars, range_from, range_to)
                results.extend(data)
            elif target_metric == 'Supplier Pass Rate':
                data = self.get_supplier_pass_rates(template_vars, range_from, range_to)
                results.extend(data)
            elif target_metric == 'Component Type Pass Rate':
                data = self.get_component_pass_rates(template_vars, range_from, range_to)
                results.extend(data)
            elif target_metric == 'Batch Pass Rate':
                data = self.get_batch_pass_rates(template_vars, range_from, range_to)
                results.extend(data)
        
        return results
    
    def build_filter_conditions(self, template_vars):
        """Build SQL WHERE conditions from template variables"""
        conditions = []
        params = []
        
        if template_vars.get('supplier') and template_vars['supplier'] != 'All':
            conditions.append("supplier = ?")
            params.append(template_vars['supplier'])
            
        if template_vars.get('component_type') and template_vars['component_type'] != 'All':
            conditions.append("component_type = ?")
            params.append(template_vars['component_type'])
            
        if template_vars.get('batch_id') and template_vars['batch_id'] != 'All':
            conditions.append("batch_id = ?")
            params.append(template_vars['batch_id'])
        
        where_clause = " AND ".join(conditions) if conditions else "1=1"
        return where_clause, params
    
    def get_pass_rate_time_series(self, filters, from_time, to_time):
        """Get pass rate time series with filtering"""
        conn = sqlite3.connect(DB_FILE)
        
        where_clause, params = self.build_filter_conditions(filters)
        
        query = f"""
        SELECT 
            DATE(timestamp) as date,
            COUNT(*) as total,
            SUM(CASE WHEN pass_fail = 'PASS' THEN 1 ELSE 0 END) as passed
        FROM component_tests 
        WHERE {where_clause}
        GROUP BY DATE(timestamp)
        ORDER BY date
        """
        
        df = pd.read_sql_query(query, conn, params=params)
        conn.close()
        
        if df.empty:
            return []
        
        # Calculate pass rate and format for Grafana
        df['pass_rate'] = (df['passed'] / df['total'] * 100).round(2)
        
        datapoints = []
        for _, row in df.iterrows():
            timestamp_ms = int(pd.to_datetime(row['date']).timestamp() * 1000)
            datapoints.append([row['pass_rate'], timestamp_ms])
        
        return [{
            "target": "Overall Pass Rate",
            "datapoints": datapoints
        }]
    
    def get_volume_time_series(self, filters, from_time, to_time):
        """Get volume time series with filtering"""
        conn = sqlite3.connect(DB_FILE)
        
        where_clause, params = self.build_filter_conditions(filters)
        
        query = f"""
        SELECT 
            DATE(timestamp) as date,
            COUNT(*) as volume
        FROM component_tests 
        WHERE {where_clause}
        GROUP BY DATE(timestamp)
        ORDER BY date
        """
        
        df = pd.read_sql_query(query, conn, params=params)
        conn.close()
        
        if df.empty:
            return []
        
        datapoints = []
        for _, row in df.iterrows():
            timestamp_ms = int(pd.to_datetime(row['date']).timestamp() * 1000)
            datapoints.append([row['volume'], timestamp_ms])
        
        return [{
            "target": "Daily Component Volume",
            "datapoints": datapoints
        }]
    
    def get_temperature_time_series(self, filters, from_time, to_time):
        """Get temperature time series with filtering"""
        conn = sqlite3.connect(DB_FILE)
        
        where_clause, params = self.build_filter_conditions(filters)
        
        query = f"""
        SELECT 
            DATE(timestamp) as date,
            AVG(temperature_c) as avg_temp
        FROM component_tests 
        WHERE {where_clause}
        GROUP BY DATE(timestamp)
        ORDER BY date
        """
        
        df = pd.read_sql_query(query, conn, params=params)
        conn.close()
        
        if df.empty:
            return []
        
        datapoints = []
        for _, row in df.iterrows():
            timestamp_ms = int(pd.to_datetime(row['date']).timestamp() * 1000)
            datapoints.append([round(row['avg_temp'], 2), timestamp_ms])
        
        return [{
            "target": "Average Temperature",
            "datapoints": datapoints
        }]
    
    def get_supplier_pass_rates(self, filters, from_time, to_time):
        """Get pass rates by supplier"""
        conn = sqlite3.connect(DB_FILE)
        
        # Don't filter by supplier for this query - we want all suppliers
        filters_no_supplier = {k: v for k, v in filters.items() if k != 'supplier'}
        where_clause, params = self.build_filter_conditions(filters_no_supplier)
        
        query = f"""
        SELECT 
            supplier,
            DATE(timestamp) as date,
            COUNT(*) as total,
            SUM(CASE WHEN pass_fail = 'PASS' THEN 1 ELSE 0 END) as passed
        FROM component_tests 
        WHERE {where_clause}
        GROUP BY supplier, DATE(timestamp)
        ORDER BY date, supplier
        """
        
        df = pd.read_sql_query(query, conn, params=params)
        conn.close()
        
        if df.empty:
            return []
        
        # Calculate pass rates
        df['pass_rate'] = (df['passed'] / df['total'] * 100).round(2)
        
        # Create separate series for each supplier
        results = []
        for supplier in df['supplier'].unique():
            supplier_data = df[df['supplier'] == supplier]
            
            datapoints = []
            for _, row in supplier_data.iterrows():
                timestamp_ms = int(pd.to_datetime(row['date']).timestamp() * 1000)
                datapoints.append([row['pass_rate'], timestamp_ms])
            
            results.append({
                "target": f"{supplier} Pass Rate",
                "datapoints": datapoints
            })
        
        return results
    
    def get_component_pass_rates(self, filters, from_time, to_time):
        """Get pass rates by component type"""
        conn = sqlite3.connect(DB_FILE)
        
        # Don't filter by component_type for this query
        filters_no_component = {k: v for k, v in filters.items() if k != 'component_type'}
        where_clause, params = self.build_filter_conditions(filters_no_component)
        
        query = f"""
        SELECT 
            component_type,
            DATE(timestamp) as date,
            COUNT(*) as total,
            SUM(CASE WHEN pass_fail = 'PASS' THEN 1 ELSE 0 END) as passed
        FROM component_tests 
        WHERE {where_clause}
        GROUP BY component_type, DATE(timestamp)
        ORDER BY date, component_type
        """
        
        df = pd.read_sql_query(query, conn, params=params)
        conn.close()
        
        if df.empty:
            return []
        
        df['pass_rate'] = (df['passed'] / df['total'] * 100).round(2)
        
        results = []
        for comp_type in df['component_type'].unique():
            comp_data = df[df['component_type'] == comp_type]
            
            datapoints = []
            for _, row in comp_data.iterrows():
                timestamp_ms = int(pd.to_datetime(row['date']).timestamp() * 1000)
                datapoints.append([row['pass_rate'], timestamp_ms])
            
            results.append({
                "target": f"{comp_type.title()} Pass Rate",
                "datapoints": datapoints
            })
        
        return results
    
    def get_batch_pass_rates(self, filters, from_time, to_time):
        """Get pass rates by batch"""
        conn = sqlite3.connect(DB_FILE)
        
        filters_no_batch = {k: v for k, v in filters.items() if k != 'batch_id'}
        where_clause, params = self.build_filter_conditions(filters_no_batch)
        
        query = f"""
        SELECT 
            batch_id,
            COUNT(*) as total,
            SUM(CASE WHEN pass_fail = 'PASS' THEN 1 ELSE 0 END) as passed,
            MIN(timestamp) as batch_time
        FROM component_tests 
        WHERE {where_clause}
        GROUP BY batch_id
        ORDER BY batch_time
        LIMIT 20
        """
        
        df = pd.read_sql_query(query, conn, params=params)
        conn.close()
        
        if df.empty:
            return []
        
        df['pass_rate'] = (df['passed'] / df['total'] * 100).round(2)
        
        datapoints = []
        for _, row in df.iterrows():
            timestamp_ms = int(pd.to_datetime(row['batch_time']).timestamp() * 1000)
            datapoints.append([row['pass_rate'], timestamp_ms])
        
        return [{
            "target": "Batch Pass Rates",
            "datapoints": datapoints
        }]
    
    def get_suppliers(self):
        """Get list of all suppliers"""
        if not os.path.exists(DB_FILE):
            return []
        
        conn = sqlite3.connect(DB_FILE)
        query = "SELECT DISTINCT supplier FROM component_tests ORDER BY supplier"
        suppliers = [row[0] for row in conn.execute(query).fetchall()]
        conn.close()
        
        return ['All'] + suppliers
    
    def get_component_types(self):
        """Get list of all component types"""
        if not os.path.exists(DB_FILE):
            return []
        
        conn = sqlite3.connect(DB_FILE)
        query = "SELECT DISTINCT component_type FROM component_tests ORDER BY component_type"
        components = [row[0] for row in conn.execute(query).fetchall()]
        conn.close()
        
        return ['All'] + components
    
    def get_batches(self):
        """Get list of batch IDs (limited to recent)"""
        if not os.path.exists(DB_FILE):
            return []
        
        conn = sqlite3.connect(DB_FILE)
        query = """
        SELECT DISTINCT batch_id 
        FROM component_tests 
        ORDER BY timestamp DESC 
        LIMIT 50
        """
        batches = [row[0] for row in conn.execute(query).fetchall()]
        conn.close()
        
        return ['All'] + batches
    
    def get_summary_stats(self):
        """Get summary statistics"""
        if not os.path.exists(DB_FILE):
            return {"error": "Database not found"}
        
        conn = sqlite3.connect(DB_FILE)
        
        # Overall statistics
        overall_query = """
        SELECT 
            COUNT(*) as total_components,
            SUM(CASE WHEN pass_fail = 'PASS' THEN 1 ELSE 0 END) * 100.0 / COUNT(*) as pass_rate,
            COUNT(DISTINCT batch_id) as total_batches,
            COUNT(DISTINCT supplier) as suppliers,
            COUNT(DISTINCT component_type) as component_types,
            AVG(temperature_c) as avg_temp,
            MIN(DATE(timestamp)) as first_test,
            MAX(DATE(timestamp)) as last_test
        FROM component_tests
        """
        
        result = conn.execute(overall_query).fetchone()
        
        stats = {
            "total_components_tested": int(result[0]),
            "overall_pass_rate": round(result[1], 2),
            "total_batches": int(result[2]),
            "suppliers_count": int(result[3]),
            "component_types_count": int(result[4]),
            "average_temperature": round(result[5], 2),
            "test_period": f"{result[6]} to {result[7]}",
            "api_status": "healthy",
            "last_updated": datetime.now().isoformat()
        }
        
        conn.close()
        return stats
    
    def log_message(self, format, *args):
        """Custom log format"""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        print(f"[{timestamp}] {format % args}")

def start_server():
    """Start the advanced API server"""
    with socketserver.TCPServer(("", PORT), MatriqGoAdvancedAPIHandler) as httpd:
        print(f"ðŸš€ MatriqGo Advanced API Server running on http://localhost:{PORT}")
        print("ðŸ“Š Advanced endpoints with filtering:")
        print(f"   â€¢ http://localhost:{PORT}/ - API status")
        print(f"   â€¢ http://localhost:{PORT}/suppliers - List suppliers")
        print(f"   â€¢ http://localhost:{PORT}/components - List component types")
        print(f"   â€¢ http://localhost:{PORT}/batches - List batches")
        print(f"   â€¢ http://localhost:{PORT}/summary - Summary statistics")
        print(f"\nâœ¨ Features:")
        print(f"   â€¢ Grafana template variables support")
        print(f"   â€¢ Real-time filtering by supplier/component/batch")
        print(f"   â€¢ Proper time series aggregation")
        print(f"   â€¢ No data duplication")
        print(f"\nðŸ›‘ Press Ctrl+C to stop")
        
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nâ¹ï¸ Server stopped")

if __name__ == "__main__":
    if not os.path.exists(DB_FILE):
        print(f"âš ï¸  Warning: Database file '{DB_FILE}' not found!")
        print("ðŸ”§ Please run the data pipeline first")
    
    start_server()