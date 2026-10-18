"""
Unit tests for technical indicator calculations.
Run with: pytest tests/test_indicators.py -v
"""
import pandas as pd
import numpy as np
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.services.indicators import compute_smma, compute_rsi, compute_macd, add_all_indicators


def make_price_series(n=100, seed=1):
    np.random.seed(seed)
    price = 100.0
    prices = []
    for _ in range(n):
        price *= (1 + np.random.normal(0, 0.01))
        prices.append(price)
    return pd.Series(prices)


def test_smma_length_matches_input():
    series = make_price_series(50)
    result = compute_smma(series, period=14)
    assert len(result) == len(series)


def test_smma_first_values_are_nan_before_period():
    series = make_price_series(50)
    result = compute_smma(series, period=14)
    assert result.iloc[:13].isna().all()
    assert not pd.isna(result.iloc[13])


def test_rsi_bounded_between_0_and_100():
    series = make_price_series(100)
    rsi = compute_rsi(series, period=14)
    valid = rsi.dropna()
    assert (valid >= 0).all()
    assert (valid <= 100).all()


def test_rsi_is_100_for_strictly_increasing_prices():
    # If price only ever goes up, there are no losses -> RSI should be 100
    series = pd.Series(np.linspace(100, 200, 40))
    rsi = compute_rsi(series, period=14)
    assert rsi.dropna().iloc[-1] == 100.0


def test_macd_returns_three_series_same_length():
    series = make_price_series(60)
    macd_line, signal_line, hist = compute_macd(series)
    assert len(macd_line) == len(series)
    assert len(signal_line) == len(series)
    assert len(hist) == len(series)


def test_macd_histogram_equals_macd_minus_signal():
    series = make_price_series(60)
    macd_line, signal_line, hist = compute_macd(series)
    np.testing.assert_allclose(hist.values, (macd_line - signal_line).values, rtol=1e-10)


def test_add_all_indicators_adds_expected_columns():
    df = pd.DataFrame({"close": make_price_series(60)})
    result = add_all_indicators(df)
    for col in ["smma", "rsi", "macd", "macd_signal", "macd_hist"]:
        assert col in result.columns
