# 🔍 FX Signal Scanner

A command-line Forex signal scanner that analyzes 7 major currency pairs using technical analysis and displays real-time BUY/SELL/NEUTRAL signals.

## Features

✅ **Real-time Analysis** — Fetches 60 days of daily price data

✅ **Technical Indicators** — SMA (20/50), RSI, MACD, ATR

✅ **Smart Signals** — BUY/SELL/NEUTRAL based on trend + momentum + RSI

✅ **Risk Management** — Auto-calculated stop-loss (1.5× ATR) and take-profit (2.25× ATR)

✅ **CLI Output** — Clean, color-coded terminal output

✅ **No Dependencies** — Works with yfinance, pandas, numpy only

## Supported Pairs

- EUR/USD
- GBP/USD
- USD/JPY
- AUD/USD
- USD/CAD
- USD/CHF
- NZD/USD

## Installation

### Prerequisites
- Python 3.8+
- pip

### Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/LuvMyGucci/forex-scanner.git
   cd forex-scanner
   ```

2. **Create a virtual environment (optional but recommended)**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the scanner**
   ```bash
   python app.py
   ```

## Usage

Simply run:
```bash
python app.py
```

The scanner will:
1. Fetch 60 days of daily price data for each pair
2. Calculate technical indicators
3. Generate signals and print formatted output

**Sample Output:**
```
============================================================
EUR/USD
============================================================
  Data through 2026-08-21 10:15 | 60 bars loaded
  Price 1.08234 | RSI 65.3 | 20-SMA 1.08120 | 50-SMA 1.07950
  MACD 0.00125 vs signal 0.00118 | ATR(14) 0.00245

  SIGNAL: BUY  (score +3 of a possible +/-6)
    - ✅ Uptrend: price and 20-SMA above 50-SMA
    - ✅ MACD above its signal line
    - ✅ RSI 65.3 confirms bullish momentum

  TRADE IDEA:
  Stop Loss: 1.07989  |  Take Profit: 1.08439 (Risk/Reward 1:1.5)
```

## Signal Logic

### Scoring System (Max ±6)

```
+2 points  : Bullish trend (price & 20-SMA > 50-SMA)
-2 points  : Bearish trend (price & 20-SMA < 50-SMA)
+1 point   : MACD > Signal line (bullish momentum)
-1 point   : MACD < Signal line (bearish momentum)
+1 point   : RSI confirms bullish (RSI > 50 & score > 0)
-1 point   : RSI confirms bearish (RSI < 50 & score < 0)
```

### Blocks

```
⚠️  RSI ≥ 70  → BUY blocked (overbought)
⚠️  RSI ≤ 30  → SELL blocked (oversold)
```

### Final Signal

```
BUY    if score ≥ +3 (and not overbought)
SELL   if score ≤ -3 (and not oversold)
NEUTRAL otherwise
```

## Risk Management

- **Stop Loss**: 1.5× ATR below entry (BUY) or above (SELL)
- **Take Profit**: 2.25× ATR above entry (BUY) or below (SELL)
- **Risk/Reward Ratio**: 1:1.5

## Technical Indicators

### SMA (Simple Moving Average)
- 20-period: Short-term trend
- 50-period: Medium-term trend

### RSI (Relative Strength Index)
- Period: 14
- Overbought: ≥ 70
- Oversold: ≤ 30

### MACD (Moving Average Convergence Divergence)
- Fast (12), Slow (26), Signal (9)
- Crossover confirmation of momentum

### ATR (Average True Range)
- Period: 14
- Used for stop-loss and take-profit calculation

## Important Disclaimer

⚠️ **This tool is for educational purposes only.**

Forex trading involves substantial risk. Always:
- Do your own research
- Never trade more than you can afford to lose
- Use proper risk management
- Backtest strategies before live trading
- Paper trade on a demo account first
- Consult a financial advisor if needed

**This tool does NOT provide financial advice.**

## Customization

Edit `PAIRS` dict in `app.py` to add more currency pairs:

```python
PAIRS = {
    'EURUSD=X': 'EUR/USD',
    'GBPUSD=X': 'GBP/USD',
    # Add more pairs here
}
```

## Troubleshooting

**"Failed to fetch data"**
- yfinance may have rate limits; wait a few minutes before retrying
- Check your internet connection

**"ModuleNotFoundError"**
- Ensure you've installed requirements: `pip install -r requirements.txt`

**Colors not showing in output**
- On Windows, the ANSI color codes might not display; the functionality is unchanged

## License

MIT License — feel free to use and modify!

## Support

Have questions? Open an issue on GitHub or check the code comments.
