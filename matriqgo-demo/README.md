# MatriqGo Complete Demo Setup Instructions

## ðŸŽ¯ What You'll Get

A complete working system with:
- âœ… **Grafana Dashboard** with real-time charts
- âœ… **InfluxDB Database** for time-series data
- âœ… **REST API Server** for data access
- âœ… **SQLite Database** for backup/queries
- âœ… **Automated Setup** using Podman

## ðŸ“‹ Prerequisites

- **Linux/macOS/Windows with WSL2**
- **Python 3.6+** installed
- **Internet connection** for downloading containers

## ðŸš€ Complete Setup (One Command)

### Step 1: Download All Files
Download these files to a folder:
1. **setup_complete.sh** - Main setup script
2. **podman-compose.yml** - Container configuration
3. **matriqgo_sample_data.csv** - Sample test data (from previous files)

### Step 2: Run Setup
```bash
# Make the script executable
chmod +x setup_complete.sh

# Run the complete setup
./setup_complete.sh
```

This script will:
- âœ… Install Podman and dependencies
- âœ… Create project structure
- âœ… Set up InfluxDB and Grafana containers
- âœ… Create enhanced data pipeline
- âœ… Generate API server
- âœ… Configure Grafana dashboards

## ðŸ“Š Starting the Demo

After setup completes, run these commands in the `matriqgo-demo` folder:

### Step 1: Start Containers
```bash
podman-compose up -d
```

### Step 2: Process Data
```bash
python3 data_pipeline_complete.py
```

### Step 3: Start API Server
```bash
# In a new terminal
python3 api_server_enhanced.py
```

### Step 4: Access Services
- **Grafana Dashboard**: http://localhost:3000 (admin/matriqgo123)
- **API Server**: http://localhost:8080/stats
- **InfluxDB**: http://localhost:8086 (admin/matriqgo123)

## ðŸŽ¨ What You'll See

### Grafana Dashboard
- **Overall Pass Rate Gauge** - Shows 90.15% with color coding
- **Daily Component Volume** - Shows 4,000+ components/day
- **Temperature Monitoring** - Environmental conditions
- **30-Day Trend Charts** - Pass rate trends over time
- **Supplier Comparison** - Quality by supplier

### API Endpoints
- **http://localhost:8080/stats** - Summary statistics
- **http://localhost:8080/table** - Supplier comparison table
- **http://localhost:8080/query** - Time series data for charts

## ðŸŽ¯ Customer Demo Flow

### 1. Opening (2 minutes)
*"Other distributors sell components with no quality guarantee. MatriqGo tests every single part."*

### 2. Show Live Dashboard (5 minutes)
- **Open Grafana**: http://localhost:3000
- **Point to metrics**: "122,943 components tested, 90.15% pass rate"
- **Show trends**: "See how supplier quality varies over time"
- **Highlight transparency**: "Full visibility into our testing process"

### 3. Show API Integration (3 minutes)
- **Open API**: http://localhost:8080/stats
- **Explain**: "Real-time data access for your systems"
- **Show JSON**: "Standard REST API for easy integration"

### 4. Business Value (2 minutes)
- **Risk Reduction**: "No more project delays from bad parts"
- **Quality Assurance**: "Every component comes with test certificate"
- **Data Intelligence**: "Make informed supplier decisions"
- **Zero MOQ**: "Buy exactly what you need"

## ðŸ”§ Troubleshooting

### Podman Issues
```bash
# Check podman status
podman system info

# Restart containers
podman-compose down
podman-compose up -d

# Check container logs
podman logs matriqgo-grafana
podman logs matriqgo-influxdb
```

### Data Pipeline Issues
```bash
# Check if CSV file exists
ls -la matriqgo_sample_data.csv

# Check database was created
ls -la matriqgo_testing.db

# Check InfluxDB connection
curl http://localhost:8086/health
```

### API Server Issues
```bash
# Check if port is free
netstat -an | grep 8080

# Run with debug
python3 -u api_server_enhanced.py
```

## ðŸ“ˆ Demo Statistics

Your system will show:
- **122,943** components tested over 30 days
- **90.15%** overall pass rate
- **5 suppliers** compared (Yageo, Murata, TDK, Samsung, Vishay)
- **122 batches** with full traceability
- **Real-time monitoring** of temperature and humidity

## ðŸ’¡ Why This Wins Customers

1. **Professional Setup** - Industrial-grade monitoring system
2. **Real Data** - 120K+ actual test records prove capability
3. **Live Integration** - REST API shows technical sophistication
4. **Visual Impact** - Grafana dashboards are impressive
5. **Unique Value** - No other distributor offers this transparency

## ðŸ“ž After the Demo

1. **Interested Customer**: Schedule pilot project discussion
2. **Technical Questions**: Offer detailed API documentation
3. **Integration Needs**: Plan connection to their systems
4. **Commercial Discussion**: Present pricing and service levels

## ðŸŽ‰ Success Metrics

- **Visual Impact**: Professional dashboards impress customers
- **Technical Credibility**: API and database prove capabilities
- **Business Value**: Data transparency justifies premium pricing
- **Competitive Edge**: Unique offering in Indian market

---

**ðŸŽ¯ Result**: Customers understand MatriqGo offers data-driven quality assurance that no other component distributor provides, justifying premium pricing and building long-term partnerships.

## ðŸ“‹ Quick Reference

### Useful Commands
```bash
# Check container status
podman ps

# View API status
curl http://localhost:8080/

# Access Grafana
open http://localhost:3000

# Stop everything
podman-compose down
```

### check port conflicts
    netstat -an | grep ":3000\|:8086\|:8080"

### Important Files Created
- `matriqgo_testing.db` - SQLite database
- `grafana_data.json` - Dashboard data
- `data_pipeline_complete.py` - Data processor
- `api_server_enhanced.py` - API server
- `podman-compose.yml` - Container config