# ðŸ”§ Fix Grafana Dashboard - Step by Step Guide

## ðŸš¨ **Current Issues Identified:**

1. **Wrong Visualization Type** - Using "Time series" for single values
2. **Data Duplication** - Same metrics appearing multiple times  
3. **API Data Format** - Returning all metrics instead of requested one
4. **Legend Mess** - Multiple duplicate entries in legend

## ðŸ› ï¸ **Solution Steps:**

### **Step 1: Replace API Server with Fixed Version**

1. **Stop current API server:** Press `Ctrl+C` in the terminal running it
2. **Download the fixed API server:** [api_server_fixed.py]
3. **Replace the old one:**
   ```bash
   cp api_server_fixed.py api_server_enhanced.py
   ```
4. **Start fixed API server:**
   ```bash
   python api_server_fixed.py
   ```
5. **Test it works:**
   ```bash
   curl http://localhost:8080/stats
   ```

### **Step 2: Fix Data Source Configuration**

1. **Go to Grafana:** http://localhost:3000
2. **Configuration** â†’ **Data Sources**
3. **Edit MatriqGo-API data source:**
   - **URL:** `http://localhost:8080`
   - **Access:** Server (default)
   - **Save & Test** (should show green checkmark)

### **Step 3: Create Proper STAT Panels (Not Time Series)**

#### **ðŸŽ¯ Quality Score Panel:**
1. **Delete current broken panel**
2. **Add New Panel** â†’ **Add Panel**
3. **Configuration:**
   - **Title:** "Quality Score"
   - **Description:** "Overall component quality - Industry standard is 85%"
   - **Data Source:** MatriqGo-API
   - **Visualization:** **Stat** (NOT Time series!)
4. **Query Configuration:**
   - **Query:** Leave empty or use `/stats`
   - **Field:** Select "overall_pass_rate" from dropdown
5. **Field Options:**
   - **Unit:** Percent (0-1)
   - **Decimals:** 1
   - **Min:** 0, **Max:** 100
6. **Thresholds:**
   - Red: 0-70
   - Yellow: 70-85
   - Green: 85-95
   - Dark Green: 95-100
7. **Display:**
   - **Color mode:** Background
   - **Graph mode:** None
8. **Apply**

#### **ðŸ“Š Component Volume Panel:**
1. **Add New Panel**
2. **Configuration:**
   - **Title:** "Components Tested Today"
   - **Visualization:** **Stat**
   - **Data Source:** MatriqGo-API
3. **Query:** Use field "daily_components"
4. **Field Options:**
   - **Unit:** Short
   - **Decimals:** 0
5. **Thresholds:**
   - Blue: 0-1000
   - Green: 1000-5000
6. **Apply**

#### **ðŸŒ¡ï¸ Temperature Panel:**
1. **Add New Panel**
2. **Configuration:**
   - **Title:** "Lab Temperature"
   - **Visualization:** **Stat**
   - **Data Source:** MatriqGo-API
3. **Query:** Use field "lab_temperature"
4. **Field Options:**
   - **Unit:** Celsius
   - **Decimals:** 1
5. **Thresholds:**
   - Blue: 0-20
   - Green: 20-28
   - Yellow: 28-32
   - Red: 32+
6. **Apply**

### **Step 4: Create ONE Time Series Panel (If Needed)**

If you want a trend chart:

1. **Add Panel** â†’ **Time series**
2. **Title:** "30-Day Quality Trend"
3. **Data Source:** MatriqGo-API
4. **Query:** `/query` endpoint
5. **Field Override:**
   - **Display name:** "Pass Rate %"
6. **Y-Axis:**
   - **Min:** 85, **Max:** 100
   - **Unit:** Percent
7. **Apply**

### **Step 5: Add Business Context Panel**

1. **Add Panel** â†’ **Text**
2. **Title:** "MatriqGo Status"
3. **Content Mode:** Markdown
4. **Content:**
   ```markdown
   # ðŸ§ª MatriqGo Testing Lab
   
   **Status:** âœ… OPERATIONAL
   **Quality Score:** 90.15% (Industry: 85%)
   **Daily Capacity:** 4,000+ components
   
   ## Why MatriqGo?
   âœ… Zero-MOQ Policy
   ðŸ§ª Individual Testing  
   ðŸ“Š Real-time Quality Data
   ðŸ­ Supplier Transparency
   ```
5. **Apply**

## ðŸ§ª **Test Your Fixed Dashboard:**

After following the steps above, you should see:

1. **Quality Score:** Large green "90.15%" with background color
2. **Component Volume:** Blue "4000+" showing daily capacity
3. **Temperature:** Green "25.0Â°C" showing lab conditions
4. **Status Panel:** Markdown text with business context
5. **NO duplicate legends or messy time series**

## ðŸ” **Troubleshooting:**

### **"No data" in panels:**
- Check API server is running: `curl http://localhost:8080/stats`
- Verify data source connection in Grafana

### **Still seeing duplicates:**
- Make sure you're using the **fixed API server**
- Clear Grafana cache: Configuration â†’ Preferences â†’ Clear cache

### **Wrong values showing:**
- Check database has data: `ls -la matriqgo_testing.db`
- Re-run data pipeline if needed: `python data_pipeline_complete.py`

## ðŸŽ¯ **Expected Result:**

After fixing, your dashboard should show:
- **Clean single values** (90.15%, 4000+, 25Â°C)
- **Color-coded backgrounds** (Green for good, Red for bad)
- **No duplicate metrics** in legends
- **Professional business presentation**

Follow these steps in order and your dashboard will look professional and make sense to customers! ðŸš€