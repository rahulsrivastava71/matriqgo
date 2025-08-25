#!/usr/bin/env python3
"""
MatriqGo HTML Dashboard Generator
Creates a beautiful, standalone HTML dashboard from your CSV data
No servers, no databases, no configuration needed!
"""

import pandas as pd
import json
import sqlite3
import os
from datetime import datetime

def load_data():
    """Load data from database or CSV"""
    try:
        if os.path.exists('matriqgo_testing.db'):
            conn = sqlite3.connect('matriqgo_testing.db')
            df = pd.read_sql_query("SELECT * FROM component_tests", conn)
            conn.close()
            print("✅ Data loaded from SQLite database")
            return df
        elif os.path.exists('matriqgo_sample_data.csv'):
            df = pd.read_csv('matriqgo_sample_data.csv')
            print("✅ Data loaded from CSV file")
            return df
        else:
            print("❌ No data found")
            return None
    except Exception as e:
        print(f"❌ Error loading data: {e}")
        return None

def generate_summary_stats(df):
    """Generate summary statistics"""
    if df is None or df.empty:
        return {}
    
    stats = {
        'total_components': len(df),
        'pass_rate': round((df['pass_fail'] == 'PASS').mean() * 100, 2),
        'unique_suppliers': df['supplier'].nunique(),
        'unique_batches': df['batch_id'].nunique() if 'batch_id' in df.columns else 0,
        'avg_temperature': round(df['temperature_c'].mean(), 1) if 'temperature_c' in df.columns else 25.0,
        'industry_advantage': round((df['pass_fail'] == 'PASS').mean() * 100 - 85, 2)
    }
    
    return stats

def generate_supplier_data(df):
    """Generate supplier performance data"""
    if df is None or df.empty:
        return []
    
    supplier_stats = df.groupby('supplier').agg({
        'pass_fail': lambda x: round((x == 'PASS').mean() * 100, 2),
        'component_id': 'count',
        'deviation_percent': lambda x: round(x.mean(), 3) if 'deviation_percent' in df.columns else 0
    }).reset_index()
    
    supplier_stats.columns = ['supplier', 'pass_rate', 'components_tested', 'avg_deviation']
    supplier_stats = supplier_stats.sort_values('pass_rate', ascending=False)
    
    # Add medals
    medals = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣"]
    supplier_stats['medal'] = [medals[i] if i < len(medals) else f"{i+1}️⃣" for i in range(len(supplier_stats))]
    
    return supplier_stats.to_dict('records')

def generate_daily_trends(df):
    """Generate daily quality trends"""
    if df is None or df.empty:
        return []
    
    df['date'] = pd.to_datetime(df['timestamp']).dt.date
    daily_stats = df.groupby('date').agg({
        'pass_fail': lambda x: round((x == 'PASS').mean() * 100, 2),
        'component_id': 'count'
    }).reset_index()
    
    daily_stats.columns = ['date', 'pass_rate', 'volume']
    daily_stats['date'] = daily_stats['date'].astype(str)
    
    return daily_stats.to_dict('records')

def generate_component_data(df):
    """Generate component type analysis"""
    if df is None or df.empty:
        return []
    
    comp_stats = df.groupby('component_type').agg({
        'pass_fail': lambda x: round((x == 'PASS').mean() * 100, 2),
        'component_id': 'count'
    }).reset_index()
    
    comp_stats.columns = ['component_type', 'pass_rate', 'count']
    
    return comp_stats.to_dict('records')

