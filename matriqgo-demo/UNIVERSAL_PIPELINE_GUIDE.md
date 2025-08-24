# ðŸš€ MatriqGo Universal Data Pipeline - Complete Guide

## ðŸŽ¯ What's New & Enhanced

The new `data_pipeline_universal.py` is a **complete rewrite** that makes your MatriqGo demo incredibly flexible and professional. Here's what it can do:

### **ðŸ“ Supported File Formats**
- âœ… **CSV** (.csv) - Comma-separated values
- âœ… **Excel** (.xlsx, .xls) - Microsoft Excel files with multi-sheet support
- âœ… **TSV** (.tsv) - Tab-separated values  
- âœ… **JSON** (.json) - Nested JSON structures
- âœ… **Parquet** (.parquet) - Columnar storage format
- âœ… **Pickle** (.pkl, .pickle) - Python serialized data
- âœ… **TXT** (.txt) - Text files with auto-delimiter detection

### **ðŸ”§ Smart Features**
- âœ… **Auto File Detection** - Finds data files automatically
- âœ… **Column Mapping** - Maps different column names to standard format
- âœ… **Data Validation** - Ensures required fields are present
- âœ… **Error Recovery** - Handles missing data gracefully
- âœ… **Multi-Sheet Excel** - Automatically finds the best sheet
- âœ… **Nested JSON** - Handles complex JSON structures
- âœ… **Encoding Detection** - Works with different text encodings

## ðŸ“Š **How It Works**

### **1. Automatic Column Mapping**

The pipeline automatically maps common column variations:

```python
# Input columns (various naming conventions)
'Test_DateTime' â†’ 'timestamp'
'Part_ID' â†’ 'component_id' 
'Component_Category' â†’ 'component_type'
'Manufacturer' â†’ 'supplier'
'Target_Value' â†’ 'nominal_value'
'Actual_Reading' â†’ 'measured_value'
'Test_Result' â†’ 'pass_fail'
```

### **2. Data Validation & Cleaning**

```python
# Required columns (automatically validated)
âœ… timestamp, batch_id, component_id, component_type
âœ… supplier, nominal_value, measured_value, pass_fail

# Optional columns (filled with defaults if missing)
ðŸ“Š deviation_percent, temperature_c, humidity_percent
ðŸ”§ tolerance_percent, esr_ohm, test_channel, operator
```

### **3. Enhanced Database Schema**

```sql
-- New enhanced tables
component_tests      -- Raw test data with all fields
batch_statistics     -- Batch-level analytics  
daily_metrics        -- Daily aggregated metrics
file_processing_log  -- Audit trail of all processed files
```

## ðŸš€ **Usage Examples**

### **Basic Usage - Auto Detection**
```bash
# Auto-detects and processes any supported file in directory
python data_pipeline_universal.py
```

### **Specific File Processing**
```bash
# Process specific Excel file
python data_pipeline_universal.py component_data.xlsx

# Process JSON file
python data_pipeline_universal.py test_results.json

# Process CSV file
python data_pipeline_universal.py quality_data.csv
```

### **Programmatic Usage**
```python
from data_pipeline_universal import MatriqGoUniversalPipeline

# Process Excel file
pipeline = MatriqGoUniversalPipeline('data.xlsx')
pipeline.run_complete_pipeline()

# Process with auto-detection
pipeline = MatriqGoUniversalPipeline()
pipeline.run_complete_pipeline()
```

## ðŸ“‹ **Input File Examples**

### **Excel File Structure (component_data.xlsx)**
| Test_DateTime | Batch_Number | Part_ID | Component_Category | Manufacturer | Target_Value | Actual_Reading | Test_Result |
|---------------|--------------|---------|-------------------|--------------|--------------|----------------|-------------|
| 2025-08-24 10:30:00 | BATCH_001 | R0001 | resistor | Yageo | 1000.0 | 1005.2 | PASS |
| 2025-08-24 10:31:00 | BATCH_001 | R0002 | resistor | Yageo | 1000.0 | 995.8 | PASS |

### **JSON File Structure (test_data.json)**
```json
{
  "metadata": {
    "source": "MatriqGo Lab",
    "generated_at": "2025-08-24T10:30:00Z"
  },
  "test_data": [
    {
      "timestamp": "2025-08-24T10:30:00Z",
      "batch_id": "JSON_001",
      "component_id": "J001",
      "component_type": "resistor",
      "supplier": "Samsung",
      "specifications": {
        "nominal_value": 1000.0,
        "tolerance_percent": 5.0
      },
      "test_results": {
        "measured_value": 1005.2,
        "pass_fail": "PASS"
      }
    }
  ]
}
```

### **CSV with Non-Standard Columns**
```csv
DateTime,Part_Number,Device_Type,Brand,Expected,Reading,Result
2025-08-24 10:30:00,P001,resistor,TDK,1000,1005.2,PASS
```

## ðŸ”§ **Installation & Setup**

### **Step 1: Install Additional Dependencies**
```bash
# Activate your virtual environment
source matriqgo-venv/bin/activate

# Install additional packages for universal support
pip install openpyxl xlrd pyarrow fastparquet
```

