# 📈 FX Signal Scanner

A real-time Forex signal scanner built with Streamlit that analyzes 7 major currency pairs using technical indicators and sends alerts to Telegram.

## Features

✅ **Real-time Analysis** — Fetches 60 days of daily price data for each pair

✅ **Technical Indicators** — SMA (20/50), RSI, MACD, ATR

✅ **Smart Signals** — BUY/SELL/NEUTRAL based on trend + momentum + RSI confirmation

✅ **Risk Management** — Auto-calculated stop-loss (1.5× ATR) and take-profit (2.25× ATR)

✅ **Telegram Alerts** — Send signals directly to your Telegram chat

✅ **Mobile Optimized** — Clean UI centered for mobile viewing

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
- Telegram bot (create via [@BotFather](https://t.me/botfather))

### Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/LuvMyGucci/forex-scanner.git
   cd forex-scanner
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure Telegram credentials**
   - Edit `.streamlit/secrets.toml`
   - Get your bot token from [@BotFather](https://t.me/botfather)
   - Get your chat ID:
     1. Message your bot
     2. Visit `https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates`
     3. Find your `chat.id` in the response

   ```toml
   telegram_bot_token = "your_bot_token_here"
   telegram_chat_id = "your_chat_id_here"
   ```

5. **Run the app**
   ```bash
   streamlit run app.py
   ```

   The app will open at `http://localhost:8501`

## Usage

1. Click **"🔄 Scan Markets Now"** to analyze all 7 pairs
2. View signals and technical details for each pair
3. For BUY/SELL signals, click **"📲 Alert"** to send to Telegram
4. Expand **"📊 Strategy Breakdown"** to see the reasoning

## Signal Logic

```
Score Calculation:
  +2 : Bullish trend (price & 20-SMA > 50-SMA)
  -2 : Bearish trend (price & 20-SMA < 50-SMA)
  +1 : MACD > Signal line (bullish momentum)
  -1 : MACD < Signal line (bearish momentum)
  +1 : RSI confirms bullish (RSI > 50 & score > 0)
  -1 : RSI confirms bearish (RSI < 50 & score < 0)

Blocks:
  ⚠️  RSI ≥ 70  → BUY blocked (overbought)
  ⚠️  RSI ≤ 30  → SELL blocked (oversold)

Final Signal:
  BUY    if score ≥ +3 (and not overbought)
  SELL   if score ≤ -3 (and not oversold)
  NEUTRAL otherwise
```

## Risk Management

- **Stop Loss**: 1.5× ATR below entry price (BUY) or above (SELL)
- **Take Profit**: 2.25× ATR above entry price (BUY) or below (SELL)

## Deployment

### Streamlit Cloud (Free)

1. Push your repo to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your GitHub repo
4. Add Telegram secrets in the "Secrets" section
5. Deploy!

### Docker (Optional)

```bash
docker build -t forex-scanner .
docker run -p 8501:8501 forex-scanner
```

## Disclaimer

⚠️ **This is an educational tool.** Forex trading is risky. Always:
- Do your own research
- Never trade more than you can afford to lose
- Use proper risk management
- Backtest strategies before live trading

This tool does NOT provide financial advice.

## License

MIT License — feel free to use and modify!

## Support

Have questions? Open an issue on GitHub or check the code comments.
