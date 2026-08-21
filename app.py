#!/usr/bin/env python3
import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime
import warnings

# Suppress pandas future warnings
warnings.simplefilter(action='ignore', category=FutureWarning)

# Terminal Color Codes
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    CYAN = '\033[96m'
    RESET = '\033[0m'

PAIRS = {
    'EURUSD=X': 'EUR/USD',
    'GBPUSD=X': 'GBP/USD',
    'JPY=X': 'USD/JPY',
    'AUDUSD=X': 'AUD/USD',
    'USDCAD=X': 'USD/CAD',
    'CHF=X': 'USD/CHF',
    'NZDUSD=X': 'NZD/USD'
}
TIMEFRAME = '1d'

def calculate_indicators(df):
    """Calculate technical indicators: SMA, RSI, MACD, ATR"""
    df = df.copy()
    
    # SMAs
    df['SMA_20'] = df['Close'].rolling(window=20).mean()
    df['SMA_50'] = df['Close'].rolling(window=50).mean()
    
    # RSI (14)
    delta = df['Close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    rs = gain / loss
    df['RSI'] = 100 - (100 / (1 + rs))
    
    # MACD (12, 26, 9)
    exp1 = df['Close'].ewm(span=12, adjust=False).mean()
    exp2 = df['Close'].ewm(span=26, adjust=False).mean()
    df['MACD'] = exp1 - exp2
    df['Signal'] = df['MACD'].ewm(span=9, adjust=False).mean()
    
    # ATR (14)
    high_low = df['High'] - df['Low']
    high_close = (df['High'] - df['Close'].shift()).abs()
    low_close = (df['Low'] - df['Close'].shift()).abs()
    ranges = pd.concat([high_low, high_close, low_close], axis=1)
    df['ATR'] = ranges.max(axis=1).rolling(14).mean()
    
    return df.dropna()

def analyze_pair(ticker, pair_name):
    """Analyze a forex pair and generate BUY/SELL/NEUTRAL signal"""
    try:
        stock = yf.Ticker(ticker)
        df = stock.history(period='60d', interval=TIMEFRAME)
        
        if df.empty: 
            print(f"{Colors.RED}Failed to fetch data for {pair_name}{Colors.RESET}")
            return
        
        df = calculate_indicators(df)
        current = df.iloc[-1]
        
        price = current['Close']
        sma20, sma50 = current['SMA_20'], current['SMA_50']
        macd, signal = current['MACD'], current['Signal']
        rsi, atr = current['RSI'], current['ATR']
        
        dp = 3 if 'JPY' in pair_name else 5
        
        score = 0
        reasons = []
        
        # 1. Trend Logic
        if price > sma50 and sma20 > sma50:
            score += 2
            reasons.append("✅ Uptrend: price and 20-SMA above 50-SMA")
        elif price < sma50 and sma20 < sma50:
            score -= 2
            reasons.append("❌ Downtrend: price and 20-SMA below 50-SMA")
            
        # 2. MACD Logic
        if macd > signal:
            score += 1
            reasons.append("✅ MACD above its signal line")
        else:
            score -= 1
            reasons.append("❌ MACD below its signal line")
            
        # 3. RSI Logic
        buy_blocked, sell_blocked = False, False
        if rsi >= 70:
            reasons.append(f"⚠️  RSI {rsi:.1f} at extreme (overbought)")
            reasons.append(f"⚠️  BUY blocked: RSI overbought")
            buy_blocked = True
        elif rsi <= 30:
            reasons.append(f"⚠️  RSI {rsi:.1f} at extreme (oversold)")
            reasons.append(f"⚠️  SELL blocked: RSI oversold")
            sell_blocked = True
        elif rsi > 50 and score > 0: 
            score += 1
            reasons.append(f"✅ RSI {rsi:.1f} confirms bullish momentum")
        elif rsi < 50 and score < 0: 
            score -= 1
            reasons.append(f"✅ RSI {rsi:.1f} confirms bearish momentum")

        # Generate Final Signal
        raw_signal = "NEUTRAL"
        terminal_signal = f"{Colors.YELLOW}NEUTRAL{Colors.RESET}"
        
        if score >= 3 and not buy_blocked:
            raw_signal = "BUY"
            terminal_signal = f"{Colors.GREEN}BUY{Colors.RESET}"
        elif score <= -3 and not sell_blocked:
            raw_signal = "SELL"
            terminal_signal = f"{Colors.RED}SELL{Colors.RESET}"

        sl = price - (atr * 1.5) if score > 0 else price + (atr * 1.5)
        tp = price + (atr * 2.25) if score > 0 else price - (atr * 2.25)

        # Terminal Printout
        print(f"\n{'='*60}")
        print(f"{Colors.CYAN}{pair_name}{Colors.RESET}")
        print(f"{'='*60}")
        print(f"  Data through {datetime.now().strftime('%Y-%m-%d %H:%M')} | {len(df)} bars loaded")
        print(f"  Price {price:.{dp}f} | RSI {rsi:.1f} | 20-SMA {sma20:.{dp}f} | 50-SMA {sma50:.{dp}f}")
        print(f"  MACD {macd:.5f} vs signal {signal:.5f} | ATR(14) {atr:.5f}")
        print(f"\n  SIGNAL: {terminal_signal}  (score {score:+d} of a possible +/-6)")
        
        for r in reasons:
            print(f"    - {r}")
            
        if raw_signal != "NEUTRAL":
            print(f"\n  {Colors.CYAN}TRADE IDEA:{Colors.RESET}")
            print(f"  Stop Loss: {sl:.{dp}f}  |  Take Profit: {tp:.{dp}f} (Risk/Reward 1:1.5)")
    
    except Exception as e:
        print(f"{Colors.RED}Error analyzing {pair_name}: {e}{Colors.RESET}")

def main():
    """Main function to scan all forex pairs"""
    print(f"\n{Colors.CYAN}🔍 FX SIGNAL SCANNER - {datetime.now().strftime('%Y-%m-%d %H:%M')}{Colors.RESET}")
    print(f"{Colors.CYAN}Analyzing 7 major forex pairs...{Colors.RESET}")
    
    for ticker, pair_name in PAIRS.items():
        analyze_pair(ticker, pair_name)
    
    print(f"\n{Colors.YELLOW}⚠️  Signals are analysis, not advice. Test on a demo account first.{Colors.RESET}\n")

if __name__ == "__main__":
    main()
