#!/usr/bin/env bash

# cleanup_demo.sh
# Deletes all automatically generated demo files except matriqgo_sample_data.csv

echo "🗑️  Cleaning up demo-generated files..."
echo "========================================"

# Define patterns of files to delete
patterns=(
  "component_test_data.xlsx"
  "component_test_data.json"
  "component_test_data.tsv"
  "messy_column_names.csv"
  "podman-compose.yml"
)

# Remove each file if it exists
for file in "${patterns[@]}"; do
  if [ -f "$file" ]; then
    rm -v "$file"
  fi
done

# Remove Python virtual environment directory
if [ -d "matriqgo-venv" ]; then
  rm -rfv matriqgo-venv
fi

# Remove Grafana config folders (optional)
if [ -d "grafana-config" ]; then
  rm -rfv grafana-config
fi

echo ""
echo "✅ Cleanup complete."
echo "Remaining files in directory:"
ls -1
