#!/usr/bin/env bash

# verify_influxdb_setup.sh - Check InfluxDB data structure for Grafana

echo "🔍 InfluxDB Setup Verification for MatriqGo Dashboard"
echo "=================================================="

INFLUX_URL="http://localhost:8086"
DATABASE="matriqgo"

echo "1️⃣ Testing InfluxDB connection..."
if curl -s "$INFLUX_URL/ping" | grep -q "X-Influxdb-Version"; then
    echo "✅ InfluxDB is responding"
    VERSION=$(curl -s "$INFLUX_URL/ping" | grep -o 'X-Influxdb-Version: [0-9.]*' | cut -d' ' -f2)
    echo "   Version: $VERSION"
else
    echo "❌ InfluxDB is not responding at $INFLUX_URL"
    echo "   Check if InfluxDB container is running"
    exit 1
fi

echo ""
echo "2️⃣ Checking databases..."
DATABASES=$(curl -s -G "$INFLUX_URL/query" --data-urlencode "q=SHOW DATABASES" | python3 -c "
import json, sys
try:
    data = json.load(sys.stdin)
    databases = [row[0] for row in data['results'][0]['series'][0]['values']]
    print(' '.join(databases))
except:
    print('error')
")

if echo "$DATABASES" | grep -q "$DATABASE"; then
    echo "✅ Database '$DATABASE' found"
else
    echo "❌ Database '$DATABASE' not found"
    echo "   Available databases: $DATABASES"
    echo "   You may need to update DATABASE variable in this script"
fi

echo ""
echo "3️⃣ Checking measurements..."
MEASUREMENTS=$(curl -s -G "$INFLUX_URL/query" \
    --data-urlencode "db=$DATABASE" \
    --data-urlencode "q=SHOW MEASUREMENTS" | python3 -c "
import json, sys
try:
    data = json.load(sys.stdin)
    measurements = [row[0] for row in data['results'][0]['series'][0]['values']]
    print(' '.join(measurements))
except:
    print('error')
")

echo "   Measurements found: $MEASUREMENTS"

if echo "$MEASUREMENTS" | grep -q "component_test"; then
    echo "✅ 'component_test' measurement found"
    MEASUREMENT="component_test"
elif echo "$MEASUREMENTS" | grep -q "component_tests"; then
    echo "✅ 'component_tests' measurement found"
    MEASUREMENT="component_tests"
else
    echo "❌ No component testing measurement found"
    echo "   You may need to update measurement name in dashboard queries"
    MEASUREMENT=$(echo "$MEASUREMENTS" | head -n1)
    echo "   Using first measurement: $MEASUREMENT"
fi

echo ""
echo "4️⃣ Checking tag keys..."
TAG_KEYS=$(curl -s -G "$INFLUX_URL/query" \
    --data-urlencode "db=$DATABASE" \
    --data-urlencode "q=SHOW TAG KEYS FROM \"$MEASUREMENT\"" | python3 -c "
import json, sys
try:
    data = json.load(sys.stdin)
    keys = [row[0] for row in data['results'][0]['series'][0]['values']]
    print(' '.join(keys))
except:
    print('error')
")

echo "   Tag keys found: $TAG_KEYS"

# Check for required tags
for TAG in "supplier" "component_type" "batch_id" "pass_fail"; do
    if echo "$TAG_KEYS" | grep -q "$TAG"; then
        echo "   ✅ Tag '$TAG' found"
    else
        echo "   ❌ Tag '$TAG' missing"
    fi
done

echo ""
echo "5️⃣ Checking tag values..."

# Check supplier values
echo "   Supplier values:"
curl -s -G "$INFLUX_URL/query" \
    --data-urlencode "db=$DATABASE" \
    --data-urlencode "q=SHOW TAG VALUES FROM \"$MEASUREMENT\" WITH KEY = \"supplier\"" | python3 -c "
import json, sys
try:
    data = json.load(sys.stdin)
    values = [row[1] for row in data['results'][0]['series'][0]['values']]
    print(f'      {values}')
except Exception as e:
    print(f'      Error: {e}')
"

# Check component types
echo "   Component types:"
curl -s -G "$INFLUX_URL/query" \
    --data-urlencode "db=$DATABASE" \
    --data-urlencode "q=SHOW TAG VALUES FROM \"$MEASUREMENT\" WITH KEY = \"component_type\"" | python3 -c "
import json, sys
try:
    data = json.load(sys.stdin)
    values = [row[1] for row in data['results'][0]['series'][0]['values']]
    print(f'      {values}')
except Exception as e:
    print(f'      Error: {e}')
"

echo ""
echo "6️⃣ Checking field keys..."
FIELD_KEYS=$(curl -s -G "$INFLUX_URL/query" \
    --data-urlencode "db=$DATABASE" \
    --data-urlencode "q=SHOW FIELD KEYS FROM \"$MEASUREMENT\"" | python3 -c "
import json, sys
try:
    data = json.load(sys.stdin)
    keys = [row[0] for row in data['results'][0]['series'][0]['values']]
    print(' '.join(keys))
except:
    print('error')
")

echo "   Field keys found: $FIELD_KEYS"

# Check for expected fields
for FIELD in "measured_value" "temperature_c" "deviation_percent"; do
    if echo "$FIELD_KEYS" | grep -q "$FIELD"; then
        echo "   ✅ Field '$FIELD' found"
    else
        echo "   ❌ Field '$FIELD' missing"
    fi
done

echo ""
echo "7️⃣ Sample data query..."
echo "   Testing basic query:"
curl -s -G "$INFLUX_URL/query" \
    --data-urlencode "db=$DATABASE" \
    --data-urlencode "q=SELECT * FROM \"$MEASUREMENT\" LIMIT 3" | python3 -c "
import json, sys
try:
    data = json.load(sys.stdin)
    series = data['results'][0].get('series', [])
    if series:
        columns = series[0]['columns']
        values = series[0]['values']
        print(f'      Columns: {columns}')
        print(f'      Sample records: {len(values)}')
        for i, row in enumerate(values):
            print(f'        Row {i+1}: {dict(zip(columns, row))}')
    else:
        print('      No data found')
except Exception as e:
    print(f'      Error: {e}')
"

echo ""
echo "🎯 SUMMARY FOR GRAFANA DASHBOARD:"
echo ""
echo "📊 Use these settings in Grafana:"
echo "   • Database: $DATABASE"
echo "   • Measurement: $MEASUREMENT"
echo "   • InfluxDB URL: $INFLUX_URL"
echo ""
echo "🔧 Template variable queries:"
echo "   • Supplier: SHOW TAG VALUES FROM \"$MEASUREMENT\" WITH KEY = \"supplier\""
echo "   • Component: SHOW TAG VALUES FROM \"$MEASUREMENT\" WITH KEY = \"component_type\""
echo "   • Batch: SHOW TAG VALUES FROM \"$MEASUREMENT\" WITH KEY = \"batch_id\""
echo ""
echo "✅ Ready to import InfluxDB dashboard!"