import requests
import json
import os
import time
from datetime import datetime

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
os.makedirs(DATA_DIR, exist_ok=True)

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

WATCHLIST = {
    "indices": ["^FCHI", "^DJI", "^IXIC", "^GDAXI"],
    "actions": ["AAPL", "MSFT", "NVDA", "TSLA", "AMZN"],
    "etf":     ["SPY", "QQQ", "IWDA.AS", "CW8.PA"],
    "crypto":  [
        "BTC-USD", "ETH-USD", "ETC-USD", "SOL-USD", "XRP-USD",
        "ADA-USD", "DOGE-USD", "AVAX-USD", "DOT-USD", "LINK-USD",
        "LTC-USD", "BCH-USD", "ATOM-USD", "UNI-USD", "MATIC-USD",
        "XLM-USD", "ALGO-USD", "TRX-USD", "AAVE-USD", "ETC-USD",
    ],
}

INDICES_NAMES = {
    "^FCHI":  "CAC 40",
    "^DJI":   "Dow Jones",
    "^IXIC":  "NASDAQ",
    "^GDAXI": "DAX",
}

CRYPTO_INFO = {
    "BTC-USD":   {"name": "Bitcoin",          "symbol": "BTC"},
    "ETH-USD":   {"name": "Ethereum",         "symbol": "ETH"},
    "ETC-USD":   {"name": "Ethereum Classic", "symbol": "ETC"},
    "SOL-USD":   {"name": "Solana",           "symbol": "SOL"},
    "XRP-USD":   {"name": "XRP",              "symbol": "XRP"},
    "ADA-USD":   {"name": "Cardano",          "symbol": "ADA"},
    "DOGE-USD":  {"name": "Dogecoin",         "symbol": "DOGE"},
    "AVAX-USD":  {"name": "Avalanche",        "symbol": "AVAX"},
    "DOT-USD":   {"name": "Polkadot",         "symbol": "DOT"},
    "LINK-USD":  {"name": "Chainlink",        "symbol": "LINK"},
    "LTC-USD":   {"name": "Litecoin",         "symbol": "LTC"},
    "BCH-USD":   {"name": "Bitcoin Cash",     "symbol": "BCH"},
    "ATOM-USD":  {"name": "Cosmos",           "symbol": "ATOM"},
    "UNI-USD":   {"name": "Uniswap",          "symbol": "UNI"},
    "MATIC-USD": {"name": "Polygon",          "symbol": "MATIC"},
    "XLM-USD":   {"name": "Stellar",          "symbol": "XLM"},
    "ALGO-USD":  {"name": "Algorand",         "symbol": "ALGO"},
    "TRX-USD":   {"name": "Tron",             "symbol": "TRX"},
    "AAVE-USD":  {"name": "Aave",             "symbol": "AAVE"},
    "COMP-USD":  {"name": "Compound",         "symbol": "COMP"},
}

MACRO_TICKERS = [
    {"ticker": "^TNX",    "name": "Taux US 10 ans",  "unit": "%"},
    {"ticker": "^FVX",    "name": "Taux US 5 ans",   "unit": "%"},
    {"ticker": "^VIX",    "name": "VIX (peur)",      "unit": "pts"},
    {"ticker": "EURUSD=X","name": "EUR/USD",          "unit": ""},
    {"ticker": "GC=F",    "name": "Or",               "unit": "USD/oz"},
    {"ticker": "CL=F",    "name": "Petrole WTI",      "unit": "USD/b"},
    {"ticker": "BZ=F",    "name": "Petrole Brent",    "unit": "USD/b"},
    {"ticker": "DX-Y.NYB","name": "Dollar Index",     "unit": "pts"},
]

def fetch_ticker(ticker: str, range_: str = "max", interval: str = "1d") -> dict:
    url = f"https://query2.finance.yahoo.com/v8/finance/chart/{ticker}"
    params = {"interval": interval, "range": range_}
    r = requests.get(url, headers=HEADERS, params=params, timeout=10)
    r.raise_for_status()
    data = r.json()
    result = data["chart"]["result"][0]
    meta      = result["meta"]
    raw_ts    = result.get("timestamp", [])
    quote     = result.get("indicators", {}).get("quote", [{}])[0]
    raw_open   = quote.get("open",   [])
    raw_high   = quote.get("high",   [])
    raw_low    = quote.get("low",    [])
    raw_close  = quote.get("close",  [])
    raw_volume = quote.get("volume", [])

    # Garder uniquement les points valides (close non null)
    pairs = [(ts, c) for ts, c in zip(raw_ts, raw_close) if c is not None]
    timestamps = [p[0] for p in pairs]
    closes     = [round(p[1], 4) for p in pairs]

    # OHLCV extrait du même appel (peut être sparse pour range=max)
    ohlcv = []
    for ts, o, h, l, c, v in zip(raw_ts, raw_open, raw_high, raw_low, raw_close, raw_volume):
        if None not in (o, h, l, c):
            ohlcv.append({
                "t": ts,
                "o": round(o, 4),
                "h": round(h, 4),
                "l": round(l, 4),
                "c": round(c, 4),
                "v": int(v) if v is not None else 0,
            })

    price = meta.get("regularMarketPrice", 0)
    prev  = closes[-2] if len(closes) >= 2 else price
    change_pct = ((price - prev) / prev * 100) if prev else 0

    return {
        "price":      round(price, 4),
        "change_pct": round(change_pct, 2),
        "currency":   meta.get("currency", ""),
        "history":    closes,
        "timestamps": timestamps,
        "ohlcv_60":   ohlcv[-60:],
    }

