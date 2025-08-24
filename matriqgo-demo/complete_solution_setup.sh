#!/usr/bin/env bash

# complete_solution_setup.sh - Setup the advanced MatriqGo dashboard with filtering

echo "ðŸš€ Setting up Complete MatriqGo Solution with Filtering"
echo "======================================================="

# Check if required files exist
echo "ðŸ” Checking required files..."

if [ ! -f "matriqgo_sample_data.csv" ]; then
    echo "âŒ matriqgo_sample_data.csv not found!"
    echo "   Please ensure the sample data file is in this directory"
    exit 1
fi

if [ ! -f "api_server_advanced.py" ]; then
    echo "âŒ api_server_advanced.py not found!"
    echo "   Please download the advanced API server file"
    exit 1
fi

if [ ! -f "matriqgo-advanced-dashboard.json" ]; then
    echo "âŒ matriqgo-advanced-dashboard.json not found!"
    echo "   Please download the advanced dashboard file"
    exit 1
fi

echo "âœ… All required files found"

# Stop any existing API server
echo "ðŸ›‘ Stopping any existing API server..."
pkill -f "api_server" || true
sleep 2

# Run data pipeline if database doesn't exist or is old
if [ ! -f "matriqgo_testing.db" ] || [ "matriqgo_sample_data.csv" -nt "matriqgo_testing.db" ]; then
    echo "ðŸ”„ Running data pipeline to create/update database..."
    
    if [ -f "data_pipeline_complete.py" ]; then
        python data_pipeline_complete.py
    elif [ -f "data_pipeline_universal.py" ]; then
        python data_pipeline_universal.py
    else
        echo "âŒ No data pipeline found!"
        echo "   Please ensure data_pipeline_complete.py exists"
        exit 1
    fi
    
    if [ ! -f "matriqgo_testing.db" ]; then
        echo "âŒ Database creation failed!"
        exit 1
    fi
    
    echo "âœ… Database created/updated successfully"
else
    echo "âœ… Database is up to date"
fi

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

# Check database contents
echo "ðŸ“Š Checking database contents..."
python3 -c "
import sqlite3
import pandas as pd

conn = sqlite3.connect('matriqgo_testing.db')

# Check component tests table
test_count = conn.execute('SELECT COUNT(*) FROM component_tests').fetchone()[0]
print(f'   â€¢ Component tests: {test_count:,} records')

# Check suppliers
suppliers = conn.execute('SELECT DISTINCT supplier FROM component_tests').fetchall()
print(f'   â€¢ Suppliers: {[s[0] for s in suppliers]}')

# Check component types  
components = conn.execute('SELECT DISTINCT component_type FROM component_tests').fetchall()
print(f'   â€¢ Component types: {[c[0] for c in components]}')

# Check date range
dates = conn.execute('SELECT MIN(DATE(timestamp)), MAX(DATE(timestamp)) FROM component_tests').fetchone()
print(f'   â€¢ Date range: {dates[0]} to {dates[1]}')

conn.close()
"

# Start the advanced API server in background
echo "ðŸŒ Starting advanced API server..."
python api_server_advanced.py &
API_PID=$!

# Wait for API server to start
sleep 3

# Test API server
echo "ðŸ§ª Testing API server..."
if curl -s http://localhost:8080/summary | grep -q "total_components_tested"; then
    echo "âœ… API server is responding correctly"
    
    # Show summary stats
    echo "ðŸ“ˆ Current database statistics:"
    curl -s http://localhost:8080/summary | python3 -c "
import json, sys
data = json.load(sys.stdin)
print(f'   â€¢ Total components: {data[\"total_components_tested\"]:,}')
print(f'   â€¢ Pass rate: {data[\"overall_pass_rate\"]}%')
print(f'   â€¢ Suppliers: {data[\"suppliers_count\"]}')
print(f'   â€¢ Component types: {data[\"component_types_count\"]}')
print(f'   â€¢ Test period: {data[\"test_period\"]}')
"
else
    echo "âŒ API server is not responding correctly"
    kill $API_PID 2>/dev/null
    exit 1
fi

echo ""
echo "ðŸŽ¯ SETUP COMPLETE!"
echo ""
echo "ðŸ“Š Next Steps:"
echo "1. Open Grafana: http://localhost:3000"
echo "2. Login: admin / matriqgo123"
echo "3. Go to Dashboards â†’ Import"
echo "4. Upload: matriqgo-advanced-dashboard.json"
echo "5. Set Data Source: matriqgo-api (http://localhost:8080)"
echo "6. Import the dashboard"
echo ""
echo "âœ¨ New Features in This Dashboard:"
echo "  ðŸ”½ Dropdown filters for Supplier and Component Type"
echo "  ðŸ“Š All charts update based on selected filters"
echo "  ðŸ“ˆ Proper time series without data duplication"
echo "  ðŸ† Supplier comparison charts"
echo "  ðŸ“‹ Component type performance analysis"
echo "  ðŸ’¼ Business context and KPI explanations"
echo ""
echo "ðŸŽ® How to Use:"
echo "  1. Select 'Murata' from Supplier dropdown â†’ see only Murata data"
echo "  2. Select 'resistor' from Component dropdown â†’ see only resistor data"
echo "  3. Select 'All' to see combined data"
echo "  4. Charts automatically update with your selections"
echo ""
echo "ðŸŒ API Server Status:"
echo "  â€¢ Running on: http://localhost:8080"
echo "  â€¢ Process ID: $API_PID"
echo "  â€¢ Stop with: kill $API_PID"
echo ""
echo "ðŸ“ž Support Endpoints:"
echo "  â€¢ Summary: curl http://localhost:8080/summary"
echo "  â€¢ Suppliers: curl http://localhost:8080/suppliers"
echo "  â€¢ Components: curl http://localhost:8080/components"
echo ""
echo "ðŸŽ‰ Your advanced MatriqGo dashboard is ready!"