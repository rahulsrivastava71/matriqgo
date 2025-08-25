#!/usr/bin/env python3
"""
MatriqGo Streamlit Dashboard
Simple, beautiful web dashboard using your CSV data - No Grafana needed!
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import sqlite3
import os
from datetime import datetime, timedelta
import numpy as np

# Configure Streamlit page
st.set_page_config(
    page_title="MatriqGo Quality Dashboard",
    page_icon="🧪",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for professional styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #2E86AB;
        text-align: center;
        margin-bottom: 2rem;
        font-weight: bold;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        text-align: center;
        margin: 0.5rem;
    }
    .supplier-card {
        background: linear-gradient(135deg, #2E86AB, #A23B72);
        color: white;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    """Load data from SQLite database or CSV"""
    try:
        if os.path.exists('matriqgo_testing.db'):
            conn = sqlite3.connect('matriqgo_testing.db')
            df = pd.read_sql_query("SELECT * FROM component_tests", conn)
            conn.close()
            st.success("✅ Data loaded from SQLite database")
            return df
        elif os.path.exists('matriqgo_sample_data.csv'):
            df = pd.read_csv('matriqgo_sample_data.csv')
            st.success("✅ Data loaded from CSV file")
            return df
        else:
            st.error("❌ No data found. Please ensure matriqgo_testing.db or matriqgo_sample_data.csv exists.")
            return None
    except Exception as e:
        st.error(f"❌ Error loading data: {e}")
        return None

def create_summary_metrics(df):
    """Create summary metrics cards"""
    if df is None or df.empty:
        return
    
    # Calculate key metrics
    total_components = len(df)
    pass_rate = (df['pass_fail'] == 'PASS').mean() * 100
    unique_suppliers = df['supplier'].nunique()
    unique_batches = df['batch_id'].nunique() if 'batch_id' in df.columns else 0
    avg_temp = df['temperature_c'].mean() if 'temperature_c' in df.columns else 25.0
    
    # Display metrics in columns
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric(
            label="🧪 Components Tested",
            value=f"{total_components:,}",
            delta="Individual testing"
        )
    
    with col2:
        st.metric(
            label="✅ Quality Pass Rate",
            value=f"{pass_rate:.1f}%",
            delta=f"+{pass_rate-85:.1f}% vs industry"
        )
    
    with col3:
        st.metric(
            label="🏭 Suppliers Validated",
            value=f"{unique_suppliers}",
            delta="Premium quality"
        )
    
    with col4:
        st.metric(
            label="📦 Batches Analyzed", 
            value=f"{unique_batches}",
            delta="Full traceability"
        )
    
    with col5:
        st.metric(
            label="🌡️ Lab Temperature",
            value=f"{avg_temp:.1f}°C",
            delta="Controlled environment"
        )

def create_supplier_performance(df):
    """Create supplier performance visualization"""
    if df is None or df.empty:
        return
    
    st.subheader("🏆 Supplier Quality Rankings")
    
    # Calculate supplier performance
    supplier_stats = df.groupby('supplier').agg({
        'pass_fail': lambda x: (x == 'PASS').mean() * 100,
        'component_id': 'count',
        'deviation_percent': 'mean'
    }).round(2)
    
    supplier_stats.columns = ['Pass Rate (%)', 'Components Tested', 'Avg Deviation (%)']
    supplier_stats = supplier_stats.sort_values('Pass Rate (%)', ascending=False)
    
    # Create bar chart
    fig = px.bar(
        supplier_stats.reset_index(),
        x='supplier',
        y='Pass Rate (%)',
        title="Supplier Quality Comparison",
        color='Pass Rate (%)',
        color_continuous_scale='RdYlGn',
        text='Pass Rate (%)'
    )
    
    fig.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
    fig.update_layout(
        showlegend=False,
        height=400,
        xaxis_title="Supplier",
        yaxis_title="Pass Rate (%)",
        yaxis=dict(range=[80, 100])
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Display supplier table
    st.subheader("📊 Detailed Supplier Performance")
    
    # Add medal emojis
    medals = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣"]
    supplier_display = supplier_stats.copy()
    supplier_display.index = [f"{medals[i] if i < len(medals) else str(i+1)+'️⃣'} {supplier}" 
                            for i, supplier in enumerate(supplier_display.index)]
    
    st.dataframe(supplier_display, use_container_width=True)

def create_quality_trends(df):
    """Create quality trends over time"""
    if df is None or df.empty:
        return
    
    st.subheader("📈 Quality Trends Over Time")
    
    # Convert timestamp and group by date
    df['date'] = pd.to_datetime(df['timestamp']).dt.date
    daily_quality = df.groupby('date').agg({
        'pass_fail': lambda x: (x == 'PASS').mean() * 100,
        'component_id': 'count'
    }).round(2)
    
    daily_quality.columns = ['Pass Rate (%)', 'Components Tested']
    
    # Create subplot with secondary y-axis
    fig = make_subplots(
        specs=[[{"secondary_y": True}]],
        subplot_titles=("Daily Quality Performance",)
    )
    
    # Add pass rate line
    fig.add_trace(
        go.Scatter(
            x=daily_quality.index,
            y=daily_quality['Pass Rate (%)'],
            mode='lines+markers',
            name='Pass Rate (%)',
            line=dict(color='#2E86AB', width=3),
            marker=dict(size=8)
        ),
        secondary_y=False,
    )
    
    # Add volume bars
    fig.add_trace(
        go.Bar(
            x=daily_quality.index,
            y=daily_quality['Components Tested'],
            name='Components Tested',
            opacity=0.6,
            marker_color='#F18F01'
        ),
        secondary_y=True,
    )
    
    # Set axis titles
    fig.update_yaxes(title_text="Pass Rate (%)", secondary_y=False)
    fig.update_yaxes(title_text="Components Tested", secondary_y=True)
    fig.update_xaxes(title_text="Date")
    
    # Update layout
    fig.update_layout(
        height=500,
        hovermode='x unified',
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    
    st.plotly_chart(fig, use_container_width=True)

def create_component_analysis(df):
    """Create component type analysis"""
    if df is None or df.empty:
        return
    
    st.subheader("📋 Component Type Performance")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Component type distribution
        comp_counts = df['component_type'].value_counts()
        fig_pie = px.pie(
            values=comp_counts.values,
            names=comp_counts.index,
            title="Components by Type",
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        fig_pie.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig_pie, use_container_width=True)
    
    with col2:
        # Component type quality
        comp_quality = df.groupby('component_type')['pass_fail'].apply(
            lambda x: (x == 'PASS').mean() * 100
        ).round(1)
        
        fig_bar = px.bar(
            x=comp_quality.index,
            y=comp_quality.values,
            title="Quality by Component Type",
            labels={'y': 'Pass Rate (%)', 'x': 'Component Type'},
            color=comp_quality.values,
            color_continuous_scale='RdYlGn'
        )
        fig_bar.update_traces(texttemplate='%{y:.1f}%', textposition='outside')
        st.plotly_chart(fig_bar, use_container_width=True)

def create_batch_analysis(df):
    """Create batch analysis if batch data exists"""
    if df is None or df.empty or 'batch_id' not in df.columns:
        return
    
    st.subheader("📦 Batch Quality Analysis")
    
    # Get recent batches
    recent_batches = df.nlargest(1000, 'timestamp')['batch_id'].unique()[:20]
    
    batch_quality = df[df['batch_id'].isin(recent_batches)].groupby('batch_id').agg({
        'pass_fail': lambda x: (x == 'PASS').mean() * 100,
        'component_id': 'count',
        'supplier': lambda x: x.iloc[0]
    }).round(1)
    
    batch_quality.columns = ['Pass Rate (%)', 'Components', 'Supplier']
    batch_quality = batch_quality.sort_values('Pass Rate (%)', ascending=False)
    
    # Create scatter plot
    fig = px.scatter(
        batch_quality.reset_index(),
        x='Components',
        y='Pass Rate (%)',
        color='Supplier',
        size='Components',
        hover_data=['batch_id'],
        title="Batch Performance: Pass Rate vs Volume"
    )
    
    fig.update_layout(height=400)
    st.plotly_chart(fig, use_container_width=True)
    
    # Show batch table
    st.dataframe(batch_quality.head(10), use_container_width=True)

def create_filters_sidebar(df):
    """Create sidebar filters"""
    if df is None or df.empty:
        return df
    
    st.sidebar.header("🎯 Dashboard Filters")
    
    # Date range filter
    if 'timestamp' in df.columns:
        df['date'] = pd.to_datetime(df['timestamp']).dt.date
        min_date = df['date'].min()
        max_date = df['date'].max()
        
        date_range = st.sidebar.date_input(
            "Select Date Range",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date
        )
        
        if len(date_range) == 2:
            df = df[(df['date'] >= date_range[0]) & (df['date'] <= date_range[1])]
    
    # Supplier filter
    if 'supplier' in df.columns:
        suppliers = ['All'] + list(df['supplier'].unique())
        selected_supplier = st.sidebar.selectbox("Select Supplier", suppliers)
        if selected_supplier != 'All':
            df = df[df['supplier'] == selected_supplier]
    
    # Component type filter  
    if 'component_type' in df.columns:
        components = ['All'] + list(df['component_type'].unique())
        selected_component = st.sidebar.selectbox("Select Component Type", components)
        if selected_component != 'All':
            df = df[df['component_type'] == selected_component]
    
    # Pass/Fail filter
    pass_fail_options = ['All', 'PASS', 'FAIL']
    selected_pass_fail = st.sidebar.selectbox("Select Result", pass_fail_options)
    if selected_pass_fail != 'All':
        df = df[df['pass_fail'] == selected_pass_fail]
    
    # Show filter summary
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 📊 Current Selection")
    st.sidebar.info(f"**{len(df):,}** components matching filters")
    
    return df

def main():
    """Main dashboard application"""
    # Header
    st.markdown('<h1 class="main-header">🧪 MatriqGo Quality Dashboard</h1>', unsafe_allow_html=True)
    st.markdown("### Real-time Component Quality Intelligence")
    
    # Load data
    df = load_data()
    if df is None:
        st.stop()
    
    # Apply filters
    filtered_df = create_filters_sidebar(df)
    
    # Summary metrics
    st.markdown("---")
    create_summary_metrics(filtered_df)
    
    # Main content tabs
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Overview", "🏆 Suppliers", "📈 Trends", "📋 Components"])
    
    with tab1:
        st.markdown("### 📊 Quality Overview")
        col1, col2 = st.columns(2)
        
        with col1:
            create_supplier_performance(filtered_df)
        
        with col2:
            create_component_analysis(filtered_df)
    
    with tab2:
        create_supplier_performance(filtered_df)
        create_batch_analysis(filtered_df)
    
    with tab3:
        create_quality_trends(filtered_df)
    
    with tab4:
        create_component_analysis(filtered_df)
    
    # Footer
    st.markdown("---")
    st.markdown("### 📞 MatriqGo Contact Information")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.info("📧 **Email:** demo@matriqgo.com")
    with col2:
        st.info("📱 **Phone:** +91-XXXX-XXXXXX")
    with col3:
        st.info("🌐 **Website:** www.matriqgo.com")
    
    # Live data indicator
    st.sidebar.markdown("---")
    st.sidebar.success(f"🔄 **Last Updated:** {datetime.now().strftime('%H:%M:%S')}")
    st.sidebar.markdown("**📊 Dashboard Features:**")
    st.sidebar.markdown("✅ Real-time data filtering")
    st.sidebar.markdown("✅ Interactive visualizations") 
    st.sidebar.markdown("✅ Supplier performance tracking")
    st.sidebar.markdown("✅ Quality trend analysis")
    st.sidebar.markdown("✅ Component type insights")

if __name__ == "__main__":
    main()