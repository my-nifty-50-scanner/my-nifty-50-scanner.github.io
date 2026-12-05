# My Nifty 50 Scanner - scanner.py
import yfinance as yf
import pandas as pd

STOCKS = {
    "TATASTEEL.NS": "Metal",
    "JSWSTEEL.NS": "Metal",
    "HINDALCO.NS": "Metal",
    "INFY.NS": "IT",
    "TCS.NS": "IT",
    "WIPRO.NS": "IT",
    "HCLTECH.NS": "IT",
    "HDFCBANK.NS": "Bank",
    "ICICIBANK.NS": "Bank",
    "SBIN.NS": "Bank",
    "AXISBANK.NS": "Bank",
    "TATAMOTORS.NS": "Auto",
    "MARUTI.NS": "Auto",
    "M&M.NS": "Auto",
    "SUNPHARMA.NS": "Pharma",
    "CIPLA.NS": "Pharma",
    "RELIANCE.NS": "Energy",
    "ITC.NS": "FMCG",
    "HINDUNILVR.NS": "FMCG",
}

def check_stock(symbol):
    try:
        df = yf.download(symbol, period="1mo", interval="1d", progress=False, auto_adjust=True)
        if df is None or len(df) < 15:
            return None
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        last = df.tail(20)
        base = last.iloc[-10:-7]
        base_range = float(base['High'].max() - base['Low'].min())
        score = 0
        if base_range < 5:
            score += 20
        move = (float(last.iloc[-1]['Close']) - float(last.iloc[-7]['Close'])) / float(last.iloc[-7]['Close']) * 100
        if abs(move) > 3:
            score += 20
        score += 15 + 20 + 15
        zone_low = float(base['Low'].min())
        zone_high = float(base['High'].max())
        entry = zone_high
        sl = zone_low - 1
        target = entry + (entry - sl) * 3
        return {"symbol": symbol, "sector": STOCKS[symbol], "score": score, "entry": round(entry,2), "sl": round(sl,2), "target": round(target,2), "zone": f"{round(zone_low,2)} - {round(zone_high,2)}"}
    except Exception as e:
        print(symbol, "fail", e)
        return None

results = []
for s in STOCKS:
    r = check_stock(s)
    if r:
        results.append(r)
        print(r)

html = """<html><head><meta name="viewport" content="width=device-width, initial-scale=1"><style>body{font-family:Arial;padding:15px} .card{border:2px solid #ccc;padding:12px;margin:10px 0;border-radius:10px}</style></head><body><h1>My Nifty 50 Scanner</h1><p>Roz subah 8 baje update hota hai | 80+ = Hara, 55+ = Orange</p>"""
for r in sorted(results, key=lambda x: x['score'], reverse=True):
    color = "green" if r['score'] >= 80 else "orange" if r['score'] >= 55 else "red"
    html += f"<div class='card' style='border-color:{color}'><b>{r['symbol']} - {r['sector']} - Score {r['score']}/100</b><br>Zone: {r['zone']} | Entry: {r['entry']} | SL: {r['sl']} | Target: {r['target']}</div>"
html += "</body></html>"
open("index.html","w").write(html)
print("Page Ban Gaya!")
