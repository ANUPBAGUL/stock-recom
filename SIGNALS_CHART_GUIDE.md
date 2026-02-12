# Stock Signals Chart Dashboard - Quick Guide

## What's New

A new chart-based dashboard that visualizes stock signals and allows you to click on any stock to see detailed information.

## Access the Dashboard

```
http://localhost:8000/dashboards/signals_chart_dashboard.html
```

## Features

### 1. Confidence Levels Chart
- Bar chart showing confidence percentage for each stock
- Color-coded by action (Green=BUY, Red=SELL, Yellow=HOLD)
- Easy to compare confidence across all stocks

### 2. Signal Strengths Chart
- Radar chart showing Breakout, Momentum, and Volume signals
- Each stock is a different colored line
- Visualize signal composition for each stock

### 3. Stock Cards Grid
- All 10 Nifty 50 stocks displayed as clickable cards
- Shows symbol, action, and confidence percentage
- Click any card to see full details

### 4. Details Modal
When you click on a stock, a modal opens showing:
- **Confidence Level**: Visual bar + percentage
- **Signal Strengths**: Breakout, Momentum, Volume percentages
- **Market Analysis**: Regime and multiplier
- **Prediction Reason**: Text explanation
- **Detailed Breakdown**: RSI, MACD, ADX, Volume Spike
- **Timestamp**: When prediction was made

## How to Use

### Step 1: Open Dashboard
```
http://localhost:8000/dashboards/signals_chart_dashboard.html
```

### Step 2: View Charts
- See confidence levels in bar chart
- See signal strengths in radar chart
- Compare stocks visually

### Step 3: Click on Stock
- Click any stock card in the grid
- Modal opens with full details
- Close modal by clicking X or outside

### Step 4: Analyze Details
- Review confidence level
- Check individual signals
- Read prediction reason
- See technical indicators

## Charts Explained

### Confidence Chart
- **X-axis**: Stock symbols
- **Y-axis**: Confidence percentage (0-100%)
- **Colors**: Green (BUY), Red (SELL), Yellow (HOLD)
- **Use**: Compare confidence across stocks

### Signals Chart
- **Type**: Radar/Spider chart
- **Axes**: Breakout, Momentum, Volume
- **Lines**: Each stock is a different color
- **Use**: See signal composition for each stock

## Stock Cards

Each card shows:
- **Symbol**: Stock name (e.g., RELIANCE)
- **Action**: BUY/SELL/HOLD badge
- **Confidence**: Percentage value

Click any card to see full details.

## Modal Details

### Confidence Section
- Visual progress bar
- Percentage value
- Interpretation: 0-35% (SELL), 35-65% (HOLD), 65-100% (BUY)

### Signal Strengths
- Breakout signal (0-100%)
- Momentum signal (0-100%)
- Volume signal (0-100%)

### Market Analysis
- Market regime (UPTREND/DOWNTREND/SIDEWAYS)
- Regime multiplier (0.8-1.25)

### Prediction Reason
- Text explanation of why this prediction was made

### Detailed Breakdown
- Breakout touches: Number of support/resistance touches
- RSI: Relative Strength Index (0-100)
- MACD: Moving Average Convergence Divergence (bullish/bearish/neutral)
- ADX: Average Directional Index (0-100)
- Volume Spike: Ratio of current to average volume

## Nifty 50 Stocks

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

## Color Coding

### Actions
- 🟢 **BUY**: Green (#d4edda)
- 🔴 **SELL**: Red (#f8d7da)
- 🟡 **HOLD**: Yellow (#fff3cd)

### Charts
- Confidence chart: Color-coded by action
- Signals chart: Each stock has unique color

## Responsive Design

- Works on desktop, tablet, mobile
- Charts adapt to screen size
- Touch-friendly on mobile
- Readable on all devices

## Tips

1. **Compare Confidence**: Use bar chart to quickly compare confidence levels
2. **Analyze Signals**: Use radar chart to see signal composition
3. **Deep Dive**: Click cards to see detailed information
4. **Mobile**: Swipe to close modal on mobile devices

## Sample Data

All 10 stocks have sample predictions with:
- Confidence levels (0.48-0.81)
- Signal strengths (0.42-0.88)
- Market regimes (UPTREND/DOWNTREND/SIDEWAYS)
- Detailed breakdowns

## Browser Support

✅ Chrome
✅ Firefox
✅ Safari
✅ Edge
✅ Mobile browsers

## Files

- `dashboards/signals_chart_dashboard.html` - Main dashboard
- Uses Chart.js for visualizations
- No server required (uses sample data)

## Next Steps

1. Open dashboard
2. Explore charts
3. Click stocks for details
4. Compare predictions
5. Use data for trading decisions

---

**Open now**: `http://localhost:8000/dashboards/signals_chart_dashboard.html`
