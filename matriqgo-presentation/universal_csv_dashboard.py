#!/usr/bin/env python3
"""
Generic Universal CSV Dashboard
Automatically detects CSV structure and creates appropriate visualizations
Works with ANY CSV file format - completely dynamic and intelligent
"""

import streamlit as st
import pandas as pd
import numpy as np
import sqlite3
import os
from datetime import datetime, timedelta
import re
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Configure Streamlit page
st.set_page_config(
    page_title="Universal CSV Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for professional styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #2E86AB;
        text-align: center;
        margin-bottom: 2rem;
        font-weight: bold;
    }
    .metric-container {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .insight-box {
        background-color: #e8f4fd;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #2E86AB;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

class CSVAnalyzer:
    """Intelligent CSV analysis and categorization"""
    
    def __init__(self, df):
        self.df = df
        self.insights = []
        
    def detect_column_types(self):
        """Intelligently detect what each column represents"""
        column_info = {}
        
        for col in self.df.columns:
            col_lower = col.lower()
            sample_values = self.df[col].dropna().head(100)
            
            # Detect data type
            if pd.api.types.is_numeric_dtype(self.df[col]):
                if self.df[col].dtype in ['int64', 'int32']:
                    data_type = 'integer'
                else:
                    data_type = 'float'
            elif pd.api.types.is_datetime64_any_dtype(self.df[col]):
                data_type = 'datetime'
            else:
                data_type = 'categorical'
            
            # Detect semantic meaning
            semantic_type = self.detect_semantic_type(col, sample_values)
            
            # Detect if it's suitable for grouping
            unique_ratio = self.df[col].nunique() / len(self.df)
            is_groupable = unique_ratio < 0.1 and self.df[col].nunique() > 1
            
            column_info[col] = {
                'data_type': data_type,
                'semantic_type': semantic_type,
                'unique_count': self.df[col].nunique(),
                'unique_ratio': unique_ratio,
                'is_groupable': is_groupable,
                'has_nulls': self.df[col].isnull().any(),
                'null_percentage': (self.df[col].isnull().sum() / len(self.df)) * 100
            }
        
        return column_info
    
    def detect_semantic_type(self, col_name, sample_values):
        """Detect what the column semantically represents"""
        col_lower = col_name.lower()
        
        # ID patterns
        if any(keyword in col_lower for keyword in ['id', 'key', 'index', 'number']):
            return 'identifier'
        
        # Date/time patterns
        if any(keyword in col_lower for keyword in ['date', 'time', 'timestamp', 'created', 'updated']):
            return 'datetime'
        
        # Name patterns
        if any(keyword in col_lower for keyword in ['name', 'title', 'label', 'description']):
            return 'name'
        
        # Category patterns
        if any(keyword in col_lower for keyword in ['type', 'category', 'class', 'group', 'status', 'state']):
            return 'category'
        
        # Location patterns
        if any(keyword in col_lower for keyword in ['location', 'address', 'city', 'country', 'region']):
            return 'location'
        
        # Measurement patterns
        if any(keyword in col_lower for keyword in ['value', 'amount', 'count', 'rate', 'percentage', 'score']):
            return 'measurement'
        
        # Temperature patterns
        if any(keyword in col_lower for keyword in ['temp', 'temperature', 'celsius', 'fahrenheit']):
            return 'temperature'
        
        # Pass/Fail patterns
        if sample_values.dtype == 'object':
            unique_vals = set(str(v).lower() for v in sample_values.unique()[:10])
            if any(val in unique_vals for val in ['pass', 'fail', 'true', 'false', 'yes', 'no']):
                return 'binary_outcome'
        
        # Supplier/Brand patterns
        if any(keyword in col_lower for keyword in ['supplier', 'brand', 'manufacturer', 'vendor']):
            return 'supplier'
        
        # Default based on data characteristics
        if sample_values.dtype == 'object':
            return 'categorical'
        else:
            return 'numeric'
    
    def suggest_visualizations(self, column_info):
        """Suggest appropriate visualizations based on data"""
        suggestions = []
        
        # Find categorical columns for grouping
        categorical_cols = [col for col, info in column_info.items() 
                          if info['is_groupable'] and info['semantic_type'] in ['category', 'supplier', 'binary_outcome']]
        
        # Find numeric columns for metrics
        numeric_cols = [col for col, info in column_info.items() 
                       if info['data_type'] in ['integer', 'float'] and info['semantic_type'] == 'measurement']
        
        # Find datetime columns
        datetime_cols = [col for col, info in column_info.items() 
                        if info['semantic_type'] == 'datetime' or 'date' in col.lower() or 'time' in col.lower()]
        
        # Binary outcome analysis
        binary_cols = [col for col, info in column_info.items() 
                      if info['semantic_type'] == 'binary_outcome']
        
        return {
            'categorical_columns': categorical_cols,
            'numeric_columns': numeric_cols,
            'datetime_columns': datetime_cols,
            'binary_columns': binary_cols,
            'groupable_columns': [col for col, info in column_info.items() if info['is_groupable']]
        }

@st.cache_data
def load_csv_files():
    """Load all CSV files in the current directory"""
    csv_files = []
    
    # Look for CSV files in current directory
    for file in os.listdir('.'):
        if file.endswith('.csv'):
            csv_files.append(file)
    
    # Also check for database
    has_database = os.path.exists('matriqgo_testing.db')
    
    return csv_files, has_database

@st.cache_data
def load_data_source(source_type, filename=None):
    """Load data from various sources"""
    try:
        if source_type == "database" and os.path.exists('matriqgo_testing.db'):
            conn = sqlite3.connect('matriqgo_testing.db')
            df = pd.read_sql_query("SELECT * FROM component_tests LIMIT 10000", conn)
            conn.close()
            st.success(f"✅ Loaded {len(df)} rows from database")
            return df
            
        elif source_type == "csv" and filename:
            # Try different encodings and separators
            encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
            separators = [',', ';', '\t', '|']
            
            for encoding in encodings:
                for sep in separators:
                    try:
                        df = pd.read_csv(filename, encoding=encoding, sep=sep)
                        if len(df.columns) > 1 and len(df) > 0:  # Valid CSV
                            st.success(f"✅ Loaded {len(df)} rows, {len(df.columns)} columns from {filename}")
                            return df
                    except:
                        continue
            
            st.error(f"❌ Could not read {filename} with any encoding/separator combination")
            return None
            
        elif source_type == "sample":
            # Create comprehensive sample data
            np.random.seed(42)
            data = []
            
            categories = ['Electronics', 'Automotive', 'Industrial', 'Consumer', 'Medical']
            suppliers = ['SupplierA', 'SupplierB', 'SupplierC', 'SupplierD', 'SupplierE']
            products = ['Product1', 'Product2', 'Product3', 'Product4', 'Product5']
            statuses = ['Active', 'Inactive', 'Pending', 'Completed']
            pass_fail = ['PASS', 'FAIL']
            
            for i in range(1000):
                data.append({
                    'ID': f'ID_{i:04d}',
                    'Timestamp': datetime.now() - timedelta(days=np.random.randint(0, 365)),
                    'Category': np.random.choice(categories),
                    'Supplier': np.random.choice(suppliers),
                    'Product': np.random.choice(products),
                    'Value': np.random.uniform(10, 1000),
                    'Quantity': np.random.randint(1, 100),
                    'Score': np.random.uniform(0, 100),
                    'Temperature': np.random.normal(25, 5),
                    'Status': np.random.choice(statuses),
                    'Pass_Fail': np.random.choice(pass_fail, p=[0.85, 0.15]),
                    'Price': np.random.uniform(1, 500),
                    'Rating': np.random.uniform(1, 5)
                })
            
            df = pd.DataFrame(data)
            st.info("📊 Using comprehensive sample data for demonstration")
            return df
    
    except Exception as e:
        st.error(f"❌ Error loading data: {e}")
        return None

def create_summary_metrics(df, analyzer):
    """Create dynamic summary metrics based on data"""
    if df is None or df.empty:
        return
    
    st.subheader("📊 Dataset Overview")
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("Total Records", f"{len(df):,}")
    
    with col2:
        st.metric("Total Columns", f"{len(df.columns)}")
    
    with col3:
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        st.metric("Numeric Columns", f"{len(numeric_cols)}")
    
    with col4:
        categorical_cols = df.select_dtypes(include=['object']).columns
        st.metric("Text Columns", f"{len(categorical_cols)}")
    
    with col5:
        null_percentage = (df.isnull().sum().sum() / (len(df) * len(df.columns))) * 100
        st.metric("Data Completeness", f"{100-null_percentage:.1f}%")

def create_intelligent_analysis(df, analyzer):
    """Create intelligent analysis based on detected patterns"""
    column_info = analyzer.detect_column_types()
    suggestions = analyzer.suggest_visualizations(column_info)
    
    st.subheader("🧠 Intelligent Data Analysis")
    
    # Show column analysis
    with st.expander("🔍 Column Analysis", expanded=False):
        col_df = pd.DataFrame.from_dict(column_info, orient='index')
        st.dataframe(col_df, use_container_width=True)
    
    # Create visualizations based on suggestions
    tabs = st.tabs(["📈 Overview", "📊 Categories", "🔢 Metrics", "📅 Time Series", "📋 Details"])
    
    with tabs[0]:  # Overview
        create_overview_charts(df, suggestions)
    
    with tabs[1]:  # Categories
        create_categorical_analysis(df, suggestions)
    
    with tabs[2]:  # Metrics
        create_metrics_analysis(df, suggestions)
    
    with tabs[3]:  # Time Series
        create_time_series_analysis(df, suggestions)
    
    with tabs[4]:  # Details
        create_detailed_analysis(df, column_info)

def create_overview_charts(df, suggestions):
    """Create overview visualizations"""
    st.write("### 📈 Data Overview")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Distribution of categorical data
        if suggestions['categorical_columns']:
            cat_col = suggestions['categorical_columns'][0]
            value_counts = df[cat_col].value_counts().head(10)
            
            fig = px.pie(
                values=value_counts.values,
                names=value_counts.index,
                title=f"Distribution of {cat_col}"
            )
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Numeric distribution
        if suggestions['numeric_columns']:
            num_col = suggestions['numeric_columns'][0]
            
            fig = px.histogram(
                df,
                x=num_col,
                title=f"Distribution of {num_col}",
                nbins=30
            )
            st.plotly_chart(fig, use_container_width=True)

def create_categorical_analysis(df, suggestions):
    """Create categorical data analysis"""
    st.write("### 📊 Categorical Analysis")
    
    if not suggestions['categorical_columns']:
        st.info("No suitable categorical columns found for analysis")
        return
    
    # Allow user to select columns
    selected_cat = st.selectbox(
        "Select categorical column:",
        suggestions['categorical_columns']
    )
    
    if selected_cat:
        col1, col2 = st.columns(2)
        
        with col1:
            # Value counts
            value_counts = df[selected_cat].value_counts().head(15)
            fig = px.bar(
                x=value_counts.index,
                y=value_counts.values,
                title=f"Count by {selected_cat}",
                labels={'x': selected_cat, 'y': 'Count'}
            )
            fig.update_xaxes(tickangle=45)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # If there's a numeric column, show aggregation
            if suggestions['numeric_columns']:
                num_col = st.selectbox(
                    "Select numeric column for aggregation:",
                    suggestions['numeric_columns']
                )
                
                if num_col:
                    agg_data = df.groupby(selected_cat)[num_col].mean().sort_values(ascending=False).head(15)
                    
                    fig = px.bar(
                        x=agg_data.index,
                        y=agg_data.values,
                        title=f"Average {num_col} by {selected_cat}",
                        labels={'x': selected_cat, 'y': f'Average {num_col}'}
                    )
                    fig.update_xaxes(tickangle=45)
                    st.plotly_chart(fig, use_container_width=True)

def create_metrics_analysis(df, suggestions):
    """Create metrics and numeric analysis"""
    st.write("### 🔢 Numeric Metrics Analysis")
    
    if not suggestions['numeric_columns']:
        st.info("No numeric columns found for analysis")
        return
    
    # Select columns for analysis
    selected_metrics = st.multiselect(
        "Select numeric columns to analyze:",
        suggestions['numeric_columns'],
        default=suggestions['numeric_columns'][:3]
    )
    
    if selected_metrics:
        # Correlation analysis
        if len(selected_metrics) > 1:
            st.write("#### Correlation Matrix")
            corr_matrix = df[selected_metrics].corr()
            
            fig = px.imshow(
                corr_matrix,
                text_auto=True,
                aspect="auto",
                title="Correlation Matrix",
                color_continuous_scale="RdBu"
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # Distribution comparison
        st.write("#### Distribution Comparison")
        fig = make_subplots(
            rows=1, cols=len(selected_metrics),
            subplot_titles=selected_metrics
        )
        
        for i, col in enumerate(selected_metrics, 1):
            fig.add_trace(
                go.Histogram(x=df[col], name=col, showlegend=False),
                row=1, col=i
            )
        
        fig.update_layout(height=400, title_text="Distribution of Selected Metrics")
        st.plotly_chart(fig, use_container_width=True)
        
        # Summary statistics
        st.write("#### Summary Statistics")
        st.dataframe(df[selected_metrics].describe(), use_container_width=True)

def create_time_series_analysis(df, suggestions):
    """Create time series analysis if datetime columns exist"""
    st.write("### 📅 Time Series Analysis")
    
    # Try to find datetime columns
    datetime_cols = []
    for col in df.columns:
        if 'date' in col.lower() or 'time' in col.lower():
            datetime_cols.append(col)
    
    # Also check for columns that might be convertible to datetime
    for col in df.columns:
        if df[col].dtype == 'object':
            sample_val = str(df[col].dropna().iloc[0]) if not df[col].dropna().empty else ""
            if re.match(r'\d{4}-\d{2}-\d{2}', sample_val) or re.match(r'\d{2}/\d{2}/\d{4}', sample_val):
                datetime_cols.append(col)
    
    if not datetime_cols:
        st.info("No datetime columns detected. Cannot create time series analysis.")
        return
    
    # Select datetime column
    selected_datetime = st.selectbox("Select datetime column:", datetime_cols)
    
    if selected_datetime:
        try:
            # Convert to datetime
            df_temp = df.copy()
            df_temp[selected_datetime] = pd.to_datetime(df_temp[selected_datetime])
            
            # Group by date and create time series
            if suggestions['numeric_columns']:
                selected_metric = st.selectbox(
                    "Select metric for time series:",
                    suggestions['numeric_columns']
                )
                
                if selected_metric:
                    # Daily aggregation
                    daily_data = df_temp.set_index(selected_datetime).resample('D')[selected_metric].agg(['mean', 'count']).reset_index()
                    
                    fig = make_subplots(
                        rows=2, cols=1,
                        subplot_titles=[f'Daily Average {selected_metric}', 'Daily Record Count'],
                        vertical_spacing=0.1
                    )
                    
                    fig.add_trace(
                        go.Scatter(
                            x=daily_data[selected_datetime],
                            y=daily_data['mean'],
                            mode='lines+markers',
                            name=f'Avg {selected_metric}',
                            line=dict(width=3)
                        ),
                        row=1, col=1
                    )
                    
                    fig.add_trace(
                        go.Bar(
                            x=daily_data[selected_datetime],
                            y=daily_data['count'],
                            name='Daily Count',
                            opacity=0.7
                        ),
                        row=2, col=1
                    )
                    
                    fig.update_layout(height=600, title_text="Time Series Analysis")
                    st.plotly_chart(fig, use_container_width=True)
        
        except Exception as e:
            st.error(f"Error creating time series: {e}")
            st.info("The selected column might not be in a recognizable datetime format")

def create_detailed_analysis(df, column_info):
    """Create detailed data analysis"""
    st.write("### 📋 Detailed Data Analysis")
    
    # Data quality report
    st.write("#### Data Quality Report")
    quality_data = []
    
    for col, info in column_info.items():
        quality_data.append({
            'Column': col,
            'Type': info['data_type'],
            'Semantic Type': info['semantic_type'],
            'Unique Values': info['unique_count'],
            'Missing %': f"{info['null_percentage']:.1f}%",
            'Can Group By': "Yes" if info['is_groupable'] else "No"
        })
    
    quality_df = pd.DataFrame(quality_data)
    st.dataframe(quality_df, use_container_width=True)
    
    # Sample data
    st.write("#### Sample Data")
    st.dataframe(df.head(100), use_container_width=True)
    
    # Column statistics
    st.write("#### Column Statistics")
    st.dataframe(df.describe(include='all'), use_container_width=True)

def create_filters_sidebar(df):
    """Create dynamic filters based on data"""
    st.sidebar.header("🎯 Data Filters")
    
    filtered_df = df.copy()
    
    # Automatic filter creation for categorical columns
    for col in df.columns:
        if df[col].dtype == 'object' and df[col].nunique() <= 20 and df[col].nunique() > 1:
            unique_vals = ['All'] + sorted(df[col].dropna().unique().tolist())
            selected_val = st.sidebar.selectbox(f"Filter by {col}:", unique_vals, key=f"filter_{col}")
            
            if selected_val != 'All':
                filtered_df = filtered_df[filtered_df[col] == selected_val]
    
    # Numeric range filters
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    for col in numeric_cols[:3]:  # Limit to first 3 numeric columns
        if df[col].nunique() > 10:  # Only create slider if enough unique values
            min_val, max_val = float(df[col].min()), float(df[col].max())
            selected_range = st.sidebar.slider(
                f"{col} Range:",
                min_val, max_val, (min_val, max_val),
                key=f"range_{col}"
            )
            filtered_df = filtered_df[
                (filtered_df[col] >= selected_range[0]) & 
                (filtered_df[col] <= selected_range[1])
            ]
    
    # Show filter summary
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 📊 Current Selection")
    st.sidebar.info(f"**{len(filtered_df):,}** records selected\n**{len(filtered_df)/len(df)*100:.1f}%** of total data")
    
    return filtered_df

def main():
    """Main dashboard application"""
    
    # Header
    st.markdown('<h1 class="main-header">📊 Universal CSV Dashboard</h1>', unsafe_allow_html=True)
    st.markdown("### Intelligent Analysis for Any CSV File Format")
    
    # Data source selection
    st.sidebar.header("📁 Data Source")
    
    csv_files, has_database = load_csv_files()
    
    # Source options
    source_options = []
    if has_database:
        source_options.append("Database (SQLite)")
    if csv_files:
        source_options.extend([f"CSV: {file}" for file in csv_files])
    source_options.append("Sample Data (Demo)")
    
    # File upload option
    uploaded_file = st.sidebar.file_uploader("Upload your CSV file:", type=['csv'])
    
    if uploaded_file:
        # Save uploaded file temporarily
        with open(f"temp_{uploaded_file.name}", "wb") as f:
            f.write(uploaded_file.getbuffer())
        source_options.insert(0, f"Uploaded: {uploaded_file.name}")
        selected_source = source_options[0]
    else:
        selected_source = st.sidebar.selectbox("Select data source:", source_options)
    
    # Load data based on selection
    if "Database" in selected_source:
        df = load_data_source("database")
    elif "CSV:" in selected_source or "Uploaded:" in selected_source:
        filename = selected_source.split(": ")[1]
        if "Uploaded:" in selected_source:
            filename = f"temp_{filename}"
        df = load_data_source("csv", filename)
    else:
        df = load_data_source("sample")
    
    if df is None or df.empty:
        st.error("❌ No data could be loaded. Please check your data source.")
        st.stop()
    
    # Initialize analyzer
    analyzer = CSVAnalyzer(df)
    
    # Apply filters
    filtered_df = create_filters_sidebar(df)
    
    # Main dashboard content
    create_summary_metrics(filtered_df, analyzer)
    st.markdown("---")
    create_intelligent_analysis(filtered_df, analyzer)
    
    # Footer
    st.markdown("---")
    st.markdown("### 🚀 Universal Dashboard Features")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.info("""
        **📊 Smart Detection**
        - Automatic column type detection
        - Semantic meaning analysis  
        - Optimal visualization suggestions
        """)
    
    with col2:
        st.info("""
        **🎯 Dynamic Filtering**
        - Auto-generated filters
        - Real-time data updates
        - Intelligent range sliders
        """)
    
    with col3:
        st.info("""
        **📈 Comprehensive Analysis**
        - Multiple visualization types
        - Statistical summaries
        - Data quality reports
        """)
    
    # Cleanup temporary files
    if uploaded_file:
        try:
            os.remove(f"temp_{uploaded_file.name}")
        except:
            pass

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        st.error(f"Error running dashboard: {e}")
        st.write("Please ensure all required libraries are installed:")
        st.code("pip install streamlit pandas numpy plotly")