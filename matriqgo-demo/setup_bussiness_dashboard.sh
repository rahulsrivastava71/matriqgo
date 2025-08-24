#!/usr/bin/env bash

# setup_business_dashboard.sh - Import the user-friendly MatriqGo dashboard

echo "ðŸ“Š Setting up Business-Friendly MatriqGo Dashboard"
echo "================================================"

# Check if Grafana is running
if ! curl -s http://localhost:3000/api/health >/dev/null 2>&1; then
    echo "âŒ Grafana is not running on http://localhost:3000"
    echo "   Please start Grafana first with: podman-compose up -d"
    exit 1
fi

echo "âœ… Grafana is running"

# Check if dashboard file exists
if [ ! -f "matriqgo-business-dashboard.json" ]; then
    echo "âŒ Dashboard file not found: matriqgo-business-dashboard.json"
    echo "   Please ensure you have downloaded the business dashboard file"
    exit 1
fi

echo "âœ… Dashboard file found"

echo ""
echo "ðŸŽ¯ Dashboard Features:"
echo "  ðŸ“ˆ Quality Score - Shows 90.15% pass rate with color coding"
echo "  ðŸ“Š Daily Volume - Components tested each day"  
echo "  ðŸŒ¡ï¸  Lab Temperature - Environmental monitoring"
echo "  ðŸ“‹ Business Summary - Key performance indicators"
echo "  ðŸ† Supplier Ranking - Quality comparison by supplier"
echo "  ðŸ“ˆ 30-Day Trends - Quality consistency over time"
echo "  ðŸ’¼ Executive Summary - Business impact metrics"

echo ""
echo "ðŸ“‹ Manual Import Steps:"
echo "1. Open Grafana: http://localhost:3000"
echo "2. Login: admin / matriqgo123"
echo "3. Click '+' (Plus) â†’ Import"
echo "4. Click 'Upload JSON file'"
echo "5. Select: matriqgo-business-dashboard.json"
echo "6. Select Data Source: matriqgo-api"
echo "7. Click 'Import'"

echo ""
echo "âœ… The new dashboard will show:"
echo "  ðŸŽ¯ Clear business metrics anyone can understand"
echo "  ðŸ“Š Color-coded quality indicators (Red/Yellow/Green)"
echo "  ðŸ’¼ Executive summary with KPIs"
echo "  ðŸ­ Supplier performance comparison"
echo "  ðŸ“ˆ Trend analysis with business context"
echo "  ðŸ’¡ Explanatory text for each metric"

echo ""
echo "ðŸš€ Ready to impress customers with professional quality metrics!"