#!/usr/bin/env python3
"""
Fetch predictions from API and generate dynamic dashboard HTML.
"""

import requests
import json
from datetime import datetime
import sys

def fetch_predictions():
    """Fetch predictions from the API."""
    try:
        # Try to get batch predictions
        response = requests.post(
            'http://localhost:8000/api/predictions/batch',
            json={'symbols': [
                'RELIANCE', 'TCS', 'INFY', 'WIPRO', 'HDFC',
                'ICICIBANK', 'SBIN', 'MARUTI', 'BAJAJFINSV', 'LT'
            ]},
            timeout=10
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            print(f"Error: {response.status_code}")
            return None
            
    except requests.exceptions.ConnectionError:
        print("Cannot connect to server. Make sure it's running: python main.py")
        return None
    except Exception as e:
        print(f"Error fetching predictions: {e}")
        return None

def generate_dashboard_html(predictions):
    """Generate HTML dashboard with predictions data."""
    
    if not predictions:
        print("No predictions available")
        return None
    
    # Convert predictions to list if it's a dict
    if isinstance(predictions, dict):
        pred_list = list(predictions.values())
    else:
        pred_list = predictions
    
    # Calculate stats
    total = len(pred_list)
    buys = sum(1 for p in pred_list if p.get('action') == 'BUY')
    sells = sum(1 for p in pred_list if p.get('action') == 'SELL')
    holds = sum(1 for p in pred_list if p.get('action') == 'HOLD')
    avg_conf = sum(p.get('confidence', 0) for p in pred_list) / total * 100 if total > 0 else 0
    
    # Generate predictions JSON
    predictions_json = json.dumps(pred_list, indent=2)
    
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Live Predictions Dashboard - Nifty 50</title>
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
        }}
        
        .header {{
            background: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 30px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }}
        
        .header h1 {{
            color: #333;
            margin-bottom: 10px;
            font-size: 28px;
        }}
        
        .header p {{
            color: #666;
            font-size: 14px;
        }}
        
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}
        
        .stat-card {{
            background: white;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            text-align: center;
        }}
        
        .stat-card h3 {{
            color: #666;
            font-size: 12px;
            text-transform: uppercase;
            margin-bottom: 10px;
        }}
        
        .stat-card .value {{
            font-size: 28px;
            font-weight: bold;
            color: #667eea;
        }}
        
        .predictions-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}
        
        .prediction-card {{
            background: white;
            border-radius: 10px;
            overflow: hidden;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            transition: transform 0.3s, box-shadow 0.3s;
        }}
        
        .prediction-card:hover {{
            transform: translateY(-5px);
            box-shadow: 0 8px 12px rgba(0,0,0,0.15);
        }}
        
        .card-header {{
            padding: 20px;
            border-bottom: 2px solid #f0f0f0;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}
        
        .symbol {{
            font-size: 20px;
            font-weight: bold;
            color: #333;
        }}
        
        .action {{
            padding: 6px 12px;
            border-radius: 20px;
            font-size: 12px;
            font-weight: bold;
            text-transform: uppercase;
        }}
        
        .action.buy {{
            background: #d4edda;
            color: #155724;
        }}
        
        .action.sell {{
            background: #f8d7da;
            color: #721c24;
        }}
        
        .action.hold {{
            background: #fff3cd;
            color: #856404;
        }}
        
        .card-body {{
            padding: 20px;
        }}
        
        .confidence-section {{
            margin-bottom: 20px;
        }}
        
        .confidence-label {{
            font-size: 12px;
            color: #666;
            text-transform: uppercase;
            margin-bottom: 8px;
        }}
        
        .confidence-bar {{
            width: 100%;
            height: 8px;
            background: #e0e0e0;
            border-radius: 4px;
            overflow: hidden;
        }}
        
        .confidence-fill {{
            height: 100%;
            background: linear-gradient(90deg, #667eea, #764ba2);
            border-radius: 4px;
        }}
        
        .confidence-value {{
            font-size: 14px;
            font-weight: bold;
            color: #333;
            margin-top: 5px;
        }}
        
        .signals-grid {{
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 10px;
            margin-bottom: 20px;
        }}
        
        .signal-item {{
            background: #f8f9fa;
            padding: 12px;
            border-radius: 6px;
            text-align: center;
        }}
        
        .signal-label {{
            font-size: 11px;
            color: #666;
            text-transform: uppercase;
            margin-bottom: 5px;
        }}
        
        .signal-value {{
            font-size: 16px;
            font-weight: bold;
            color: #667eea;
        }}
        
        .regime-section {{
            background: #f8f9fa;
            padding: 12px;
            border-radius: 6px;
            margin-bottom: 15px;
        }}
        
        .regime-label {{
            font-size: 11px;
            color: #666;
            text-transform: uppercase;
            margin-bottom: 5px;
        }}
        
        .regime-value {{
            font-size: 14px;
            font-weight: bold;
            color: #333;
            display: flex;
            justify-content: space-between;
        }}
        
        .reason {{
            font-size: 12px;
            color: #666;
            line-height: 1.5;
            padding: 12px;
            background: #f8f9fa;
            border-radius: 6px;
            margin-bottom: 15px;
        }}
        
        .breakdown-section {{
            font-size: 11px;
            color: #666;
        }}
        
        .breakdown-item {{
            display: flex;
            justify-content: space-between;
            padding: 6px 0;
            border-bottom: 1px solid #e0e0e0;
        }}
        
        .breakdown-item:last-child {{
            border-bottom: none;
        }}
        
        .breakdown-label {{
            font-weight: 500;
        }}
        
        .breakdown-value {{
            color: #333;
            font-weight: bold;
        }}
        
        .timestamp {{
            font-size: 10px;
            color: #999;
            margin-top: 15px;
            padding-top: 15px;
            border-top: 1px solid #e0e0e0;
        }}
        
        .filter-section {{
            background: white;
            padding: 20px;
            border-radius: 10px;
            margin-bottom: 30px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            display: flex;
            gap: 15px;
            flex-wrap: wrap;
            align-items: center;
        }}
        
        .filter-group {{
            display: flex;
            gap: 10px;
            align-items: center;
        }}
        
        .filter-group label {{
            font-size: 12px;
            color: #666;
            text-transform: uppercase;
            font-weight: 500;
        }}
        
        .filter-group select,
        .filter-group input {{
            padding: 8px 12px;
            border: 1px solid #ddd;
            border-radius: 6px;
            font-size: 12px;
        }}
        
        .btn {{
            padding: 8px 16px;
            background: #667eea;
            color: white;
            border: none;
            border-radius: 6px;
            cursor: pointer;
            font-size: 12px;
            font-weight: 500;
            transition: background 0.3s;
        }}
        
        .btn:hover {{
            background: #764ba2;
        }}
        
        .table-view {{
            background: white;
            border-radius: 10px;
            overflow: hidden;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            margin-bottom: 30px;
        }}
        
        .table-view table {{
            width: 100%;
            border-collapse: collapse;
        }}
        
        .table-view th {{
            background: #f8f9fa;
            padding: 15px;
            text-align: left;
            font-size: 12px;
            font-weight: 600;
            color: #333;
            text-transform: uppercase;
            border-bottom: 2px solid #e0e0e0;
        }}
        
        .table-view td {{
            padding: 15px;
            border-bottom: 1px solid #e0e0e0;
            font-size: 12px;
        }}
        
        .table-view tr:hover {{
            background: #f8f9fa;
        }}
        
        .view-toggle {{
            background: white;
            padding: 15px;
            border-radius: 10px;
            margin-bottom: 20px;
            display: flex;
            gap: 10px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }}
        
        .view-btn {{
            padding: 8px 16px;
            border: 2px solid #ddd;
            background: white;
            color: #666;
            border-radius: 6px;
            cursor: pointer;
            font-size: 12px;
            font-weight: 500;
            transition: all 0.3s;
        }}
        
        .view-btn.active {{
            background: #667eea;
            color: white;
            border-color: #667eea;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>Live Predictions Dashboard</h1>
            <p>Real-time stock predictions for Nifty 50 companies - Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </div>
        
        <div class="stats-grid">
            <div class="stat-card">
                <h3>Total Predictions</h3>
                <div class="value">{total}</div>
            </div>
            <div class="stat-card">
                <h3>Buy Signals</h3>
                <div class="value">{buys}</div>
            </div>
            <div class="stat-card">
                <h3>Sell Signals</h3>
                <div class="value">{sells}</div>
            </div>
            <div class="stat-card">
                <h3>Hold Signals</h3>
                <div class="value">{holds}</div>
            </div>
            <div class="stat-card">
                <h3>Avg Confidence</h3>
                <div class="value">{avg_conf:.1f}%</div>
            </div>
        </div>
        
        <div class="view-toggle">
            <button class="view-btn active" onclick="switchView('grid')">Grid View</button>
            <button class="view-btn" onclick="switchView('table')">Table View</button>
        </div>
        
        <div class="filter-section">
            <div class="filter-group">
                <label>Filter by Action:</label>
                <select id="actionFilter" onchange="filterPredictions()">
                    <option value="">All</option>
                    <option value="BUY">Buy</option>
                    <option value="SELL">Sell</option>
                    <option value="HOLD">Hold</option>
                </select>
            </div>
            <div class="filter-group">
                <label>Min Confidence:</label>
                <input type="range" id="confidenceFilter" min="0" max="100" value="0" onchange="filterPredictions()" style="width: 150px;">
                <span id="confidenceValue">0%</span>
            </div>
            <button class="btn" onclick="location.reload()">Refresh Data</button>
        </div>
        
        <div id="gridView" class="predictions-grid"></div>
        
        <div id="tableView" class="table-view" style="display: none;">
            <table>
                <thead>
                    <tr>
                        <th>Symbol</th>
                        <th>Action</th>
                        <th>Confidence</th>
                        <th>Breakout</th>
                        <th>Momentum</th>
                        <th>Volume</th>
                        <th>Regime</th>
                        <th>Multiplier</th>
                        <th>Reason</th>
                    </tr>
                </thead>
                <tbody id="tableBody">
                </tbody>
            </table>
        </div>
    </div>
    
    <script>
        const allPredictions = {predictions_json};
        let currentView = 'grid';
        
        function renderPredictions() {{
            const filtered = getFilteredPredictions();
            
            if (currentView === 'grid') {{
                renderGridView(filtered);
            }} else {{
                renderTableView(filtered);
            }}
        }}
        
        function getFilteredPredictions() {{
            const actionFilter = document.getElementById('actionFilter').value;
            const confidenceFilter = parseInt(document.getElementById('confidenceFilter').value) / 100;
            
            return allPredictions.filter(p => {{
                const actionMatch = !actionFilter || p.action === actionFilter;
                const confidenceMatch = p.confidence >= confidenceFilter;
                return actionMatch && confidenceMatch;
            }});
        }}
        
        function renderGridView(predictions) {{
            const gridView = document.getElementById('gridView');
            gridView.innerHTML = predictions.map(pred => `
                <div class="prediction-card">
                    <div class="card-header">
                        <div class="symbol">${{pred.symbol}}</div>
                        <div class="action ${{pred.action.toLowerCase()}}">${{pred.action}}</div>
                    </div>
                    <div class="card-body">
                        <div class="confidence-section">
                            <div class="confidence-label">Confidence Level</div>
                            <div class="confidence-bar">
                                <div class="confidence-fill" style="width: ${{pred.confidence * 100}}%"></div>
                            </div>
                            <div class="confidence-value">${{(pred.confidence * 100).toFixed(1)}}%</div>
                        </div>
                        
                        <div class="signals-grid">
                            <div class="signal-item">
                                <div class="signal-label">Breakout</div>
                                <div class="signal-value">${{(pred.breakout_signal * 100).toFixed(0)}}%</div>
                            </div>
                            <div class="signal-item">
                                <div class="signal-label">Momentum</div>
                                <div class="signal-value">${{(pred.momentum_signal * 100).toFixed(0)}}%</div>
                            </div>
                            <div class="signal-item">
                                <div class="signal-label">Volume</div>
                                <div class="signal-value">${{(pred.volume_signal * 100).toFixed(0)}}%</div>
                            </div>
                        </div>
                        
                        <div class="regime-section">
                            <div class="regime-label">Market Regime</div>
                            <div class="regime-value">
                                <span>${{pred.regime}}</span>
                                <span>x${{pred.regime_multiplier.toFixed(2)}}</span>
                            </div>
                        </div>
                        
                        <div class="reason">${{pred.reason || 'N/A'}}</div>
                        
                        <div class="breakdown-section">
                            <div class="breakdown-item">
                                <span class="breakdown-label">Breakout Touches:</span>
                                <span class="breakdown-value">${{pred.signal_breakdown?.breakout?.touches || 'N/A'}}</span>
                            </div>
                            <div class="breakdown-item">
                                <span class="breakdown-label">RSI:</span>
                                <span class="breakdown-value">${{pred.signal_breakdown?.momentum?.rsi || 'N/A'}}</span>
                            </div>
                            <div class="breakdown-item">
                                <span class="breakdown-label">MACD:</span>
                                <span class="breakdown-value">${{pred.signal_breakdown?.momentum?.macd_signal || 'N/A'}}</span>
                            </div>
                            <div class="breakdown-item">
                                <span class="breakdown-label">ADX:</span>
                                <span class="breakdown-value">${{pred.signal_breakdown?.momentum?.adx || 'N/A'}}</span>
                            </div>
                            <div class="breakdown-item">
                                <span class="breakdown-label">Volume Spike:</span>
                                <span class="breakdown-value">${{pred.signal_breakdown?.volume?.spike_ratio?.toFixed(1) || 'N/A'}}x</span>
                            </div>
                        </div>
                        
                        <div class="timestamp">
                            Predicted: ${{new Date(pred.predicted_at).toLocaleString()}}
                        </div>
                    </div>
                </div>
            `).join('');
        }}
        
        function renderTableView(predictions) {{
            const tbody = document.getElementById('tableBody');
            tbody.innerHTML = predictions.map(pred => `
                <tr>
                    <td><strong>${{pred.symbol}}</strong></td>
                    <td><span class="action ${{pred.action.toLowerCase()}}">${{pred.action}}</span></td>
                    <td>${{(pred.confidence * 100).toFixed(1)}}%</td>
                    <td>${{(pred.breakout_signal * 100).toFixed(0)}}%</td>
                    <td>${{(pred.momentum_signal * 100).toFixed(0)}}%</td>
                    <td>${{(pred.volume_signal * 100).toFixed(0)}}%</td>
                    <td>${{pred.regime}}</td>
                    <td>${{pred.regime_multiplier.toFixed(2)}}x</td>
                    <td>${{pred.reason || 'N/A'}}</td>
                </tr>
            `).join('');
        }}
        
        function filterPredictions() {{
            document.getElementById('confidenceValue').textContent = 
                document.getElementById('confidenceFilter').value + '%';
            renderPredictions();
        }}
        
        function switchView(view) {{
            currentView = view;
            document.getElementById('gridView').style.display = view === 'grid' ? 'grid' : 'none';
            document.getElementById('tableView').style.display = view === 'table' ? 'block' : 'none';
            
            document.querySelectorAll('.view-btn').forEach(btn => btn.classList.remove('active'));
            event.target.classList.add('active');
            
            renderPredictions();
        }}
        
        // Load predictions on page load
        window.addEventListener('load', renderPredictions);
    </script>
</body>
</html>
"""
    
    return html

def main():
    print("Fetching predictions from API...")
    predictions = fetch_predictions()
    
    if predictions:
        print(f"Got {len(predictions)} predictions")
        html = generate_dashboard_html(predictions)
        
        if html:
            output_file = 'dashboards/predictions_live_dashboard.html'
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(html)
            print(f"Dashboard generated: {output_file}")
            print(f"Open in browser: http://localhost:8000/dashboards/predictions_live_dashboard.html")
    else:
        print("Failed to fetch predictions")

if __name__ == "__main__":
    main()