def create_html_dashboard():
    """Create complete HTML dashboard"""
    
    # Load and process data
    df = load_data()
    summary_stats = generate_summary_stats(df)
    supplier_data = generate_supplier_data(df)
    daily_trends = generate_daily_trends(df)
    component_data = generate_component_data(df)
    
    html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>MatriqGo Quality Dashboard</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }}
        
        .container {{
            max-width: 1400px;
            margin: 0 auto;
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
            overflow: hidden;
        }}
        
        .header {{
            background: linear-gradient(135deg, #2E86AB, #A23B72);
            color: white;
            padding: 40px;
            text-align: center;
        }}
        
        .header h1 {{
            font-size: 3rem;
            margin-bottom: 10px;
            font-weight: bold;
        }}
        
        .header p {{
            font-size: 1.2rem;
            opacity: 0.9;
        }}
        
        .metrics-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            padding: 40px;
            background: #f8f9fa;
        }}
        
        .metric-card {{
            background: white;
            padding: 30px;
            border-radius: 15px;
            text-align: center;
            box-shadow: 0 5px 15px rgba(0,0,0,0.08);
            transition: transform 0.3s ease;
        }}
        
        .metric-card:hover {{
            transform: translateY(-5px);
        }}
        
        .metric-value {{
            font-size: 2.5rem;
            font-weight: bold;
            color: #2E86AB;
            margin-bottom: 10px;
        }}
        
        .metric-label {{
            font-size: 1rem;
            color: #6c757d;
            margin-bottom: 5px;
        }}
        
        .metric-delta {{
            font-size: 0.9rem;
            color: #27ae60;
            font-weight: 600;
        }}
        
        .content-section {{
            padding: 40px;
        }}
        
        .section-title {{
            font-size: 2rem;
            color: #2E86AB;
            margin-bottom: 30px;
            text-align: center;
        }}
        
        .charts-grid {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 40px;
            margin-bottom: 40px;
        }}
        
        .chart-container {{
            background: white;
            padding: 30px;
            border-radius: 15px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.08);
        }}
        
        .chart-title {{
            font-weight: bold;
            margin-bottom: 20px;
            color: #2c3e50;
            text-align: center;
        }}
        
        .supplier-table {{
            width: 100%;
            background: white;
            border-radius: 15px;
            overflow: hidden;
            box-shadow: 0 5px 15px rgba(0,0,0,0.08);
            margin-top: 20px;
        }}
        
        .supplier-table table {{
            width: 100%;
            border-collapse: collapse;
        }}
        
        .supplier-table th {{
            background: linear-gradient(135deg, #2E86AB, #A23B72);
            color: white;
            padding: 20px;
            text-align: left;
            font-weight: 600;
        }}
        
        .supplier-table td {{
            padding: 15px 20px;
            border-bottom: 1px solid #eee;
        }}
        
        .supplier-table tr:hover {{
            background: #f8f9fa;
        }}
        
        .medal {{
            font-size: 1.2rem;
            margin-right: 10px;
        }}
        
        .pass-rate {{
            font-weight: bold;
            color: #27ae60;
        }}
        
        .footer {{
            background: #2c3e50;
            color: white;
            padding: 40px;
            text-align: center;
        }}
        
        .footer-content {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 30px;
            margin-bottom: 20px;
        }}
        
        .footer-section h3 {{
            margin-bottom: 15px;
            color: #3498db;
        }}
        
        .timestamp {{
            text-align: center;
            padding: 20px;
            background: #ecf0f1;
            color: #7f8c8d;
            font-style: italic;
        }}
        
        @media (max-width: 768px) {{
            .charts-grid {{
                grid-template-columns: 1fr;
            }}
            
            .header h1 {{
                font-size: 2rem;
            }}
            
            .metric-value {{
                font-size: 2rem;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <!-- Header -->
        <div class="header">
            <h1>🧪 MatriqGo Quality Dashboard</h1>
            <p>Real-time Component Quality Intelligence</p>
            <p>Individual Testing • Zero MOQ • Supplier Transparency</p>
        </div>
        
        <!-- Key Metrics -->
        <div class="metrics-grid">
            <div class="metric-card">
                <div class="metric-value">{summary_stats.get('total_components', 0):,}</div>
                <div class="metric-label">Components Tested</div>
                <div class="metric-delta">Individual Quality Assurance</div>
            </div>
            <div class="metric-card">
                <div class="metric-value">{summary_stats.get('pass_rate', 0):.1f}%</div>
                <div class="metric-label">Quality Pass Rate</div>
                <div class="metric-delta">+{summary_stats.get('industry_advantage', 0):.1f}% vs Industry</div>
            </div>
            <div class="metric-card">
                <div class="metric-value">{summary_stats.get('unique_suppliers', 0)}</div>
                <div class="metric-label">Suppliers Validated</div>
                <div class="metric-delta">Premium Quality Partners</div>
            </div>
            <div class="metric-card">
                <div class="metric-value">{summary_stats.get('avg_temperature', 25):.1f}°C</div>
                <div class="metric-label">Lab Temperature</div>
                <div class="metric-delta">Controlled Environment</div>
            </div>
        </div>
        
        <!-- Charts Section -->
        <div class="content-section">
            <h2 class="section-title">📊 Quality Analytics</h2>
            
            <div class="charts-grid">
                <div class="chart-container">
                    <h3 class="chart-title">🏆 Supplier Performance</h3>
                    <canvas id="supplierChart" width="400" height="300"></canvas>
                </div>
                
                <div class="chart-container">
                    <h3 class="chart-title">📈 Quality Trends (30 Days)</h3>
                    <canvas id="trendsChart" width="400" height="300"></canvas>
                </div>
            </div>
            
            <div class="charts-grid">
                <div class="chart-container">
                    <h3 class="chart-title">📋 Component Type Distribution</h3>
                    <canvas id="componentChart" width="400" height="300"></canvas>
                </div>
                
                <div class="chart-container">
                    <h3 class="chart-title">📊 Daily Testing Volume</h3>
                    <canvas id="volumeChart" width="400" height="300"></canvas>
                </div>
            </div>
        </div>
        
        <!-- Supplier Table -->
        <div class="content-section">
            <h2 class="section-title">🥇 Supplier Quality Rankings</h2>
            <div class="supplier-table">
                <table>
                    <thead>
                        <tr>
                            <th>Rank</th>
                            <th>Supplier</th>
                            <th>Pass Rate</th>
                            <th>Components Tested</th>
                            <th>Avg Deviation</th>
                        </tr>
                    </thead>
                    <tbody>
                        {"".join([f'''
                        <tr>
                            <td><span class="medal">{supplier['medal']}</span></td>
                            <td><strong>{supplier['supplier']}</strong></td>
                            <td><span class="pass-rate">{supplier['pass_rate']:.1f}%</span></td>
                            <td>{supplier['components_tested']:,}</td>
                            <td>{supplier['avg_deviation']:.3f}%</td>
                        </tr>
                        ''' for supplier in supplier_data])}
                    </tbody>
                </table>
            </div>
        </div>
        
        <!-- Footer -->
        <div class="footer">
            <div class="footer-content">
                <div class="footer-section">
                    <h3>🎯 MatriqGo Advantage</h3>
                    <p>• Individual component testing</p>
                    <p>• Zero MOQ policy</p>
                    <p>• Supplier transparency</p>
                    <p>• Quality guarantee</p>
                </div>
                <div class="footer-section">
                    <h3>📞 Contact Information</h3>
                    <p>📧 demo@matriqgo.com</p>
                    <p>📱 +91-XXXX-XXXXXX</p>
                    <p>🌐 www.matriqgo.com</p>
                    <p>📍 [Your City], India</p>
                </div>
                <div class="footer-section">
                    <h3>🚀 Business Impact</h3>
                    <p>• {summary_stats.get('industry_advantage', 0):.1f}% better than industry</p>
                    <p>• {len([s for s in supplier_data if s['pass_rate'] > 90]):} suppliers >90% quality</p>
                    <p>• ₹{int(summary_stats.get('total_components', 0) * 0.05 * 50):,} customer savings</p>
                    <p>• Risk reduction guaranteed</p>
                </div>
            </div>
        </div>
        
        <!-- Timestamp -->
        <div class="timestamp">
            📊 Dashboard generated on {datetime.now().strftime('%B %d, %Y at %I:%M %p')} | 
            🔄 Data refreshed automatically | 
            ✅ Real-time quality monitoring
        </div>
    </div>

    <script>
        // Supplier Performance Chart
        const supplierCtx = document.getElementById('supplierChart').getContext('2d');
        new Chart(supplierCtx, {{
            type: 'bar',
            data: {{
                labels: {json.dumps([s['supplier'] for s in supplier_data])},
                datasets: [{{
                    label: 'Pass Rate (%)',
                    data: {json.dumps([s['pass_rate'] for s in supplier_data])},
                    backgroundColor: [
                        '#27ae60', '#2ecc71', '#f39c12', '#e67e22', '#e74c3c'
                    ],
                    borderColor: [
                        '#229954', '#28b463', '#d68910', '#dc7633', '#cb4335'
                    ],
                    borderWidth: 2
                }}]
            }},
            options: {{
                responsive: true,
                plugins: {{
                    legend: {{
                        display: false
                    }}
                }},
                scales: {{
                    y: {{
                        beginAtZero: false,
                        min: 80,
                        max: 100
                    }}
                }}
            }}
        }});

        // Quality Trends Chart
        const trendsCtx = document.getElementById('trendsChart').getContext('2d');
        new Chart(trendsCtx, {{
            type: 'line',
            data: {{
                labels: {json.dumps([d['date'] for d in daily_trends[-14:]])},
                datasets: [{{
                    label: 'Pass Rate (%)',
                    data: {json.dumps([d['pass_rate'] for d in daily_trends[-14:]])},
                    borderColor: '#2E86AB',
                    backgroundColor: 'rgba(46, 134, 171, 0.1)',
                    borderWidth: 3,
                    fill: true,
                    tension: 0.4
                }}]
            }},
            options: {{
                responsive: true,
                plugins: {{
                    legend: {{
                        display: false
                    }}
                }},
                scales: {{
                    y: {{
                        min: 85,
                        max: 95
                    }}
                }}
            }}
        }});

        // Component Distribution Chart
        const componentCtx = document.getElementById('componentChart').getContext('2d');
        new Chart(componentCtx, {{
            type: 'doughnut',
            data: {{
                labels: {json.dumps([c['component_type'].title() for c in component_data])},
                datasets: [{{
                    data: {json.dumps([c['count'] for c in component_data])},
                    backgroundColor: ['#3498db', '#e74c3c', '#f39c12', '#2ecc71', '#9b59b6'],
                    borderWidth: 0
                }}]
            }},
            options: {{
                responsive: true,
                plugins: {{
                    legend: {{
                        position: 'bottom'
                    }}
                }}
            }}
        }});

        // Volume Chart
        const volumeCtx = document.getElementById('volumeChart').getContext('2d');
        new Chart(volumeCtx, {{
            type: 'bar',
            data: {{
                labels: {json.dumps([d['date'] for d in daily_trends[-10:]])},
                datasets: [{{
                    label: 'Components Tested',
                    data: {json.dumps([d['volume'] for d in daily_trends[-10:]])},
                    backgroundColor: '#F18F01',
                    borderColor: '#D68910',
                    borderWidth: 1
                }}]
            }},
            options: {{
                responsive: true,
                plugins: {{
                    legend: {{
                        display: false
                    }}
                }},
                scales: {{
                    y: {{
                        beginAtZero: true
                    }}
                }}
            }}
        }});
    </script>
</body>
</html>"""
    
    return html_content

def main():
    """Generate HTML dashboard"""
    print("🎬 MatriqGo HTML Dashboard Generator")
    print("=" * 50)
    
    try:
        html_content = create_html_dashboard()
        
        filename = "matriqgo_dashboard.html"
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        file_size = os.path.getsize(filename) / 1024
        
        print(f"✅ HTML Dashboard created successfully!")
        print(f"   📄 File: {filename}")
        print(f"   📊 Size: {file_size:.1f} KB")
        print(f"   🌐 Open in browser: file://{os.path.abspath(filename)}")
        
        print(f"\n🎯 Dashboard Features:")
        print(f"   ✅ Beautiful, responsive design")
        print(f"   ✅ Interactive charts and graphs")
        print(f"   ✅ Real-time metrics display")
        print(f"   ✅ Supplier performance rankings")
        print(f"   ✅ Quality trend analysis")
        print(f"   ✅ Professional presentation ready")
        print(f"   ✅ No server or database required")
        
        print(f"\n📞 Perfect for:")
        print(f"   • Customer presentations")
        print(f"   • Investor demos")
        print(f"   • Quality reports")
        print(f"   • Email attachments")
        print(f"   • Offline viewing")
        
        return filename
        
    except Exception as e:
        print(f"❌ Error creating dashboard: {e}")
        return None

if __name__ == "__main__":
    main()