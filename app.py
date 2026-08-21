import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import requests
from datetime import datetime
import warnings

warnings.simplefilter(action='ignore', category=FutureWarning)

# Page Setup (Optimized for Mobile)
st.set_page_config(page_title="FX Scanner", page_icon="📈", layout="centered")

# ==================== CONFIGURATION ====================
TELEGRAM_BOT_TOKEN = st.secrets.get("telegram_bot_token", "")
TELEGRAM_CHAT_ID = st.secrets.get("telegram_chat_id", "")

PAIRS = {
    'EURUSD=X': 'EUR/USD',
    'GBPUSD=X': 'GBP/USD',
    'JPY=X': 'USD/JPY',
    'AUDUSD=X': 'AUD/USD',
    'USDCAD=X': 'USD/CAD',
    'CHF=X': 'USD/CHF',
    'NZDUSD=X': 'NZD/USD'
}
# ========================================================

def send_telegram_alert(message):
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        st.warning("Telegram credentials not configured. Check .streamlit/secrets.toml")
        return
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {"chat_id": TELEGRAM_CHAT_ID, "text": message, "parse_mode": "Markdown"}
    try:
        response = requests.post(url, json=payload, timeout=5)
        if response.status_code != 200:
            st.error(f"Telegram error: {response.status_code} - {response.text}")
    except Exception as e:
        st.error(f"Telegram error: {e}")

def calculate_indicators(df):
    """Calculate technical indicators: SMA, RSI, MACD, ATR"""
    df = df.copy()
    
    # Simple Moving Averages
    df['SMA_20'] = df['Close'].rolling(window=20).mean()
    df['SMA_50'] = df['Close'].rolling(window=50).mean()
    
    # RSI (Relative Strength Index)
    delta = df['Close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    
    # Avoid division by zero
    rs = np.where(loss != 0, gain / loss, 0)
    df['RSI'] = 100 - (100 / (1 + rs))
    
    # MACD (Moving Average Convergence Divergence)
    exp1 = df['Close'].ewm(span=12, adjust=False).mean()
    exp2 = df['Close'].ewm(span=26, adjust=False).mean()
    df['MACD'] = exp1 - exp2
    df['Signal'] = df['MACD'].ewm(span=9, adjust=False).mean()
    
    # ATR (Average True Range)
    high_low = df['High'] - df['Low']
    high_close = (df['High'] - df['Close'].shift()).abs()
    low_close = (df['Low'] - df['Close'].shift()).abs()
    ranges = pd.concat([high_low, high_close, low_close], axis=1)
    df['ATR'] = ranges.max(axis=1).rolling(14).mean()
    
    return df.dropna()

def evaluate_signals(ticker, pair_name):
    """Analyze a forex pair and generate BUY/SELL/NEUTRAL signal"""
    try:
        stock = yf.Ticker(ticker)
        df = stock.history(period='60d', interval='1d')
        if df.empty:
            return None

        df = calculate_indicators(df)
        current = df.iloc[-1]
        
        price = float(current['Close'])
        sma20 = float(current['SMA_20'])
        sma50 = float(current['SMA_50'])
        macd = float(current['MACD'])
        signal = float(current['Signal'])
        rsi = float(current['RSI'])
        atr = float(current['ATR'])
        dp = 3 if 'JPY' in pair_name else 5

        score = 0
        reasons = []

        # Trend Analysis
        if price > sma50 and sma20 > sma50:
            score += 2
            reasons.append("✅ Uptrend: Price & 20-SMA > 50-SMA")
        elif price < sma50 and sma20 < sma50:
            score -= 2
            reasons.append("❌ Downtrend: Price & 20-SMA < 50-SMA")

        # MACD Momentum
        if macd > signal:
            score += 1
            reasons.append("✅ MACD above Signal line")
        else:
            score -= 1
            reasons.append("❌ MACD below Signal line")

        # RSI Confirmation
        buy_blocked, sell_blocked = False, False
        if rsi >= 70:
            reasons.append("⚠️ RSI overbought (BUY blocked)")
            buy_blocked = True
        elif rsi <= 30:
            reasons.append("⚠️ RSI oversold (SELL blocked)")
            sell_blocked = True
        elif rsi > 50 and score > 0:
            score += 1
            reasons.append("✅ RSI confirms bullish momentum")
        elif rsi < 50 and score < 0:
            score -= 1
            reasons.append("✅ RSI confirms bearish momentum")

        # Final Signal
        final_signal = "NEUTRAL"
        if score >= 3 and not buy_blocked:
            final_signal = "BUY"
        elif score <= -3 and not sell_blocked:
            final_signal = "SELL"

        # Risk Management: SL & TP based on ATR
        if atr > 0:
            sl = price - (atr * 1.5) if score > 0 else price + (atr * 1.5)
            tp = price + (atr * 2.25) if score > 0 else price - (atr * 2.25)
        else:
            sl = price * 0.98  # Fallback: 2% stop loss
            tp = price * 1.03  # Fallback: 3% take profit

        return {
            "pair": pair_name,
            "price": price,
            "signal": final_signal,
            "score": score,
            "rsi": rsi,
            "sl": sl,
            "tp": tp,
            "dp": dp,
            "reasons": reasons,
            "history": df
        }
    except Exception as e:
        st.error(f"Error fetching {pair_name}: {e}")
        return None

# ==================== UI DASHBOARD ====================
st.title("📈 FX Signal Scanner")
st.caption(f"Last update: {datetime.now().strftime('%Y-%m-%d %H:%M')}")

if st.button("🔄 Scan Markets Now", use_container_width=True):
    st.rerun()

results = []
with st.spinner("Analyzing Forex pairs..."):
    for ticker, pair_name in PAIRS.items():
        data = evaluate_signals(ticker, pair_name)
        if data:
            results.append(data)

# Display Results
if not results:
    st.warning("No data available. Please try again.")
else:
    for res in results:
        badge_color = "gray"
        if res["signal"] == "BUY":
            badge_color = "green"
        elif res["signal"] == "SELL":
            badge_color = "red"

        with st.container(border=True):
            col1, col2 = st.columns([2, 1])
            with col1:
                st.subheader(res["pair"])
                st.write(f"**Price:** `{res['price']:.{res['dp']}f}` | **RSI:** `{res['rsi']:.1f}`")
            with col2:
                st.markdown(f"### :{badge_color}[{res['signal']}]")
                st.caption(f"Score: {res['score']:+d}/6")

            if res["signal"] in ["BUY", "SELL"]:
                col_sl, col_tp = st.columns(2)
                with col_sl:
                    st.success(f"**SL:** `{res['sl']:.{res['dp']}f}`")
                with col_tp:
                    st.success(f"**TP:** `{res['tp']:.{res['dp']}f}`")
                    
                if st.button(f"📲 Alert ({res['pair']})", key=res['pair'], use_container_width=True):
                    msg = (
                        f"🔔 *FX SIGNAL: {res['pair']}*\n\n"
                        f"• *Action:* {res['signal']}\n"
                        f"• *Price:* `{res['price']:.{res['dp']}f}`\n"
                        f"• *SL:* `{res['sl']:.{res['dp']}f}`\n"
                        f"• *TP:* `{res['tp']:.{res['dp']}f}`\n"
                        f"• *Score:* {res['score']:+d}/6\n"
                        f"• *RSI:* {res['rsi']:.1f}"
                    )
                    send_telegram_alert(msg)
                    st.toast("📤 Telegram alert sent!")

            with st.expander("📊 Strategy Breakdown"):
                for r in res["reasons"]:
                    st.write(r)