### **Step 2: Replace Your Current Pipeline**
```bash
# Backup current file
cp data_pipeline_complete.py data_pipeline_complete.py.backup

# Use the new universal pipeline
cp data_pipeline_universal.py data_pipeline_complete.py
```

### **Step 3: Test with Sample Files**
```bash
# Run the test script to create sample files
python test_universal_pipeline.py

# This creates and tests:
# - component_test_data.xlsx (Excel)
# - component_test_data.json (JSON)  
# - component_test_data.tsv (TSV)
# - messy_column_names.csv (Column mapping demo)
```

## ðŸ“Š **Enhanced Output**

### **Processing Log Example**
```
ðŸš€ Starting MatriqGo Universal Data Pipeline
============================================================
ðŸ“‚ Loading data from component_data.xlsx (Excel format)...
   ðŸ“Š Excel file contains 2 sheets: ['Test_Results', 'Summary']
   ðŸ“‹ Using sheet: Test_Results
âœ… Loaded 1,000 records with 13 columns
ðŸ”„ Standardizing column names...
   ðŸ“‹ Available columns: ['test_datetime', 'batch_number', ...]
ðŸ” Validating data structure...
âœ… Data structure validation passed
ðŸ§¹ Cleaning and transforming data...
   âž• Calculated deviation_percent
   âœ… Standardized pass/fail values
âœ… Data cleaning completed - 1,000 records ready
ðŸ’¾ Storing data in SQLite...
âœ… Data stored in SQLite with enhanced analytics
ðŸ“Š Storing data in InfluxDB...
âœ… Stored 1,000 points in InfluxDB
ðŸ“Š Exporting Grafana-compatible JSON...
âœ… Exported 180 time series to grafana_data.json

ðŸŽ¯ Pipeline Complete! Summary:
ðŸ“ Input file: component_data.xlsx (.xlsx)
ðŸ“Š Records processed: 1,000
ðŸ“ˆ Overall pass rate: 92.30%
ðŸ­ Suppliers: 5
ðŸ“¦ Batches: 20
ðŸ“… Date range: 2025-07-25 to 2025-08-24
â±ï¸  Processing time: 3.45 seconds
```

## ðŸŽ¯ **Business Benefits**

### **1. Customer Flexibility**
```
"We accept data in any format you use - Excel, CSV, JSON, whatever works for you!"
```

### **2. Professional Data Handling**
```
"Our system automatically validates, cleans, and standardizes your data"
```

### **3. Audit Trail**
```
"Every file processed is logged with full audit trail and error tracking"
```

### **4. Error Recovery**
```
"Missing columns? Non-standard names? We handle it automatically"
```

## ðŸ” **Advanced Features**

### **Custom Column Mapping**
```python
# Add custom mappings for your specific naming conventions
pipeline = MatriqGoUniversalPipeline()
pipeline.column_mappings.update({
    'your_custom_timestamp_field': 'timestamp',
    'your_part_id_field': 'component_id'
})
```

### **Processing Multiple Files**
```python
import glob

for file_path in glob.glob("*.xlsx"):
    pipeline = MatriqGoUniversalPipeline(file_path)
    pipeline.run_complete_pipeline()
    print(f"Processed {file_path}")
```

### **Error Handling**
```python
try:
    pipeline = MatriqGoUniversalPipeline('data.xlsx')
    pipeline.run_complete_pipeline()
except Exception as e:
    print(f"Processing failed: {e}")
    # Check file_processing_log table for details
```

## ðŸ“ˆ **Performance & Scalability**

- âœ… **Chunked Processing** - Handles large files efficiently
- âœ… **Memory Optimization** - Processes data in batches
- âœ… **Fast Column Mapping** - Vectorized operations
- âœ… **Parallel Export** - Simultaneous SQLite + InfluxDB writes
- âœ… **Progress Tracking** - Real-time processing updates

## ðŸŽ‰ **Demo Impact**

### **Before (Original Pipeline)**
```
"Our system processes CSV files with component test data"
```

### **After (Universal Pipeline)**  
```
"Our system accepts ANY data format - Excel, JSON, CSV, TSV - 
with automatic column mapping, data validation, error recovery,
and full audit trails. Just drag and drop your file!"
```

## ðŸš€ **Customer Demo Flow**

### **1. Show Format Flexibility (2 minutes)**
- Upload Excel file â†’ "Works perfectly"
- Upload JSON file â†’ "No problem" 
- Upload CSV with weird columns â†’ "Automatically mapped"

### **2. Show Professional Processing (3 minutes)**
- Real-time progress updates
- Automatic data validation
- Error handling and recovery
- Audit trail logging

### **3. Show Results (2 minutes)**
- Enhanced database with processing logs
- Grafana dashboard with enriched data
- API endpoints with additional metrics

**ðŸŽ¯ Result**: Customers see a enterprise-grade, flexible system that handles their data professionally regardless of format - a huge competitive advantage!

---

**ðŸ“‹ Next Steps:**
1. Download the universal pipeline files
2. Install additional dependencies
3. Test with sample files  
4. Replace your current pipeline
5. Demo the enhanced capabilities to customers

Your MatriqGo demo is now **truly universal and professional**! ðŸš€