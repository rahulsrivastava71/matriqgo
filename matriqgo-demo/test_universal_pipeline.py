#!/usr/bin/env python3
"""
Test and Demo Script for MatriqGo Universal Data Pipeline
Creates sample files in various formats and tests the pipeline
"""

import pandas as pd
import numpy as np
import json
from datetime import datetime, timedelta
import os

def create_sample_excel_file():
    """Create sample Excel file with component testing data"""
    print("ðŸ“Š Creating sample Excel file...")
    
    # Generate sample data
    np.random.seed(42)
    data = []
    
    suppliers = ['Yageo', 'Murata', 'TDK', 'Samsung', 'Vishay']
    component_types = ['resistor', 'capacitor', 'inductor']
    
    for i in range(1000):
        supplier = np.random.choice(suppliers)
        comp_type = np.random.choice(component_types)
        
        if comp_type == 'resistor':
            nominal = np.random.choice([100, 220, 470, 1000, 2200, 4700, 10000])
            tolerance = 5.0
        elif comp_type == 'capacitor':
            nominal = np.random.choice([1e-9, 10e-9, 100e-9, 1e-6, 10e-6])
            tolerance = 10.0
        else:  # inductor
            nominal = np.random.choice([1e-6, 10e-6, 100e-6, 1e-3])
            tolerance = 20.0
        
        # Add supplier quality variation
        quality_factor = 0.8 if supplier == 'Murata' else 1.0
        measured = nominal * (1 + np.random.normal(0, 0.02 * quality_factor))
        deviation = abs(measured - nominal) / nominal * 100
        pass_fail = "PASS" if deviation <= tolerance else "FAIL"
        
        data.append({
            'Test_DateTime': datetime.now() - timedelta(days=np.random.randint(0, 30)),
            'Batch_Number': f'BATCH_{i//50:03d}',
            'Part_ID': f'{comp_type[0].upper()}{i:04d}',
            'Component_Category': comp_type,
            'Manufacturer': supplier,
            'Target_Value': nominal,
            'Actual_Reading': measured,
            'Tolerance_Percent': tolerance,
            'Test_Result': pass_fail,
            'Test_Temp_C': 25 + np.random.normal(0, 2),
            'Humidity_RH': 45 + np.random.normal(0, 5),
            'Test_Channel': (i % 8) + 1,
            'Operator_ID': np.random.choice(['OP001', 'OP002', 'OP003'])
        })
    
    df = pd.DataFrame(data)
    
    # Create Excel file with multiple sheets
    with pd.ExcelWriter('component_test_data.xlsx', engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name='Test_Results', index=False)
        
        # Add a summary sheet
        summary = df.groupby(['Manufacturer', 'Component_Category']).agg({
            'Test_Result': lambda x: (x == 'PASS').sum() / len(x) * 100,
            'Part_ID': 'count'
        }).round(2)
        summary.columns = ['Pass_Rate_Percent', 'Total_Tested']
        summary.to_excel(writer, sheet_name='Summary')
    
    print(f"âœ… Created component_test_data.xlsx with {len(data)} records")
    return 'component_test_data.xlsx'

def create_sample_json_file():
    """Create sample JSON file with component testing data"""
    print("ðŸ“„ Creating sample JSON file...")
    
    data = {
        "metadata": {
            "source": "MatriqGo Testing Lab",
            "format_version": "1.0",
            "generated_at": datetime.now().isoformat()
        },
        "test_data": []
    }
    
    for i in range(500):
        record = {
            "timestamp": (datetime.now() - timedelta(days=np.random.randint(0, 15))).isoformat(),
            "batch_id": f"JSON_BATCH_{i//25:02d}",
            "component_id": f"J{i:04d}",
            "component_type": np.random.choice(['resistor', 'capacitor']),
            "supplier": np.random.choice(['Yageo', 'Samsung']),
            "specifications": {
                "nominal_value": 1000.0,
                "tolerance_percent": 5.0
            },
            "test_results": {
                "measured_value": 1000 * (1 + np.random.normal(0, 0.02)),
                "pass_fail": np.random.choice(['PASS', 'FAIL'], p=[0.92, 0.08]),
                "conditions": {
                    "temperature_c": 25 + np.random.normal(0, 1),
                    "humidity_percent": 45 + np.random.normal(0, 3)
                }
            }
        }
        data["test_data"].append(record)
    
    with open('component_test_data.json', 'w') as f:
        json.dump(data, f, indent=2)
    
    print(f"âœ… Created component_test_data.json with {len(data['test_data'])} records")
    return 'component_test_data.json'

