#!/usr/bin/env bash

# streamlit_setup.sh - Complete Streamlit setup for MatriqGo dashboard

echo "🚀 MatriqGo Streamlit Dashboard Setup"
echo "===================================="

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 not found. Please install Python first."
    echo "   Download from: https://www.python.org/downloads/"
    exit 1
fi

echo "✅ Python found: $(python3 --version)"

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 not found. Installing pip..."
    python3 -m ensurepip --upgrade
fi

echo "✅ pip found: $(pip3 --version)"

# Install required packages
echo ""
echo "📦 Installing required packages..."
echo "   This may take a few minutes..."

python3 -m venv path/to/venv
source path/to/venv/bin/activate

# Upgrade pip first
python3 -m pip install --upgrade pip

# Install packages one by one with error checking
echo "   Installing streamlit..."
python3 -m pip install streamlit

echo "   Installing plotly..."
python3 -m pip install plotly

echo "   Installing pandas..."
python3 -m pip install pandas

echo "   Installing sqlite3 (usually built-in)..."
# sqlite3 is usually built into Python, but let's check
python3 -c "import sqlite3; print('✅ sqlite3 is available')" || echo "❌ sqlite3 not available"

# Verify installations
echo ""
echo "🧪 Verifying installations..."

# Test streamlit
if python3 -c "import streamlit; print('✅ Streamlit installed:', streamlit.__version__)" 2>/dev/null; then
    STREAMLIT_OK=true
else
    echo "❌ Streamlit installation failed"
    STREAMLIT_OK=false
fi

# Test plotly
if python3 -c "import plotly; print('✅ Plotly installed:', plotly.__version__)" 2>/dev/null; then
    PLOTLY_OK=true
else
    echo "❌ Plotly installation failed"
    PLOTLY_OK=false
fi

# Test pandas
if python3 -c "import pandas; print('✅ Pandas installed:', pandas.__version__)" 2>/dev/null; then
    PANDAS_OK=true
else
    echo "❌ Pandas installation failed"
    PANDAS_OK=false
fi

# Check if everything is OK
if [ "$STREAMLIT_OK" = true ] && [ "$PLOTLY_OK" = true ] && [ "$PANDAS_OK" = true ]; then
    echo ""
    echo "🎉 All packages installed successfully!"
    echo ""
    echo "🚀 To run the dashboard:"
    echo "   python3 -m streamlit run streamlit_dashboard.py"
    echo ""
    echo "   Or if streamlit is in PATH:"
    echo "   streamlit run streamlit_dashboard.py"
    echo ""
    echo "🌐 Dashboard will open at: http://localhost:8501"
else
    echo ""
    echo "❌ Some packages failed to install"
    echo "🔧 Try these alternative installation methods:"
    echo ""
    echo "Method 1 - Use pip directly:"
    echo "   pip install streamlit plotly pandas"
    echo ""
    echo "Method 2 - Use pip3:"
    echo "   pip3 install streamlit plotly pandas"
    echo ""
    echo "Method 3 - User installation:"
    echo "   python3 -m pip install --user streamlit plotly pandas"
    echo ""
    echo "Method 4 - Force reinstall:"
    echo "   python3 -m pip install --force-reinstall streamlit plotly pandas"
fi

echo ""
echo "📋 Alternative ways to run Streamlit:"
echo "   1. python3 -m streamlit run streamlit_dashboard.py"
echo "   2. python -m streamlit run streamlit_dashboard.py" 
echo "   3. streamlit run streamlit_dashboard.py (if in PATH)"
echo ""
echo "🆘 If still having issues:"
echo "   1. Restart your terminal"
echo "   2. Try: source ~/.bashrc or source ~/.zshrc"
echo "   3. Check: which python3 && which pip3"