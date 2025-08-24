#!/bin/bash

echo "ðŸš€ Starting MatriqGo Demo..."
echo "============================"

# Step 1: Start containers
echo "ðŸ‹ Starting containers..."
podman-compose up -d

# Wait for containers to start
echo "â³ Waiting for containers to start..."
sleep 10

# Check if containers are running
echo "ðŸ” Checking container status..."
podman ps --format "table {{.Names}} {{.Status}} {{.Ports}}"

echo ""
echo "âœ… Containers started!"
echo ""
echo "ðŸ“Š Next steps:"
echo "  1. Run data pipeline: ./run_data_pipeline.sh"
echo "  2. Start API server: ./run_api_server.sh"
echo "  3. Access Grafana: http://localhost:3000 (admin/matriqgo123)"
echo "  4. Access API: http://localhost:8080/stats"
echo ""
echo "ðŸ›‘ To stop: podman-compose down"