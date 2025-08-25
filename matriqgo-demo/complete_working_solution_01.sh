#!/usr/bin/env bash

# complete_working_solution.sh - Final solution that will definitely work

echo "🚀 MatriqGo Complete Working Solution"
echo "===================================="
echo "This script will set up a working dashboard with real data"
echo ""

# Step 1: Stop any existing API servers
echo "1️⃣ Stopping existing API servers..."
pkill -f "api_server" || true
pkill -f "python.*8080" || true
sleep 2

# Step 2: Check if database exists
echo "2️⃣ Checking database..."
if [ -f "matriqgo_testing.db" ]; then
    echo "✅ Database found"
    
# Check if virtual environment exists
if [ ! -d "path/to/venv" ]; then
    echo "Virtual environment not found!"
    echo "Creating virtual environment..."
    python3 -m venv matriqgo-venv
    source matriqgo-venv/bin/activate
    pip install pandas numpy influxdb-client requests
else
    # Activate the existing virtual environment
    echo "Activating virtual environment..."
    source path/to/venv/bin/activate
fi

    # Show database stats
    python3 -c "
import sqlite3
conn = sqlite3.connect('matriqgo_testing.db')
try:
    count = conn.execute('SELECT COUNT(*) FROM component_tests').fetchone()[0]
    print(f'   📊 Records: {count:,}')
    
    suppliers = [row[0] for row in conn.execute('SELECT DISTINCT supplier FROM component_tests LIMIT 3').fetchall()]
    print(f'   🏭 Suppliers: {suppliers}')
    
    dates = conn.execute('SELECT MIN(DATE(timestamp)), MAX(DATE(timestamp)) FROM component_tests').fetchone()
    print(f'   📅 Dates: {dates[0]} to {dates[1]}')
except Exception as e:
    print(f'   ❌ Database error: {e}')
finally:
    conn.close()
"
else
    echo "❌ Database not found!"
    echo "   Creating database with sample data..."
    
    # Create minimal database with sample data
    python3 -c "
import sqlite3
import pandas as pd
from datetime import datetime, timedelta
import numpy as np

conn = sqlite3.connect('matriqgo_testing.db')

# Create table
conn.execute('''
CREATE TABLE component_tests (
    id INTEGER PRIMARY KEY,
    timestamp TEXT,
    batch_id TEXT,
    component_id TEXT,
    component_type TEXT,
    supplier TEXT,
    nominal_value REAL,
    measured_value REAL,
    pass_fail TEXT,
    temperature_c REAL,
    humidity_percent REAL,
    deviation_percent REAL
)
''')

# Generate sample data
data = []
suppliers = ['Yageo', 'Murata', 'TDK', 'Samsung', 'Vishay']
components = ['resistor', 'capacitor', 'inductor']

for i in range(1000):
    supplier = np.random.choice(suppliers)
    comp_type = np.random.choice(components)
    nominal = 1000.0
    measured = nominal * (1 + np.random.normal(0, 0.02))
    deviation = abs(measured - nominal) / nominal * 100
    pass_fail = 'PASS' if deviation <= 5.0 else 'FAIL'
    
    data.append({
        'timestamp': (datetime.now() - timedelta(days=np.random.randint(0, 7))).strftime('%Y-%m-%d %H:%M:%S'),
        'batch_id': f'BATCH_{i//50:03d}',
        'component_id': f'C{i:04d}',
        'component_type': comp_type,
        'supplier': supplier,
        'nominal_value': nominal,
        'measured_value': measured,
        'pass_fail': pass_fail,
        'temperature_c': 25 + np.random.normal(0, 2),
        'humidity_percent': 45 + np.random.normal(0, 3),
        'deviation_percent': deviation
    })

df = pd.DataFrame(data)
df.to_sql('component_tests', conn, if_exists='append', index=False)
conn.close()

print('✅ Sample database created with 1000 records')
"
fi