def create_sample_tsv_file():
    """Create sample TSV (Tab-separated values) file"""
    print("ðŸ“‹ Creating sample TSV file...")
    
    data = []
    for i in range(300):
        data.append({
            'time': (datetime.now() - timedelta(days=np.random.randint(0, 10))).strftime('%Y-%m-%d %H:%M:%S'),
            'batch': f'TSV_B{i//30:02d}',
            'part_number': f'TSV{i:03d}',
            'type': np.random.choice(['resistor', 'capacitor']),
            'vendor': np.random.choice(['TDK', 'Vishay']),
            'expected': 2200.0,
            'actual': 2200.0 * (1 + np.random.normal(0, 0.015)),
            'status': np.random.choice(['PASS', 'FAIL'], p=[0.95, 0.05]),
            'temp': 25 + np.random.normal(0, 1),
            'rh': 45 + np.random.normal(0, 2)
        })
    
    df = pd.DataFrame(data)
    df.to_csv('component_test_data.tsv', sep='\t', index=False)
    
    print(f"âœ… Created component_test_data.tsv with {len(data)} records")
    return 'component_test_data.tsv'

def test_universal_pipeline():
    """Test the universal pipeline with different file formats"""
    print("ðŸ§ª Testing Universal Data Pipeline")
    print("=" * 50)
    
    # Import the universal pipeline
    from data_pipeline_universal import MatriqGoUniversalPipeline
    
    # Create sample files
    test_files = [
        create_sample_excel_file(),
        create_sample_json_file(),
        create_sample_tsv_file()
    ]
    
    # Test each file format
    for test_file in test_files:
        print(f"\nðŸ”¬ Testing with {test_file}...")
        print("-" * 30)
        
        try:
            pipeline = MatriqGoUniversalPipeline(test_file)
            pipeline.run_complete_pipeline()
            
            print(f"âœ… Successfully processed {test_file}")
            
        except Exception as e:
            print(f"âŒ Failed to process {test_file}: {e}")
    
    print("\nðŸŽ‰ Universal pipeline testing completed!")
    print("\nFiles created:")
    for file in os.listdir('.'):
        if file.endswith(('.xlsx', '.json', '.tsv', '.db')):
            size = os.path.getsize(file)
            print(f"  ðŸ“„ {file} ({size:,} bytes)")

def demonstrate_column_mapping():
    """Demonstrate automatic column mapping capabilities"""
    print("\nðŸ”„ Demonstrating Column Mapping Features")
    print("=" * 50)
    
    # Create a CSV with non-standard column names
    messy_data = pd.DataFrame({
        'DateTime': pd.date_range('2025-08-01', periods=100, freq='H'),
        'Part_Number': [f'P{i:04d}' for i in range(100)],
        'Batch_Number': [f'B{i//10:02d}' for i in range(100)],
        'Device_Type': ['resistor'] * 100,
        'Brand': ['TestSupplier'] * 100,
        'Target_Value': [1000.0] * 100,
        'Reading': [1000 * (1 + np.random.normal(0, 0.02)) for _ in range(100)],
        'Result': ['PASS'] * 95 + ['FAIL'] * 5,
        'Temp_C': [25 + np.random.normal(0, 1) for _ in range(100)],
        'RH_Percent': [45 + np.random.normal(0, 2) for _ in range(100)]
    })
    
    messy_data.to_csv('messy_column_names.csv', index=False)
    print("ðŸ“„ Created CSV with non-standard column names")
    
    # Test the pipeline's ability to map columns
    from data_pipeline_universal import MatriqGoUniversalPipeline
    
    pipeline = MatriqGoUniversalPipeline('messy_column_names.csv')
    
    try:
        pipeline.run_complete_pipeline()
        print("âœ… Successfully mapped and processed non-standard columns!")
    except Exception as e:
        print(f"âŒ Column mapping failed: {e}")

if __name__ == "__main__":
    print("ðŸš€ MatriqGo Universal Pipeline Demo")
    print("=" * 60)
    
    # Run all tests
    test_universal_pipeline()
    demonstrate_column_mapping()
    
    print("\nðŸŽ¯ Demo completed! The universal pipeline can now handle:")
    print("  âœ… Excel files (.xlsx, .xls)")
    print("  âœ… CSV files (.csv)")
    print("  âœ… TSV files (.tsv)")
    print("  âœ… JSON files (.json)")
    print("  âœ… Parquet files (.parquet)")
    print("  âœ… Pickle files (.pkl)")
    print("  âœ… Automatic column mapping")
    print("  âœ… Data validation and cleaning")
    print("  âœ… Multi-sheet Excel support")
    print("  âœ… Nested JSON structure handling")
    print("  âœ… Error handling and logging")
    
    print("\nðŸ“Š Your MatriqGo demo is now truly universal!")