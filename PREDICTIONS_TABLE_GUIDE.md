# Predictions Table Dashboard - Quick Guide

## Dashboard Created

**File**: `dashboards/predictions_table.html` (21 KB)
**URL**: `http://localhost:8000/dashboards/predictions_table.html`

## Features

### Table View
- All 10 Nifty 50 stocks in tabular format
- Columns: Symbol, Action, Confidence, Breakout, Momentum, Volume, Regime, Multiplier
- Clickable rows - click any stock to see details

### Statistics Panel
- Total predictions
- Buy signals count
- Sell signals count
- Hold signals count
- Average confidence

### Details Modal
When you click on a stock row, you see:
- Stock symbol and action
- Confidence level with visual bar
- Signal strengths (Breakout, Momentum, Volume)
- Market regime and multiplier
- Technical indicators (RSI, MACD, ADX, Volume Spike)
- Prediction reason

## How to Use

### Step 1: Open Dashboard
```
http://localhost:8000/dashboards/predictions_table.html
```

### Step 2: View Table
- See all 10 stocks in table format
- View statistics at top
- Hover over rows to highlight

### Step 3: Click on Stock
- Click any row in the table
- Modal opens with full details
- Close by clicking X or outside

### Step 4: Analyze Details
- Review confidence level
- Check signal strengths
- See technical indicators
- Read prediction reason

## Table Columns

| Column | Description |
|--------|-------------|
| Symbol | Stock name (e.g., RELIANCE) |
| Action | BUY/SELL/HOLD prediction |
| Confidence | Confidence percentage (0-100%) |
| Breakout | Breakout signal strength (0-100%) |
| Momentum | Momentum signal strength (0-100%) |
| Volume | Volume signal strength (0-100%) |
| Regime | Market regime (UPTREND/DOWNTREND/SIDEWAYS) |
| Multiplier | Regime multiplier (0.8-1.25) |

## Modal Information

### Confidence Level
- Visual progress bar
- Percentage value

### Signal Strengths
- Breakout signal
- Momentum signal
- Volume signal

### Market Analysis
- Market regime
- Regime multiplier

### Technical Indicators
- RSI: Relative Strength Index
- MACD: Moving Average Convergence Divergence
- ADX: Average Directional Index
- Volume Spike: Volume ratio

### Prediction Reason
- Text explanation of the prediction

## Statistics

### Header Statistics
- **Total**: Number of predictions
- **Buy**: Count of BUY signals
- **Sell**: Count of SELL signals
- **Hold**: Count of HOLD signals
- **Avg Confidence**: Average confidence across all stocks

## Color Coding

### Actions
- 🟢 **BUY**: Green background
- 🔴 **SELL**: Red background
- 🟡 **HOLD**: Yellow background

### Confidence Bar
- Purple to violet gradient
- Width represents confidence percentage

## Stocks Covered

1. RELIANCE
2. TCS
3. INFY
4. WIPRO
5. HDFC
6. ICICIBANK
7. SBIN
8. MARUTI
9. BAJAJFINSV
10. LT

## Sample Data

All 10 stocks have sample predictions:
- Confidence: 48% - 81%
- Signals: 42% - 88%
- Regimes: UPTREND, DOWNTREND, SIDEWAYS
- Full technical indicators included

## Responsive Design

✅ Desktop: Full table view
✅ Tablet: Optimized layout
✅ Mobile: Scrollable table
✅ All browsers: Full support

## Browser Support

✅ Chrome
✅ Firefox
✅ Safari
✅ Edge
✅ Mobile browsers

## Quick Access

```
http://localhost:8000/dashboards/predictions_table.html
```

## Features Summary

✅ Table view with all stocks
✅ Clickable rows
✅ Statistics panel
✅ Details modal
✅ Color-coded actions
✅ Technical indicators
✅ Responsive design
✅ Sample data included
✅ Ready to use immediately

## Next Steps

1. Open dashboard
2. View table with all stocks
3. Click any stock for details
4. Analyze predictions
5. Use for trading decisions

---

**Open now**: `http://localhost:8000/dashboards/predictions_table.html`
