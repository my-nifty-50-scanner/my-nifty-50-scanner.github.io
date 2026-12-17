import yfinance as yf
import pandas as pd
from datetime import datetime

TICKERS = ["RELIANCE.NS","TCS.NS","INFY.NS","HDFCBANK.NS","ICICIBANK.NS","HINDUNILVR.NS","ITC.NS","SBIN.NS","BHARTIARTL.NS","KOTAKBANK.NS","LT.NS","AXISBANK.NS","ASIANPAINT.NS","MARUTI.NS","TITAN.NS","SUNPHARMA.NS","ULTRACEMCO.NS","WIPRO.NS","HCLTECH.NS","TECHM.NS","POWERGRID.NS","NTPC.NS","TATAMOTORS.NS","TATASTEEL.NS","JSWSTEEL.NS","HINDALCO.NS","COALINDIA.NS","ONGC.NS","BPCL.NS","ADANIPORTS.NS","ADANIENT.NS","BAJFINANCE.NS","BAJAJFINSV.NS","HEROMOTOCO.NS","EICHERMOT.NS","BRITANNIA.NS","NESTLEIND.NS","DRREDDY.NS","CIPLA.NS","DIVISLAB.NS","APOLLOHOSP.NS","GRASIM.NS","SHRIRAMFIN.NS","TATACONSUM.NS","HDFCLIFE.NS","SBILIFE.NS","ICICIPRULI.NS","TRENT.NS","BEL.NS","LTIM.NS"]

def calc_rsi(series, period=14):
    delta = series.diff()
    gain = delta.where(delta > 0, 0).rolling(period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(period).mean()
    rs = gain / loss.replace(0, 0.001)
    return 100 - (100 / (1 + rs))

def analyze(ticker):
    try:
        df = yf.download(ticker, period="3mo", interval="1d", progress=False, auto_adjust=True)
        if df is None or len(df) < 50:
            return None
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        df["RSI"] = calc_rsi(df["Close"])
        last = df.iloc[-1]
        prev = df.iloc[-2]
        prev2 = df.iloc[-3]
        last_close = float(last["Close"])
        rsi = float(last["RSI"])
        base = df.iloc[-20:]
        zone_low = float(base["Low"].min())
        zone_high = float(base["High"].max())
        sma20 = float(df["Close"].iloc[-20:].mean())
        sma50 = float(df["Close"].iloc[-50:].mean())
        avg_vol = float(df["Volume"].iloc[-20:-1].mean())
        last_vol = float(last["Volume"])
        score = 40
        patterns = []
        # --- DATA PART (40 points base) ---
        if 55 <= rsi <= 65:
            score += 10
        elif 65 < rsi <= 70:
            score += 5
        elif rsi < 30:
            score -= 5
        elif rsi > 72:
            score -= 5
        # --- CHART PART ---
        # 1. Breakout Check
        if last_close > zone_high:
            score += 15
            patterns.append("Breakout")
        elif last_close > zone_high * 0.99:
            score += 8
            patterns.append("Near Breakout")
        else:
            score -= 5
        # 2. Candle Pattern - Bullish Engulfing / Hammer
        body = abs(float(last["Close"]) - float(last["Open"]))
        prev_body = abs(float(prev["Close"]) - float(prev["Open"]))
        is_bullish = float(last["Close"]) > float(last["Open"])
        is_prev_bearish = float(prev["Close"]) < float(prev["Open"])
        if is_bullish and is_prev_bearish and float(last["Open"]) <= float(prev["Close"]) and float(last["Close"]) >= float(prev["Open"]):
            score += 12
            patterns.append("Bullish Engulfing")
        lower_wick = min(float(last["Open"]), float(last["Close"])) - float(last["Low"])
        if is_bullish and lower_wick > body * 2:
            score += 10
            patterns.append("Hammer")
        # 3. Trend - Higher High Higher Low
        if float(last["High"]) > float(prev["High"]) and float(last["Low"]) > float(prev["Low"]) and float(prev["Low"]) > float(prev2["Low"]):
            score += 10
            patterns.append("Uptrend HH-HL")
        elif float(last["Low"]) < float(prev["Low"]):
            score -= 8
            patterns.append("Downtrend")
        # 4. Price vs SMA - Chart ke upar hai?
        if last_close > sma20 and last_close > sma50:
            score += 10
            patterns.append("Above SMA20+50")
        elif last_close < sma20 and last_close < sma50:
            score -= 10
            patterns.append("Below SMA")
        # 5. Volume Spike - Smart Money?
        if last_vol > avg_vol * 1.5:
            score += 8
            patterns.append("Volume Spike")
        score = max(0, min(100, int(score)))
        entry = round(zone_high, 2)
        sl = round(zone_low, 2)
        target = round(entry + (entry - sl) * 2, 2)
        if score >= 80:
            signal = "STRONG BUY"
            color = "green"
        elif score >= 60:
            signal = "WATCH"
            color = "orange"
        else:
            signal = "AVOID"
            color = "red"
        pattern_text = ", ".join(patterns) if patterns else "No Pattern"
        return {"ticker": ticker.replace(".NS", ""), "price": round(last_close, 2), "rsi": round(rsi, 1), "score": score, "signal": signal, "color": color, "entry": entry, "sl": sl, "target": target, "pattern": pattern_text}
    except Exception as e:
        print(f"Error {ticker}: {e}")
        return None

results = []
for t in TICKERS:
    r = analyze(t)
    if r:
        results.append(r)
results = sorted(results, key=lambda x: x["score"], reverse=True)
today = datetime.now().strftime("%d %b %Y, %I:%M %p")
rows = ""
for r in results:
    rows += f"<tr><td>{r['ticker']}</td><td>{r['price']}</td><td>{r['rsi']}</td><td style='color:{r['color']};font-weight:bold'>{r['score']}/100</td><td>{r['signal']}</td><td>{r['pattern']}</td><td>{r['entry']}</td><td>{r['sl']}</td><td>{r['target']}</td></tr>"
html = f"""<!DOCTYPE html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width, initial-scale=1'><title>My Nifty 50 Scanner</title><style>body{{font-family:Arial;padding:15px}}table{{width:100%;border-collapse:collapse}}th,td{{border:1px solid #ddd;padding:8px;text-align:center;font-size:13px}}th{{background:#111;color:#fff}}</style></head><body><h2>My Nifty 50 Scanner - Data + Chart Pattern</h2><p>Last Updated: {today} | Score = Data + Chart Pattern (Breakout, Candle, Trend, Volume)</p><table><tr><th>Stock</th><th>Price</th><th>RSI</th><th>Score</th><th>Signal</th><th>Chart Pattern</th><th>Entry</th><th>SL</th><th>Target</th></tr>{rows}</table></body></html>"""
open("index.html", "w").write(html)
print(f"Done - {len(results)} stocks")
