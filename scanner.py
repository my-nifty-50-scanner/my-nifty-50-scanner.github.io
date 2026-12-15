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
        if df is None or len(df) < 30:
            return None
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        df["RSI"] = calc_rsi(df["Close"])
        last_close = float(df["Close"].iloc[-1])
        rsi = float(df["RSI"].iloc[-1])
        base = df.iloc[-20:]
        zone_low = float(base["Low"].min())
        zone_high = float(base["High"].max())
        score = 50
        if 55 <= rsi <= 65:
            score += 18
        elif 65 < rsi <= 70:
            score += 10
        elif 45 <= rsi < 55:
            score += 5
        elif rsi < 30:
            score -= 10
        elif rsi > 70:
            score -= 5
        ret5 = (last_close - float(df["Close"].iloc[-6])) / float(df["Close"].iloc[-6]) * 100 if len(df) > 6 else 0
        if ret5 > 2:
            score += 15
        elif ret5 > 0:
            score += 8
        elif ret5 > -2:
            score += 0
        else:
            score -= 12
        dist = abs(last_close - zone_high) / zone_high * 100
        if dist < 1:
            score += 12
        elif dist < 2:
            score += 6
        else:
            score -= 5
        avg20 = float(df["Close"].iloc[-20:].mean())
        if last_close > avg20:
            score += 10
        else:
            score -= 8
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
        return {"ticker": ticker.replace(".NS", ""), "price": round(last_close, 2), "rsi": round(rsi, 1), "score": score, "signal": signal, "color": color, "entry": entry, "sl": sl, "target": target}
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
    rows += f"<tr><td>{r['ticker']}</td><td>{r['price']}</td><td>{r['rsi']}</td><td style='color:{r['color']};font-weight:bold'>{r['score']}/100</td><td>{r['signal']}</td><td>{r['entry']}</td><td>{r['sl']}</td><td>{r['target']}</td></tr>"
html = f"""<!DOCTYPE html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width, initial-scale=1'><title>My Nifty 50 Scanner</title><style>body{{font-family:Arial;padding:15px}}table{{width:100%;border-collapse:collapse}}th,td{{border:1px solid #ddd;padding:8px;text-align:center}}th{{background:#111;color:#fff}}</style></head><body><h2>My Nifty 50 Scanner</h2><p>Last Updated: {today} | Top Score = Best Setup (Sorted High to Low)</p><table><tr><th>Stock</th><th>Price</th><th>RSI</th><th>Score</th><th>Signal</th><th>Entry</th><th>SL</th><th>Target</th></tr>{rows}</table></body></html>"""
open("index.html", "w").write(html)
print(f"Done - {len(results)} stocks")
