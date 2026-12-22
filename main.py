from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
import httpx
import math

app = FastAPI(title="Crypto Scalper AI")
app.mount("/static", StaticFiles(directory="static"), name="static")

BASE = "https://fapi.binance.com"

@app.get("/")
def home():
    return FileResponse("static/index.html")

@app.get("/api/market")
async def market(symbol: str = Query("BTCUSDT"), interval: str = Query("5m"), limit: int = Query(200, ge=60, le=500)):
    allowed_symbols = {"BTCUSDT", "ETHUSDT", "SOLUSDT"}
    allowed_intervals = {"1m", "3m", "5m", "15m"}
    if symbol not in allowed_symbols or interval not in allowed_intervals:
        raise HTTPException(400, "Par o intervalo no permitido")
    try:
        async with httpx.AsyncClient(timeout=12) as client:
            r = await client.get(f"{BASE}/fapi/v1/klines", params={"symbol": symbol, "interval": interval, "limit": limit})
            r.raise_for_status()
            raw = r.json()
            p = await client.get(f"{BASE}/fapi/v1/ticker/price", params={"symbol": symbol})
            p.raise_for_status()
            price = float(p.json()["price"])
    except Exception as e:
        raise HTTPException(502, f"No se pudo obtener información de Binance: {str(e)}")

    candles = []
    closes, highs, lows, volumes = [], [], [], []
    for k in raw:
        candles.append({"time": int(k[0] / 1000), "open": float(k[1]), "high": float(k[2]), "low": float(k[3]), "close": float(k[4]), "volume": float(k[5])})
        closes.append(float(k[4])); highs.append(float(k[2])); lows.append(float(k[3])); volumes.append(float(k[5]))

    def ema(values, period):
        out, alpha = [], 2 / (period + 1)
        for i, v in enumerate(values):
            out.append(v if i == 0 else alpha * v + (1-alpha) * out[-1])
        return out

    def rsi(values, period=14):
        if len(values) <= period: return 50.0
        gains, losses = [], []
        for i in range(1, len(values)):
            d = values[i] - values[i-1]
            gains.append(max(d, 0)); losses.append(max(-d, 0))
        avg_g = sum(gains[:period]) / period
        avg_l = sum(losses[:period]) / period
        for i in range(period, len(gains)):
            avg_g = (avg_g*(period-1)+gains[i])/period
            avg_l = (avg_l*(period-1)+losses[i])/period
        if avg_l == 0: return 100.0
        return 100 - 100/(1 + avg_g/avg_l)

    e9, e20, e50 = ema(closes,9), ema(closes,20), ema(closes,50)
    macd_line = [a-b for a,b in zip(ema(closes,12), ema(closes,26))]
    signal_line = ema(macd_line,9)
    last_rsi = rsi(closes)
    last_macd, last_signal = macd_line[-1], signal_line[-1]
    bullish = e9[-1] > e20[-1] > e50[-1] and last_macd > last_signal and last_rsi > 50
    bearish = e9[-1] < e20[-1] < e50[-1] and last_macd < last_signal and last_rsi < 50
    signal = "COMPRA" if bullish else ("VENTA" if bearish else "ESPERAR")
    score = 0
    score += 1 if e9[-1] > e20[-1] else -1
    score += 1 if e20[-1] > e50[-1] else -1
    score += 1 if last_macd > last_signal else -1
    score += 1 if last_rsi > 50 else -1
    recent_range = max(highs[-14:]) - min(lows[-14:])
    atr_est = recent_range / 14 if recent_range else price * 0.005
    return {
        "symbol": symbol, "interval": interval, "price": price, "candles": candles,
        "indicators": {"ema9": e9[-1], "ema20": e20[-1], "ema50": e50[-1], "rsi": last_rsi, "macd": last_macd, "macdSignal": last_signal, "volume": volumes[-1]},
        "signal": signal, "score": score,
        "risk": {"stopLong": price - 1.5*atr_est, "targetLong": price + 2*atr_est, "stopShort": price + 1.5*atr_est, "targetShort": price - 2*atr_est}
    }

@app.get("/health")
def health():
    return {"status": "ok"}
