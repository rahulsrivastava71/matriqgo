#!/bin/bash

# MatriqGo Data Pipeline Runner with Virtual Environment
# This script activates the virtual environment and runs the data pipeline

echo "Starting MatriqGo Data Pipeline..."

# Check if virtual environment exists
if [ ! -d "path/to/venv" ]; then
    echo "Virtual environment not found!"
    echo "Creating virtual environment..."
    python3 -m venv matriqgo-venv
    source matriqgo-venv/bin/activate
    pip install pandas numpy influxdb-client requests python-pptx
else
    # Activate the existing virtual environment
    echo "Activating virtual environment..."
    source path/to/venv/bin/activate
fi

# Check if required libraries are available
echo "Checking Python libraries..."
python -c "import pandas, numpy; print('Libraries available')" || {
    echo "Libraries not found. Installing..."
    pip install pandas numpy influxdb-client requests openpyxl xlrd pyarrow fastparquet
}

# Run the data pipeline
echo "Running demo presentation..."
python create_matriqgo_ppt.py

echo "Demo completed!"
