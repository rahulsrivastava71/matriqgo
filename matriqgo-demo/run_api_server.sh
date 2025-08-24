#!/usr/bin/env bash
#
# Enhanced API Server Runner with Port Check
#
PORT=8080

echo "🚀 Starting MatriqGo API Server..."

# Function to check if a port is in use
port_in_use() {
  lsof -i :"$PORT" -t >/dev/null 2>&1
}

# If port is in use, prompt the user
if port_in_use; then
  echo "⚠️  Port $PORT is already in use."
  read -p "Do you want to kill the process using port $PORT and continue? (y/n) " yn
  case $yn in
    [Yy]* )
      pid=$(lsof -i :"$PORT" -t)
      echo "🛑 Killing process $pid on port $PORT..."
      kill -9 $pid
      echo "✅ Process $pid killed."
      ;;
    * )
      echo "❌ Aborting. Please free port $PORT and retry."
      exit 1
      ;;
  esac
fi

# Activate virtual environment
if [ -d "matriqgo-venv" ]; then
  echo "🔧 Activating virtual environment..."
  source matriqgo-venv/bin/activate
else
  echo "❌ Virtual environment matriqgo-venv not found! Run fix_python_env.sh first."
  exit 1
fi

# Verify required Python libraries
echo "🔍 Checking Python libraries..."
python - <<'PYCODE'
try:
    import pandas, numpy
    print("✅ pandas and numpy are available")
except ImportError as e:
    print("❌ Missing libraries:", e)
    exit(1)
PYCODE

# Check if database exists
if [ ! -f "matriqgo_testing.db" ]; then
    echo "âš ï¸  Database not found. Please run the data pipeline first:"
    echo "   ./run_data_pipeline.sh"
    echo ""
fi

# Run the API server
echo "ðŸŒ Starting API server on http://localhost:8080..."
python api_server_advanced.py