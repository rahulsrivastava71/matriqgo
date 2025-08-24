#!/bin/bash

echo "ðŸ§ª Testing MatriqGo Demo Setup..."
echo "=================================="

# Test 1: Check podman-compose.yml exists and is not empty
echo "ðŸ“„ Checking podman-compose.yml..."
if [ -f "podman-compose.yml" ] && [ -s "podman-compose.yml" ]; then
    echo "âœ… podman-compose.yml exists and is not empty"
else
    echo "âŒ podman-compose.yml is missing or empty"
    exit 1
fi

# Test 2: Check virtual environment
echo "ðŸ Checking Python virtual environment..."
if [ -d "matriqgo-venv" ]; then
    source matriqgo-venv/bin/activate
    if python -c "import pandas, numpy" 2>/dev/null; then
        echo "âœ… Python virtual environment and libraries OK"
    else
        echo "âŒ Python libraries not working"
        exit 1
    fi
else
    echo "âŒ Virtual environment not found"
    exit 1
fi

# Test 3: Check required files exist
echo "ðŸ“ Checking required files..."
files=("matriqgo_sample_data.csv" "data_pipeline_complete.py" "api_server_enhanced.py")
for file in "${files[@]}"; do
    if [ -f "$file" ]; then
        echo "âœ… $file exists"
    else
        echo "âŒ $file is missing"
        exit 1
    fi
done

# Test 4: Check podman is working
echo "ðŸ‹ Checking Podman..."
if command -v podman >/dev/null 2>&1; then
    if podman system info >/dev/null 2>&1; then
        echo "âœ… Podman is working"
    else
        echo "âš ï¸  Podman service may need to be started"
    fi
else
    echo "âŒ Podman not found"
    exit 1
fi

# Test 5: Check podman-compose
echo "ðŸ”§ Checking podman-compose..."
if command -v podman-compose >/dev/null 2>&1; then
    echo "âœ… podman-compose is available"
else
    echo "âŒ podman-compose not found"
    exit 1
fi

echo ""
echo "ðŸŽ‰ All tests passed! Your MatriqGo demo setup is ready!"
echo ""
echo "ðŸš€ To start the demo:"
echo "  1. podman-compose up -d"
echo "  2. ./run_data_pipeline.sh"
echo "  3. ./run_api_server.sh"
echo "  4. Open http://localhost:3000 (Grafana)"
echo "  5. Open http://localhost:8080/stats (API)"