# Step 3: Start the fixed API server
echo ""
echo "3️⃣ Starting fixed API server..."
if [ -f "api_server_fixed_01.py" ]; then
    python3 api_server_fixed_01.py &
    API_PID=$!
    echo "   ✅ API server started (PID: $API_PID)"
    
    # Wait and test
    sleep 3
    if curl -s http://localhost:8080/ | grep -q "MatriqGo"; then
        echo "   ✅ API server responding"
    else
        echo "   ❌ API server not responding"
        kill $API_PID 2>/dev/null
        exit 1
    fi
else
    echo "   ❌ api_server_fixed.py not found!"
    echo "   Please download the fixed API server file"
    exit 1
fi

# Step 4: Test API endpoints
echo ""
echo "4️⃣ Testing API endpoints..."

echo "   Testing /search endpoint..."
if curl -s http://localhost:8080/search | grep -q "overall_pass_rate"; then
    echo "   ✅ /search working"
else
    echo "   ❌ /search failed"
fi

echo "   Testing POST /query endpoint..."
response=$(curl -s -X POST http://localhost:8080/query \
  -H "Content-Type: application/json" \
  -d '{"targets":[{"target":"overall_pass_rate"}],"range":{"from":"now-7d","to":"now"}}')

if echo "$response" | grep -q "datapoints"; then
    echo "   ✅ POST /query working"
    echo "   📊 Sample response:"
    echo "$response" | python3 -c "
import json, sys
try:
    data = json.load(sys.stdin)
    for item in data[:1]:
        target = item.get('target', 'Unknown')
        points = len(item.get('datapoints', []))
        print(f'      • {target}: {points} data points')
        if item.get('datapoints'):
            print(f'        Sample: {item[\"datapoints\"][0]}')
except:
    print('      ❌ Invalid JSON response')
"
else
    echo "   ❌ POST /query failed"
    echo "   Response: $response"
fi

# Step 5: Check Grafana
echo ""
echo "5️⃣ Checking Grafana..."
if curl -s http://localhost:3000/api/health | grep -q "ok"; then
    echo "   ✅ Grafana is running"
else
    echo "   ❌ Grafana not running"
    echo "   Start with: podman-compose up -d"
    exit 1
fi

# Step 6: Final instructions
echo ""
echo "🎯 SETUP COMPLETE!"
echo ""
echo "📋 Next Steps to Create Working Dashboard:"
echo ""
echo "1. Open Grafana: http://localhost:3000"
echo "   Login: admin / matriqgo123"
echo ""
echo "2. Create/Check Data Source:"
echo "   • Go to: Configuration → Data Sources"
echo "   • Find 'MatriqGo-local' or create new one:"
echo "     - Type: SimpleJSON"
echo "     - Name: MatriqGo-local"
echo "     - URL: http://host.containers.internal:8080"
echo "     - Save & Test → should show green checkmark"
echo ""
echo "3. Import Working Dashboard:"
echo "   • Go to: + → Import"
echo "   • Upload: working-dashboard.json"
echo "   • Select Data Source: MatriqGo-local"
echo "   • Import"
echo ""
echo "4. Expected Results:"
echo "   ✅ Quality Pass Rate: ~90% (green background)"
echo "   ✅ Daily Volume: ~4000 components"
echo "   ✅ Lab Temperature: ~25°C"
echo "   ✅ Trend charts with data points"
echo ""
echo "🔧 API Server Status:"
echo "   • Running on: http://localhost:8080"
echo "   • Process ID: $API_PID"
echo "   • Logs: Watch terminal for debug info"
echo "   • Stop: kill $API_PID"
echo ""
echo "🧪 Test Commands:"
echo "   curl http://localhost:8080/"
echo "   curl http://localhost:8080/search"
echo ""
echo "📞 If Still Having Issues:"
echo "   1. Check API logs in terminal"
echo "   2. Verify data source URL in Grafana"
echo "   3. Use 'Explore' in Grafana to test queries"
echo ""
echo "🎉 Your MatriqGo dashboard should now work!"