BINANCE_SYMBOL_MAP = {
    "BTC-USD":   "BTCUSDT",
    "ETH-USD":   "ETHUSDT",
    "ETC-USD":   "ETCUSDT",
    "SOL-USD":   "SOLUSDT",
    "XRP-USD":   "XRPUSDT",
    "ADA-USD":   "ADAUSDT",
    "DOGE-USD":  "DOGEUSDT",
    "AVAX-USD":  "AVAXUSDT",
    "DOT-USD":   "DOTUSDT",
    "LINK-USD":  "LINKUSDT",
    "LTC-USD":   "LTCUSDT",
    "BCH-USD":   "BCHUSDT",
    "ATOM-USD":  "ATOMUSDT",
    "UNI-USD":   "UNIUSDT",
    "MATIC-USD": "MATICUSDT",
    "XLM-USD":   "XLMUSDT",
    "ALGO-USD":  "ALGOUSDT",
    "TRX-USD":   "TRXUSDT",
    "AAVE-USD":  "AAVEUSDT",
}

def fetch_ohlcv_binance(ticker: str) -> list:
    """Candles journaliers Binance (60 derniers jours) pour les cryptos."""
    symbol = BINANCE_SYMBOL_MAP.get(ticker)
    if not symbol:
        return []
    url = "https://api.binance.com/api/v3/klines"
    params = {"symbol": symbol, "interval": "1d", "limit": 60}
    try:
        r = requests.get(url, headers=HEADERS, params=params, timeout=10)
        r.raise_for_status()
        rows = []
        for candle in r.json():
            # candle: [openTime, open, high, low, close, volume, ...]
            ts = int(candle[0]) // 1000  # ms → s
            o, h, l, c, v = float(candle[1]), float(candle[2]), float(candle[3]), float(candle[4]), float(candle[5])
            rows.append({
                "t": ts,
                "o": round(o, 4),
                "h": round(h, 4),
                "l": round(l, 4),
                "c": round(c, 4),
                "v": int(v),
            })
        return rows
    except Exception as e:
        print(f"    Binance ERREUR ({symbol}): {e}")
        return []

def fetch_ohlcv(ticker: str) -> list:
    """Candles journaliers récents — Binance pour les cryptos, Yahoo Finance sinon."""
    if ticker in BINANCE_SYMBOL_MAP:
        return fetch_ohlcv_binance(ticker)
    url = f"https://query2.finance.yahoo.com/v8/finance/chart/{ticker}"
    params = {"interval": "1d", "range": "3mo"}
    try:
        r = requests.get(url, headers=HEADERS, params=params, timeout=10)
        r.raise_for_status()
        result = r.json()["chart"]["result"][0]
        raw_ts = result.get("timestamp", [])
        q      = result.get("indicators", {}).get("quote", [{}])[0]
        rows   = []
        for ts, o, h, l, c, v in zip(
            raw_ts,
            q.get("open",   []), q.get("high",   []),
            q.get("low",    []), q.get("close",  []),
            q.get("volume", [])
        ):
            if None not in (o, h, l, c):
                rows.append({
                    "t": ts, "o": round(o, 4), "h": round(h, 4),
                    "l": round(l, 4), "c": round(c, 4),
                    "v": int(v) if v is not None else 0,
                })
        return rows[-60:]
    except Exception:
        return []


def main():
    results = {"generated_at": datetime.now().isoformat(), "data": {}}

    # --- Marches ---
    for category, tickers in WATCHLIST.items():
        results["data"][category] = []
        for ticker in tickers:
            try:
                q = fetch_ticker(ticker)
                entry = {"ticker": ticker, **q, "updated": datetime.now().isoformat()}
                if ticker in INDICES_NAMES:
                    entry["name"] = INDICES_NAMES[ticker]
                if ticker in CRYPTO_INFO:
                    entry["name"]   = CRYPTO_INFO[ticker]["name"]
                    entry["symbol"] = CRYPTO_INFO[ticker]["symbol"]
                entry["ohlcv_60"] = fetch_ohlcv(ticker)
                results["data"][category].append(entry)
                sign = "+" if q["change_pct"] >= 0 else ""
                print(f"  {ticker:<12} {q['price']:>12.2f} {q['currency']}  {sign}{q['change_pct']:.2f}%")
            except Exception as e:
                print(f"  {ticker:<12} ERREUR: {e}")

    # --- Macro ---
    print("\n  -- Indicateurs macro --")
    results["data"]["macro"] = []
    for item in MACRO_TICKERS:
        try:
            q = fetch_ticker(item["ticker"])
            entry = {
                "ticker":     item["ticker"],
                "name":       item["name"],
                "unit":       item["unit"],
                "price":      q["price"],
                "change_pct": q["change_pct"],
                "history":    q["history"],
                "updated":    datetime.now().isoformat(),
            }
            results["data"]["macro"].append(entry)
            sign = "+" if q["change_pct"] >= 0 else ""
            print(f"  {item['name']:<22} {q['price']:>10.4f}  {sign}{q['change_pct']:.2f}%")
        except Exception as e:
            print(f"  {item['name']:<22} ERREUR: {e}")

    out_path = os.path.join(DATA_DIR, "quotes.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(f"\nDonnees sauvegardees -> {out_path}")

if __name__ == "__main__":
    main()
