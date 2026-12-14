import datetime
import numpy as np
import pandas as pd
from typing import Dict, Any
from app.services.indicators import enrich_technical_indicators

POPULAR_SYMBOLS = {
    "AAPL": "Apple Inc.",
    "MSFT": "Microsoft Corp.",
    "GOOGL": "Alphabet Inc.",
    "AMZN": "Amazon.com Inc.",
    "TSLA": "Tesla Inc.",
    "NVDA": "NVIDIA Corp.",
    "META": "Meta Platforms Inc.",
    "NFLX": "Netflix Inc."
}

class StockService:
    @staticmethod
    def _generate_synthetic_data(symbol: str, period: str) -> pd.DataFrame:
        period_days_map = {"1d": 24, "5d": 5, "1mo": 30, "6mo": 180, "1y": 252, "5y": 1260}
        count = period_days_map.get(period.lower(), 90)
        seed_val = abs(hash(symbol)) % 10000
        rng = np.random.default_rng(seed_val)

        now = datetime.datetime.now()
        if period.lower() == "1d":
            dates = [now - datetime.timedelta(hours=i) for i in reversed(range(count))]
        else:
            dates = [now - datetime.timedelta(days=i) for i in reversed(range(count))]

        base_price = 50.0 + (seed_val % 400)
        walk = rng.normal(loc=0.0005, scale=0.02, size=count)
        prices = base_price * np.exp(np.cumsum(walk))

        highs = prices * (1 + rng.uniform(0.005, 0.02, size=count))
        lows = prices * (1 - rng.uniform(0.005, 0.02, size=count))
        opens = prices * (1 + rng.uniform(-0.01, 0.01, size=count))
        volumes = rng.integers(100000, 5000000, size=count)

        df = pd.DataFrame({
            "timestamp": [d.strftime("%Y-%m-%d %H:%M" if period == "1d" else "%Y-%m-%d") for d in dates],
            "open": opens,
            "high": highs,
            "low": lows,
            "close": prices,
            "volume": volumes
        })
        return df

    @classmethod
    def fetch_stock_data(cls, symbol: str, period: str = "1mo", interval: str = "1d") -> Dict[str, Any]:
        symbol = symbol.upper().strip()
        try:
            import yfinance as yf
            ticker = yf.Ticker(symbol)
            history = ticker.history(period=period, interval=interval)
            if history.empty:
                raise ValueError(f"No live records returned for {symbol}")

            history = history.reset_index()
            date_col = 'Datetime' if 'Datetime' in history.columns else 'Date'
            fmt = "%Y-%m-%d %H:%M" if "d" in period.lower() and period.lower() in ["1d", "5d"] else "%Y-%m-%d"
            
            df = pd.DataFrame({
                "timestamp": history[date_col].dt.strftime(fmt),
                "open": history['Open'],
                "high": history['High'],
                "low": history['Low'],
                "close": history['Close'],
                "volume": history['Volume']
            })
            info = getattr(ticker, "fast_info", {})
            company_name = getattr(info, "name", symbol) or POPULAR_SYMBOLS.get(symbol, symbol)
        except Exception:
            df = cls._generate_synthetic_data(symbol, period)
            company_name = POPULAR_SYMBOLS.get(symbol, f"{symbol} Corporation")

        df = enrich_technical_indicators(df)
        records = df.to_dict(orient="records")

        latest = records[-1] if records else {}
        prev = records[-2] if len(records) > 1 else latest
        current_price = latest.get("close", 0.0)
        prev_price = prev.get("close", current_price)
        change = current_price - prev_price
        change_percent = (change / prev_price * 100) if prev_price else 0.0

        closes = [r["close"] for r in records]
        high_52 = max(closes) if closes else current_price
        low_52 = min(closes) if closes else current_price

        summary = {
            "symbol": symbol,
            "name": company_name,
            "price": round(current_price, 2),
            "change": round(change, 2),
            "changePercent": round(change_percent, 2),
            "dayHigh": round(latest.get("high", current_price), 2),
            "dayLow": round(latest.get("low", current_price), 2),
            "high52": round(high_52, 2),
            "low52": round(low_52, 2),
            "volume": int(latest.get("volume", 0)),
            "rsi": latest.get("rsi14", 50.0)
        }

        return {
            "summary": summary,
            "history": records
        }
