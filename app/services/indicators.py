import numpy as np
import pandas as pd
from typing import Dict, Any

def compute_rsi(series: pd.Series, period: int = 14) -> pd.Series:
    delta = series.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    rs = gain / loss.replace(0, np.nan)
    rsi = 100 - (100 / (1 + rs))
    return rsi.fillna(50.0)

def compute_macd(series: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9) -> Dict[str, pd.Series]:
    ema_fast = series.ewm(span=fast, adjust=False).mean()
    ema_slow = series.ewm(span=slow, adjust=False).mean()
    macd_line = ema_fast - ema_slow
    signal_line = macd_line.ewm(span=signal, adjust=False).mean()
    histogram = macd_line - signal_line
    return {"macd": macd_line, "signal": signal_line, "hist": histogram}

def compute_bollinger_bands(series: pd.Series, period: int = 20, num_std: float = 2.0) -> Dict[str, pd.Series]:
    middle = series.rolling(window=period).mean()
    std = series.rolling(window=period).std()
    upper = middle + (std * num_std)
    lower = middle - (std * num_std)
    return {
        "upper": upper.bfill().ffill(),
        "middle": middle.bfill().ffill(),
        "lower": lower.bfill().ffill()
    }

def enrich_technical_indicators(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty or 'close' not in df.columns:
        return df

    close = df['close']
    df['sma20'] = close.rolling(window=20, min_periods=1).mean()
    df['sma50'] = close.rolling(window=50, min_periods=1).mean()
    df['ema12'] = close.ewm(span=12, adjust=False).mean()
    df['ema26'] = close.ewm(span=26, adjust=False).mean()
    df['rsi14'] = compute_rsi(close, 14)

    bb = compute_bollinger_bands(close, 20, 2.0)
    df['bb_upper'] = bb['upper']
    df['bb_middle'] = bb['middle']
    df['bb_lower'] = bb['lower']

    macd = compute_macd(close, 12, 26, 9)
    df['macd'] = macd['macd']
    df['macd_signal'] = macd['signal']
    df['macd_hist'] = macd['hist']

    return df.round(2)
