#!/usr/bin/env python3
"""
Enhanced MatriqGo Universal Data Pipeline
Supports multiple file formats: CSV, Excel (XLSX, XLS), JSON, Parquet, TSV
Automatically detects file format and processes component testing data
"""

import pandas as pd
import numpy as np
import sqlite3
import json
import os
import time
import warnings
from datetime import datetime, timedelta
from pathlib import Path
from influxdb_client import InfluxDBClient, Point
from influxdb_client.client.write_api import SYNCHRONOUS

# Suppress warnings for cleaner output
warnings.filterwarnings('ignore')

class MatriqGoUniversalPipeline:
    def __init__(self, input_file=None):
        """
        Initialize the universal data pipeline
        
        Args:
            input_file (str): Path to input data file (auto-detects format)
        """
        self.input_file = input_file
        self.sqlite_db = 'matriqgo_testing.db'
        
        # InfluxDB configuration
        self.influx_url = "http://localhost:8086"
        self.influx_token = "matriqgo-super-secret-auth-token"
        self.influx_org = "matriqgo"
        self.influx_bucket = "component-testing"
        
        # Supported file formats
        self.supported_formats = {
            '.csv': self._read_csv,
            '.tsv': self._read_tsv,
            '.txt': self._read_txt,
            '.xlsx': self._read_excel,
            '.xls': self._read_excel,
            '.json': self._read_json,
            '.parquet': self._read_parquet,
            '.pkl': self._read_pickle,
            '.pickle': self._read_pickle
        }
        
        # Required columns for component testing data
        self.required_columns = [
            'timestamp', 'batch_id', 'component_id', 'component_type',
            'supplier', 'nominal_value', 'measured_value', 'pass_fail'
        ]
        
        # Optional columns that enhance analysis
        self.optional_columns = [
            'deviation_percent', 'tolerance_percent', 'temperature_c',
            'humidity_percent', 'esr_ohm', 'test_frequency_hz',
            'test_channel', 'operator', 'package_size'
        ]
        
        # Column mapping for different naming conventions
        self.column_mappings = {
            # Timestamp variations
            'time': 'timestamp',
            'datetime': 'timestamp',
            'test_time': 'timestamp',
            'test_datetime': 'timestamp',
            
            # Component ID variations
            'part_id': 'component_id',
            'component': 'component_id',
            'part_number': 'component_id',
            'device_id': 'component_id',
            
            # Component type variations
            'part_type': 'component_type',
            'component_category': 'component_type',
            'device_type': 'component_type',
            
            # Supplier variations
            'manufacturer': 'supplier',
            'vendor': 'supplier',
            'brand': 'supplier',
            
            # Value variations
            'expected_value': 'nominal_value',
            'target_value': 'nominal_value',
            'spec_value': 'nominal_value',
            'actual_value': 'measured_value',
            'test_result': 'measured_value',
            'reading': 'measured_value',
            
            # Pass/Fail variations
            'result': 'pass_fail',
            'status': 'pass_fail',
            'test_result_status': 'pass_fail',
            'outcome': 'pass_fail'
        }
    
    def auto_detect_input_file(self):
        """Auto-detect input file if not specified"""
        if self.input_file:
            return
        
        # Look for common component testing data files
        common_names = [
            'matriqgo_sample_data.csv'
        ]
        
        print("ðŸ” Auto-detecting input file...")
        for filename in common_names:
            if os.path.exists(filename):
                self.input_file = filename
                print(f"âœ… Found input file: {filename}")
                return
        
        # Look for any supported file in current directory
        for file_path in Path('.').iterdir():
            if file_path.suffix.lower() in self.supported_formats:
                self.input_file = str(file_path)
                print(f"âœ… Using detected file: {file_path}")
                return
        
        raise FileNotFoundError("âŒ No suitable input file found. Supported formats: " + 
                              ", ".join(self.supported_formats.keys()))
    
    def _read_csv(self, file_path, **kwargs):
        """Read CSV file with intelligent parsing"""
        try:
            # Try different encodings and separators
            encodings = ['utf-8', 'latin-1', 'cp1252']
            separators = [',', ';', '\t']
            
            for encoding in encodings:
                for sep in separators:
                    try:
                        df = pd.read_csv(file_path, **kwargs)
                        if df.shape[1] == 0:
                          raise ValueError("Empty or malformed CSV")
                        return df
                    except pd.errors.EmptyDataError:
                          raise ValueError(f"CSV file is empty: {file_path}")
                    except Exception as e:
                         raise ValueError(f"Failed to read CSV file: {e}")
                    except:
                        continue
            
            # Fallback to pandas auto-detection
            df = pd.read_csv(file_path, **kwargs)
            return df
            
        except Exception as e:
            raise ValueError(f"Failed to read CSV file: {e}")
    
    def _read_tsv(self, file_path, **kwargs):
        """Read TSV (Tab-separated values) file"""
        return pd.read_csv(file_path, sep='\t', **kwargs)
    
    def _read_txt(self, file_path, **kwargs):
        """Read TXT file (try common separators)"""
        # Try tab-separated first, then comma-separated
        try:
            df = pd.read_csv(file_path, sep='\t', **kwargs)
            if len(df.columns) > 1:
                return df
        except:
            pass
        
        return pd.read_csv(file_path, **kwargs)
    
    def _read_excel(self, file_path, **kwargs):
        """Read Excel file (XLSX/XLS) with sheet detection"""
        try:
            # Get all sheet names
            excel_file = pd.ExcelFile(file_path)
            sheet_names = excel_file.sheet_names
            
            print(f"   ðŸ“Š Excel file contains {len(sheet_names)} sheets: {sheet_names}")
            
            # Try to find the best sheet (largest or contains 'test' in name)
            best_sheet = None
            max_rows = 0
            
            for sheet in sheet_names:
                try:
                    temp_df = pd.read_excel(file_path, sheet_name=sheet, nrows=5)
                    if len(temp_df) > max_rows or 'test' in sheet.lower():
                        best_sheet = sheet
                        max_rows = len(temp_df)
                except:
                    continue
            
            if best_sheet:
                print(f"   ðŸ“‹ Using sheet: {best_sheet}")
                return pd.read_excel(file_path, sheet_name=best_sheet, **kwargs)
            else:
                # Use first sheet as fallback
                return pd.read_excel(file_path, sheet_name=0, **kwargs)
                
        except Exception as e:
            raise ValueError(f"Failed to read Excel file: {e}")
    
    def _read_json(self, file_path, **kwargs):
        """Read JSON file with multiple format detection"""
        try:
            with open(file_path, 'r') as f:
                data = json.load(f)
            
            # Handle different JSON structures
            if isinstance(data, list):
                # Array of objects
                df = pd.json_normalize(data)
            elif isinstance(data, dict):
                if 'data' in data:
                    # Nested structure with 'data' key
                    df = pd.json_normalize(data['data'])
                elif 'records' in data:
                    # Nested structure with 'records' key
                    df = pd.json_normalize(data['records'])
                else:
                    # Direct object structure
                    df = pd.json_normalize([data])
            else:
                raise ValueError("Unsupported JSON structure")
            
            return df
            
        except Exception as e:
            raise ValueError(f"Failed to read JSON file: {e}")
    
    def _read_parquet(self, file_path, **kwargs):
        """Read Parquet file"""
        try:
            return pd.read_parquet(file_path, **kwargs)
        except Exception as e:
            raise ValueError(f"Failed to read Parquet file: {e}")
    
    def _read_pickle(self, file_path, **kwargs):
        """Read Pickle file"""
        try:
            return pd.read_pickle(file_path, **kwargs)
        except Exception as e:
            raise ValueError(f"Failed to read Pickle file: {e}")
    
    def load_data(self):
        """Universal data loader with format detection"""
        # Auto-detect file if not provided
        if not self.input_file:
            self.auto_detect_input_file()
        
        if not os.path.exists(self.input_file):
            raise FileNotFoundError(f"âŒ Input file not found: {self.input_file}")
        
        # Get file extension
        file_ext = Path(self.input_file).suffix.lower()
        
        if file_ext not in self.supported_formats:
            raise ValueError(f"âŒ Unsupported file format: {file_ext}. "
                           f"Supported: {', '.join(self.supported_formats.keys())}")
        
        print(f"ðŸ“‚ Loading data from {self.input_file} ({file_ext} format)...")
        
        # Read file using appropriate method
        read_method = self.supported_formats[file_ext]
        df = read_method(self.input_file)
        
        print(f"âœ… Loaded {len(df):,} records with {len(df.columns)} columns")
        
        return df
    
    def standardize_columns(self, df):
        """Standardize column names using mapping rules"""
        print("ðŸ”„ Standardizing column names...")
        
        # Convert all column names to lowercase for matching
        df.columns = df.columns.str.lower().str.strip()
        
        # Apply column mappings
        df = df.rename(columns=self.column_mappings)
        
        # Show column mapping results
        print(f"   ðŸ“‹ Available columns: {list(df.columns)}")
        
        return df
    
    def validate_data_structure(self, df):
        """Validate that the data contains required columns for component testing"""
        print("ðŸ” Validating data structure...")
        
        missing_columns = []
        for col in self.required_columns:
            if col not in df.columns:
                missing_columns.append(col)
        
        if missing_columns:
            print(f"âš ï¸  Missing required columns: {missing_columns}")
            print(f"   Available columns: {list(df.columns)}")
            
            # Try to find similar columns
            suggestions = {}
            for missing_col in missing_columns:
                for available_col in df.columns:
                    if missing_col.lower() in available_col.lower() or available_col.lower() in missing_col.lower():
                        suggestions[missing_col] = available_col
                        break
            
            if suggestions:
                print(f"   ðŸ’¡ Suggested mappings: {suggestions}")
                
                # Auto-apply obvious mappings
                df = df.rename(columns={v: k for k, v in suggestions.items()})
                print("   âœ… Applied automatic column mappings")
            else:
                raise ValueError("âŒ Cannot process data - missing required columns")
        
        print("âœ… Data structure validation passed")
        return df
    
    def clean_and_transform_data(self, df):
        """Clean and transform data for processing"""
        print("ðŸ§¹ Cleaning and transforming data...")
        
        # Convert timestamp to datetime
        if 'timestamp' in df.columns:
            df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce')
        
        # Calculate deviation_percent if not present
        if 'deviation_percent' not in df.columns and 'nominal_value' in df.columns and 'measured_value' in df.columns:
            df['deviation_percent'] = abs(df['measured_value'] - df['nominal_value']) / df['nominal_value'] * 100
            print("   âž• Calculated deviation_percent")
        
        # Standardize pass/fail values
        if 'pass_fail' in df.columns:
            df['pass_fail'] = df['pass_fail'].astype(str).str.upper()
            df['pass_fail'] = df['pass_fail'].map({
                'PASS': 'PASS', 'PASSED': 'PASS', 'OK': 'PASS', '1': 'PASS', 'TRUE': 'PASS',
                'FAIL': 'FAIL', 'FAILED': 'FAIL', 'FAILURE': 'FAIL', 'NOK': 'FAIL', '0': 'FAIL', 'FALSE': 'FAIL'
            }).fillna(df['pass_fail'])
            print("   âœ… Standardized pass/fail values")
        
        # Fill missing optional columns with defaults
        for col in self.optional_columns:
            if col not in df.columns:
                if col == 'temperature_c':
                    df[col] = 25.0  # Default room temperature
                elif col == 'humidity_percent':
                    df[col] = 45.0  # Default humidity
                elif col == 'tolerance_percent':
                    df[col] = 5.0   # Default tolerance
                else:
                    df[col] = None
        
        # Remove rows with critical missing data
        initial_rows = len(df)
        df = df.dropna(subset=['timestamp', 'measured_value', 'pass_fail'])
        final_rows = len(df)
        
        if initial_rows != final_rows:
            print(f"   ðŸ—‘ï¸  Removed {initial_rows - final_rows} rows with missing critical data")
        
        print(f"âœ… Data cleaning completed - {len(df):,} records ready for processing")
        return df
    
    def generate_sample_data_if_empty(self, df):
        """Generate sample data if input file is too small"""
        if len(df) < 100:
            print("âš ï¸  Input data is very small, generating additional sample data...")
            
            # Generate sample component testing data
            sample_data = []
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
                
                # Add quality variation by supplier
                quality_factor = 0.8 if supplier == 'Murata' else 1.0
                measured = nominal * (1 + np.random.normal(0, 0.02 * quality_factor))
                deviation = abs(measured - nominal) / nominal * 100
                pass_fail = "PASS" if deviation <= tolerance else "FAIL"
                
                sample_data.append({
                    'timestamp': datetime.now() - timedelta(days=np.random.randint(0, 30)),
                    'batch_id': f'BATCH_{i//50:03d}',
                    'component_id': f'{comp_type[0].upper()}{i:04d}',
                    'component_type': comp_type,
                    'supplier': supplier,
                    'nominal_value': nominal,
                    'measured_value': measured,
                    'deviation_percent': deviation,
                    'pass_fail': pass_fail,
                    'temperature_c': 25 + np.random.normal(0, 2),
                    'humidity_percent': 45 + np.random.normal(0, 5),
                    'tolerance_percent': tolerance
                })
            
            sample_df = pd.DataFrame(sample_data)
            df = pd.concat([df, sample_df], ignore_index=True)
            print(f"   âž• Added {len(sample_data)} sample records")
        
        return df
    
    def wait_for_influxdb(self, timeout=60):
        """Wait for InfluxDB to be ready"""
        print("â³ Checking InfluxDB availability...")
        
        import requests
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            try:
                response = requests.get(f"{self.influx_url}/health", timeout=5)
                if response.status_code == 200:
                    print("âœ… InfluxDB is ready")
                    return True
            except:
                pass
            
            print("   Waiting for InfluxDB...")
            time.sleep(5)
        
        print("âš ï¸  InfluxDB not available (using SQLite only)")
        return False
    
    def create_sqlite_database(self):
        """Create SQLite database with enhanced schema"""
        print("ðŸ—„ï¸ Creating SQLite database...")
        
        conn = sqlite3.connect(self.sqlite_db)
        cursor = conn.cursor()
        
        # Drop existing tables
        cursor.execute('DROP TABLE IF EXISTS component_tests')
        cursor.execute('DROP TABLE IF EXISTS batch_statistics')
        cursor.execute('DROP TABLE IF EXISTS daily_metrics')
        cursor.execute('DROP TABLE IF EXISTS file_processing_log')
        
        # Enhanced component test results table
        cursor.execute('''
        CREATE TABLE component_tests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            batch_id TEXT NOT NULL,
            component_id TEXT NOT NULL,
            component_type TEXT NOT NULL,
            supplier TEXT NOT NULL,
            nominal_value REAL NOT NULL,
            measured_value REAL NOT NULL,
            deviation_percent REAL NOT NULL,
            pass_fail TEXT NOT NULL,
            temperature_c REAL,
            humidity_percent REAL,
            tolerance_percent REAL,
            esr_ohm REAL,
            test_frequency_hz INTEGER,
            test_channel INTEGER,
            operator TEXT,
            package_size TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        ''')
        
        # Batch statistics table
        cursor.execute('''
        CREATE TABLE batch_statistics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            batch_id TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            supplier TEXT NOT NULL,
            component_type TEXT NOT NULL,
            total_tested INTEGER NOT NULL,
            pass_count INTEGER NOT NULL,
            pass_rate REAL NOT NULL,
            mean_value REAL NOT NULL,
            std_deviation REAL,
            min_value REAL,
            max_value REAL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        ''')
        
        # Daily metrics table
        cursor.execute('''
        CREATE TABLE daily_metrics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            total_components INTEGER NOT NULL,
            overall_pass_rate REAL NOT NULL,
            avg_temperature REAL NOT NULL,
            avg_humidity REAL,
            unique_batches INTEGER,
            unique_suppliers INTEGER,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        ''')
        
        # File processing log
        cursor.execute('''
        CREATE TABLE file_processing_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            file_format TEXT NOT NULL,
            records_processed INTEGER NOT NULL,
            processing_time_seconds REAL,
            status TEXT NOT NULL,
            error_message TEXT,
            processed_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        ''')
        
        conn.commit()
        conn.close()
        print("âœ… Enhanced SQLite database created")
    
    def store_in_sqlite(self, df):
        """Store data in SQLite with enhanced analytics"""
        print("ðŸ’¾ Storing data in SQLite...")
        
        conn = sqlite3.connect(self.sqlite_db)
        
        # Store raw data
        df_sqlite = df[[col for col in df.columns if col in 
                       self.required_columns + self.optional_columns]].copy()
        
        df_sqlite.to_sql('component_tests', conn, if_exists='append', index=False)
        
        # Calculate enhanced batch statistics
        batch_stats = []
        for batch_id in df['batch_id'].unique():
            batch_data = df[df['batch_id'] == batch_id]
            
            for comp_type in batch_data['component_type'].unique():
                type_data = batch_data[batch_data['component_type'] == comp_type]
                
                if len(type_data) == 0:
                    continue
                
                pass_count = (type_data['pass_fail'] == 'PASS').sum()
                total = len(type_data)
                pass_rate = (pass_count / total) * 100
                
                batch_stats.append({
                    'batch_id': batch_id,
                    'timestamp': type_data['timestamp'].iloc[0].strftime('%Y-%m-%d %H:%M:%S'),
                    'supplier': type_data['supplier'].iloc[0],
                    'component_type': comp_type,
                    'total_tested': total,
                    'pass_count': pass_count,
                    'pass_rate': round(pass_rate, 2),
                    'mean_value': round(type_data['measured_value'].mean(), 6),
                    'std_deviation': round(type_data['measured_value'].std(), 6),
                    'min_value': round(type_data['measured_value'].min(), 6),
                    'max_value': round(type_data['measured_value'].max(), 6)
                })
        
        pd.DataFrame(batch_stats).to_sql('batch_statistics', conn, if_exists='append', index=False)
        
        # Calculate enhanced daily metrics
        df['date'] = df['timestamp'].dt.date
        daily_stats = []
        
        for date in df['date'].unique():
            daily_data = df[df['date'] == date]
            total_components = len(daily_data)
            pass_rate = (daily_data['pass_fail'] == 'PASS').sum() / total_components * 100
            
            daily_stats.append({
                'date': str(date),
                'total_components': total_components,
                'overall_pass_rate': round(pass_rate, 2),
                'avg_temperature': round(daily_data['temperature_c'].mean(), 2),
                'avg_humidity': round(daily_data['humidity_percent'].mean(), 2),
                'unique_batches': daily_data['batch_id'].nunique(),
                'unique_suppliers': daily_data['supplier'].nunique()
            })
        
        pd.DataFrame(daily_stats).to_sql('daily_metrics', conn, if_exists='append', index=False)
        
        conn.close()
        print("âœ… Data stored in SQLite with enhanced analytics")
    
    def store_in_influxdb(self, df):
        """Store data in InfluxDB for time-series analytics"""
        print("ðŸ“Š Storing data in InfluxDB...")
        
        try:
            client = InfluxDBClient(
                url=self.influx_url,
                token=self.influx_token,
                org=self.influx_org
            )
            
            write_api = client.write_api(write_options=SYNCHRONOUS)
            
            points = []
            for _, row in df.iterrows():
                point = Point("component_test") \
                    .tag("supplier", str(row['supplier'])) \
                    .tag("component_type", str(row['component_type'])) \
                    .tag("batch_id", str(row['batch_id'])) \
                    .tag("pass_fail", str(row['pass_fail'])) \
                    .field("measured_value", float(row['measured_value'])) \
                    .field("deviation_percent", float(row['deviation_percent'])) \
                    .field("temperature_c", float(row.get('temperature_c', 25.0))) \
                    .field("humidity_percent", float(row.get('humidity_percent', 45.0))) \
                    .time(row['timestamp'])
                
                points.append(point)
            
            # Write in chunks for better performance
            chunk_size = 1000
            for i in range(0, len(points), chunk_size):
                chunk = points[i:i+chunk_size]
                write_api.write(bucket=self.influx_bucket, record=chunk)
                
                if i % 10000 == 0:
                    print(f"   Wrote {i:,} points to InfluxDB...")
            
            print(f"âœ… Stored {len(points):,} points in InfluxDB")
            client.close()
            
        except Exception as e:
            print(f"âŒ Failed to store in InfluxDB: {e}")
            print("   (SQLite storage completed successfully)")
    
    def export_grafana_json(self):
        """Export enhanced Grafana JSON data"""
        print("ðŸ“Š Exporting Grafana-compatible JSON...")
        
        conn = sqlite3.connect(self.sqlite_db)
        
        daily_query = """
        SELECT date, total_components, overall_pass_rate, avg_temperature, avg_humidity,
               unique_batches, unique_suppliers
        FROM daily_metrics ORDER BY date
        """
        
        daily_data = pd.read_sql_query(daily_query, conn)
        conn.close()
        
        grafana_series = []
        
        for _, row in daily_data.iterrows():
            timestamp_ms = int(pd.to_datetime(row['date']).timestamp() * 1000)
            
            metrics = {
                "Overall Pass Rate": row['overall_pass_rate'],
                "Daily Component Volume": row['total_components'],
                "Average Temperature": row['avg_temperature'],
                "Average Humidity": row.get('avg_humidity', 45),
                "Unique Batches": row.get('unique_batches', 1),
                "Suppliers Active": row.get('unique_suppliers', 1)
            }
            
            for metric_name, value in metrics.items():
                if pd.notna(value):
                    grafana_series.append({
                        "target": metric_name,
                        "datapoints": [[float(value), timestamp_ms]]
                    })
        
        with open('grafana_data.json', 'w') as f:
            json.dump({"data": grafana_series}, f, indent=2)
        
        print(f"âœ… Exported {len(grafana_series)} time series to grafana_data.json")
    
    def log_processing_results(self, filename, file_format, records_processed, 
                             processing_time, status, error_message=None):
        """Log processing results for audit trail"""
        conn = sqlite3.connect(self.sqlite_db)
        
        log_entry = pd.DataFrame([{
            'filename': filename,
            'file_format': file_format,
            'records_processed': records_processed,
            'processing_time_seconds': processing_time,
            'status': status,
            'error_message': error_message
        }])
        
        log_entry.to_sql('file_processing_log', conn, if_exists='append', index=False)
        conn.close()
    
    def run_complete_pipeline(self, input_file=None):
        """Run the complete universal data processing pipeline"""
        start_time = time.time()
        
        print("ðŸš€ Starting MatriqGo Universal Data Pipeline")
        print("=" * 60)
        
        try:
            # Set input file if provided
            if input_file:
                self.input_file = input_file
            
            # Create database
            self.create_sqlite_database()
            
            # Load and process data
            df = self.load_data()
            file_format = Path(self.input_file).suffix.lower()
            
            df = self.standardize_columns(df)
            df = self.validate_data_structure(df)
            df = self.clean_and_transform_data(df)
            df = self.generate_sample_data_if_empty(df)
            
            # Store data
            self.store_in_sqlite(df)
            
            # Try InfluxDB if available
            if self.wait_for_influxdb():
                self.store_in_influxdb(df)
            
            # Export Grafana data
            self.export_grafana_json()
            
            # Calculate processing time
            processing_time = time.time() - start_time
            
            # Log results
            self.log_processing_results(
                filename=self.input_file,
                file_format=file_format,
                records_processed=len(df),
                processing_time=processing_time,
                status='SUCCESS'
            )
            
            # Print summary
            print("=" * 60)
            print("ðŸŽ¯ Pipeline Complete! Summary:")
            print(f"ðŸ“ Input file: {self.input_file} ({file_format})")
            print(f"ðŸ“Š Records processed: {len(df):,}")
            print(f"ðŸ“ˆ Overall pass rate: {(df['pass_fail'] == 'PASS').sum() / len(df) * 100:.2f}%")
            print(f"ðŸ­ Suppliers: {df['supplier'].nunique()}")
            print(f"ðŸ“¦ Batches: {df['batch_id'].nunique()}")
            print(f"ðŸ“… Date range: {df['timestamp'].min().date()} to {df['timestamp'].max().date()}")
            print(f"â±ï¸  Processing time: {processing_time:.2f} seconds")
            
            print("\nðŸ“ Files created:")
            print(f"  â€¢ {self.sqlite_db} - Enhanced SQLite database")
            print("  â€¢ grafana_data.json - Dashboard time series data")
            
            print("\nâœ… Ready for demo and analysis!")
            
        except Exception as e:
            processing_time = time.time() - start_time
            
            # Log error
            self.log_processing_results(
                filename=self.input_file or 'unknown',
                file_format='unknown',
                records_processed=0,
                processing_time=processing_time,
                status='ERROR',
                error_message=str(e)
            )
            
            print(f"âŒ Pipeline failed: {e}")
            raise

if __name__ == "__main__":
    import sys
    
    # Accept input file as command line argument
    input_file = sys.argv[1] if len(sys.argv) > 1 else None
    
    pipeline = MatriqGoUniversalPipeline(input_file)
    pipeline.run_complete_pipeline()