#!/usr/bin/env python3
"""
Simple API Server Test - Use this if the advanced one isn't working
"""

import http.server
import socketserver
import json
import os

PORT = 8080

class SimpleTestHandler(http.server.BaseHTTPRequestHandler):
    
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        
        if self.path == '/search':
            response = ["Overall Pass Rate", "Daily Component Volume", "Average Temperature"]
            self.wfile.write(json.dumps(response).encode())
        else:
            response = {
                "message": "Simple MatriqGo Test API",
                "status": "working",
                "test_value": 90.15
            }
            self.wfile.write(json.dumps(response).encode())

    def do_POST(self):
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        
        # Return simple test data
        test_data = [
            {
                "target": "Overall Pass Rate",
                "datapoints": [[90.15, 1692921600000], [91.2, 1692926200000]]
            }
        ]
        self.wfile.write(json.dumps(test_data).encode())
    
    def log_message(self, format, *args):
        print(f"[API] {format % args}")

if __name__ == "__main__":
    with socketserver.TCPServer(("", PORT), SimpleTestHandler) as httpd:
        print(f"ðŸ§ª Simple Test API running on http://localhost:{PORT}")
        print("This API returns test data to verify Grafana connection")
        print("Press Ctrl+C to stop")
        httpd.serve_forever()