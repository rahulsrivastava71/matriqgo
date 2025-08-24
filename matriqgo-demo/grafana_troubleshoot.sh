#!/usr/bin/env bash

# grafana_troubleshoot.sh - Complete Grafana troubleshooting script

echo "ðŸ”§ MatriqGo Grafana Troubleshooting Tool"
echo "========================================"

# Step 1: Check if API server is running
echo "1ï¸âƒ£ Checking API server status..."
if curl -s http://localhost:8080/ | grep -q "MatriqGo"; then
    echo "âœ… API server is running"
    
    # Test specific endpoints
    echo "   Testing /summary endpoint..."
    if curl -s http://localhost:8080/summary | grep -q "total_components"; then
        echo "   âœ… /summary endpoint working"
        
        # Show sample data
        echo "   ðŸ“Š Sample data:"
        curl -s http://localhost:8080/summary | python3 -c "
import json, sys
try:
    data = json.load(sys.stdin)
    print(f'      â€¢ Components: {data.get(\"total_components_tested\", \"N/A\")}')
    print(f'      â€¢ Pass rate: {data.get(\"overall_pass_rate\", \"N/A\")}%')
    print(f'      â€¢ Suppliers: {data.get(\"suppliers_count\", \"N/A\")}')
except:
    print('      âŒ Invalid JSON response')
"
    else
        echo "   âŒ /summary endpoint not working"
    fi
    
    echo "   Testing /search endpoint..."
    if curl -s http://localhost:8080/search | grep -q "Overall Pass Rate"; then
        echo "   âœ… /search endpoint working"
    else
        echo "   âŒ /search endpoint not working"
    fi
    
else
    echo "âŒ API server is NOT running"
    echo "   Please start it with: python api_server_advanced.py"
    echo "   Or: ./run_api_server.sh"
    exit 1
fi

echo ""

# Step 2: Check database
echo "2ï¸âƒ£ Checking database..."
if [ -f "matriqgo_testing.db" ]; then
    echo "âœ… Database file exists"
    
    # Check database contents
    python3 -c "
import sqlite3
conn = sqlite3.connect('matriqgo_testing.db')
try:
    count = conn.execute('SELECT COUNT(*) FROM component_tests').fetchone()[0]
    print(f'   ðŸ“Š Database contains {count:,} component test records')
    
    # Check suppliers
    suppliers = [row[0] for row in conn.execute('SELECT DISTINCT supplier FROM component_tests LIMIT 5').fetchall()]
    print(f'   ðŸ­ Suppliers: {suppliers}')
    
    # Check date range
    dates = conn.execute('SELECT MIN(DATE(timestamp)), MAX(DATE(timestamp)) FROM component_tests').fetchone()
    print(f'   ðŸ“… Date range: {dates[0]} to {dates[1]}')
    
except Exception as e:
    print(f'   âŒ Database error: {e}')
finally:
    conn.close()
"
else
    echo "âŒ Database file not found"
    echo "   Run: python data_pipeline_complete.py"
    exit 1
fi

echo ""

# Step 3: Check Grafana
echo "3ï¸âƒ£ Checking Grafana..."
if curl -s http://localhost:3000/api/health | grep -q "ok"; then
    echo "âœ… Grafana is running"
else
    echo "âŒ Grafana is NOT running"
    echo "   Start with: podman-compose up -d"
    exit 1
fi

echo ""

# Step 4: Test data source connection
echo "4ï¸âƒ£ Testing data source connection..."
echo "   Simulating Grafana query to API..."

# Test POST query
response=$(curl -s -X POST http://localhost:8080/query \
  -H "Content-Type: application/json" \
  -d '{
    "targets": [{"target": "Overall Pass Rate"}],
    "range": {"from": "now-30d", "to": "now"},
    "scopedVars": {}
  }')

echo "   API Response:"
echo "$response" | python3 -c "
import json, sys
try:
    data = json.load(sys.stdin)
    if isinstance(data, list) and len(data) > 0:
        print('   âœ… API returned data')
        for item in data[:2]:  # Show first 2 items
            target = item.get('target', 'Unknown')
            datapoints = item.get('datapoints', [])
            print(f'      â€¢ {target}: {len(datapoints)} data points')
            if datapoints:
                print(f'        Sample: {datapoints[0]}')
    else:
        print('   âŒ API returned empty data')
        print(f'   Raw response: {data}')
except Exception as e:
    print(f'   âŒ API response error: {e}')
    print(f'   Raw response: {sys.stdin.read()}')
"

echo ""

# Step 5: Provide fix instructions
echo "5ï¸âƒ£ Fix Instructions:"
echo ""

if curl -s http://localhost:8080/summary | grep -q "total_components"; then
    echo "âœ… API is working. The issue is likely in Grafana configuration."
    echo ""
    echo "ðŸ”§ GRAFANA FIXES:"
    echo "1. Check Data Source Configuration:"
    echo "   â€¢ Go to: Configuration â†’ Data Sources"
    echo "   â€¢ Find: MatriqGo-API"
    echo "   â€¢ URL should be: http://localhost:8080"
    echo "   â€¢ Click 'Save & Test' - should show green checkmark"
    echo ""
    echo "2. If Data Source doesn't exist, create it:"
    echo "   â€¢ Click 'Add data source'"
    echo "   â€¢ Search for: 'JSON API' or 'SimpleJSON'"
    echo "   â€¢ Name: MatriqGo-API"
    echo "   â€¢ URL: http://localhost:8080"
    echo "   â€¢ Save & Test"
    echo ""
    echo "3. Fix Panel Query:"
    echo "   â€¢ In panel edit mode"
    echo "   â€¢ Query section: select 'Overall Pass Rate' from dropdown"
    echo "   â€¢ OR type: Overall Pass Rate"
    echo "   â€¢ Change visualization to 'Stat' (not Time series)"
    echo ""
else
    echo "âŒ API is not working properly."
    echo ""
    echo "ðŸ”§ API FIXES:"
    echo "1. Restart API server:"
    echo "   pkill -f api_server"
    echo "   python api_server_advanced.py"
    echo ""
    echo "2. Check database:"
    echo "   python data_pipeline_complete.py"
    echo ""
fi

echo "6ï¸âƒ£ Quick Test Commands:"
echo "   â€¢ Test API: curl http://localhost:8080/summary"
echo "   â€¢ Test Grafana: curl http://localhost:3000/api/health"
echo "   â€¢ Restart API: python api_server_advanced.py"
echo "   â€¢ Restart Grafana: podman-compose restart grafana"
echo ""
echo "ðŸ“ž If still having issues, run this script again after each fix!"