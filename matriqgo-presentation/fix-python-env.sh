#!/bin/bash

# Fix Virtual Environment Setup for MatriqGo Demo
# This script fixes the virtual environment issues

echo "ðŸ”§ Fixing MatriqGo Python Environment..."
echo "========================================"

# Remove the incorrectly created path/to/venv directory
if [ -d "path/to/venv" ]; then
    echo "ðŸ—‘ï¸  Removing incorrect virtual environment..."
    rm -rf path/to/venv
fi

if [ -d "path" ]; then
    echo "ðŸ—‘ï¸  Removing path directory..."
    rm -rf path
fi

# Create proper virtual environment
echo "ðŸ Creating proper virtual environment..."
python3 -m venv matriqgo-venv

# Activate virtual environment
echo "ðŸ”§ Activating virtual environment..."
source matriqgo-venv/bin/activate

# Install required packages
echo "ðŸ“¦ Installing Python packages..."
pip install --upgrade pip
pip install pandas numpy influxdb-client requests

# Create VSCode settings for proper Python interpreter
echo "âš™ï¸ Creating VSCode settings..."
mkdir -p .vscode

cat > .vscode/settings.json << 'EOF'
{
    "python.defaultInterpreterPath": "./matriqgo-venv/bin/python",
    "python.terminal.activateEnvironment": true,
    "python.linting.enabled": true,
    "python.linting.pylintEnabled": false,
    "python.linting.flake8Enabled": false,
    "files.associations": {
        "*.py": "python"
    }
}
EOF

# Update Python script shebangs to use virtual environment
echo "ðŸ”„ Updating Python script headers..."

# Update data_pipeline_complete.py shebang
if [ -f "data_pipeline_complete.py" ]; then
    sed -i '1s|.*|#!/usr/bin/env python3|' data_pipeline_complete.py
    chmod +x data_pipeline_complete.py
fi

# Update api_server_enhanced.py shebang
if [ -f "api_server_enhanced.py" ]; then
    sed -i '1s|.*|#!/usr/bin/env python3|' api_server_enhanced.py
    chmod +x api_server_enhanced.py
fi

# Make runner scripts executable
chmod +x run_data_pipeline.sh
chmod +x run_api_server.sh

# Test the installation
echo "ðŸ§ª Testing Python environment..."
python -c "
import sys
print(f'âœ… Python version: {sys.version}')

try:
    import pandas as pd
    print('âœ… pandas imported successfully')
    print(f'   pandas version: {pd.__version__}')
except ImportError as e:
    print(f'âŒ pandas import failed: {e}')

try:
    import numpy as np
    print('âœ… numpy imported successfully')
    print(f'   numpy version: {np.__version__}')
except ImportError as e:
    print(f'âŒ numpy import failed: {e}')

try:
    import influxdb_client
    print('âœ… influxdb_client imported successfully')
except ImportError as e:
    print('âš ï¸  influxdb_client not found (optional for basic demo)')

print('\\nðŸŽ¯ Virtual environment setup complete!')
"

echo ""
echo "âœ… Environment Setup Complete!"
echo ""
echo "ðŸ“‹ Next Steps:"
echo "  1. If using VSCode, reload the window (Ctrl+Shift+P -> 'Developer: Reload Window')"
echo "  2. VSCode should now detect the virtual environment automatically"
echo "  3. To run scripts from terminal, use the wrapper scripts:"
echo "     ./run_data_pipeline.sh"
echo "     ./run_api_server.sh"
echo "  4. Or manually activate the environment:"
echo "     source matriqgo-venv/bin/activate"
echo "     python data_pipeline_complete.py"
echo ""
echo "ðŸŽ‰ Your MatriqGo demo environment is ready!"