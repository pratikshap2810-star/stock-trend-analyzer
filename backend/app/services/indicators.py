"""
Technical indicator calculations: SMMA, RSI, MACD.

These are implemented by hand with pandas (rather than pulling in a
TA library) so the math is transparent and explainable — useful for a
college project where you may need to explain exactly how each
indicator works.
"""
import pandas as pd


def compute_smma(series: pd.Series, period: int = 14) -> pd.Series:
    """
    Smoothed Moving Average (SMMA), aka Wilder's Moving Average.

    Unlike a Simple Moving Average, SMMA gives weight to all prior
    prices (not just the window), which makes it react more slowly
    and smoothly to price changes. Formula:

        SMMA[0] = SMA(period)                      (seed value)
        SMMA[i] = (SMMA[i-1] * (period - 1) + price[i]) / period
    """
    smma = series.copy().astype(float)
    smma.iloc[:] = float("nan")

    if len(series) < period:
        return smma

    # Seed with a simple moving average of the first `period` values
    smma.iloc[period - 1] = series.iloc[:period].mean()

    for i in range(period, len(series)):
        smma.iloc[i] = (smma.iloc[i - 1] * (period - 1) + series.iloc[i]) / period

    return smma


def compute_rsi(series: pd.Series, period: int = 14) -> pd.Series:
    """
    Relative Strength Index (RSI), Wilder's original method.

    RSI oscillates between 0-100. Above 70 is conventionally
    considered "overbought", below 30 "oversold".

        RS  = average_gain / average_loss  (smoothed, Wilder-style)
        RSI = 100 - (100 / (1 + RS))
    """
    delta = series.diff()

    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    # Wilder's smoothing is equivalent to an EMA with alpha = 1/period
    avg_gain = gain.ewm(alpha=1 / period, min_periods=period, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1 / period, min_periods=period, adjust=False).mean()

    rs = avg_gain / avg_loss.replace(0, float("nan"))
    rsi = 100 - (100 / (1 + rs))

    # Where avg_loss is 0 (no losses at all), RSI is defined as 100
    rsi = rsi.where(avg_loss != 0, 100.0)

    return rsi


def compute_macd(series: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9):
    """
    MACD (Moving Average Convergence Divergence).

    Returns a tuple of (macd_line, signal_line, histogram).
        macd_line   = EMA(fast) - EMA(slow)
        signal_line = EMA(macd_line, signal period)
        histogram   = macd_line - signal_line
    """
    ema_fast = series.ewm(span=fast, adjust=False).mean()
    ema_slow = series.ewm(span=slow, adjust=False).mean()

    macd_line = ema_fast - ema_slow
    signal_line = macd_line.ewm(span=signal, adjust=False).mean()
    histogram = macd_line - signal_line

    return macd_line, signal_line, histogram


def add_all_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """
    Given a DataFrame with a 'close' column, adds smma, rsi, macd,
    macd_signal, macd_hist columns in place and returns it.
    """
    df = df.copy()
    df["smma"] = compute_smma(df["close"], period=14)
    df["rsi"] = compute_rsi(df["close"], period=14)
    macd_line, signal_line, hist = compute_macd(df["close"])
    df["macd"] = macd_line
    df["macd_signal"] = signal_line
    df["macd_hist"] = hist
    return df
