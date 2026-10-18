"""
LSTM-based next-day closing price predictor.

Design choices (worth understanding for your viva/interview):
- We use closing price as the target, scaled with MinMaxScaler to
  [0, 1] because LSTMs train much better on normalized inputs.
- LOOKBACK_DAYS past closes form one training sample's input
  sequence; the very next day's close is the label.
- The scaler is saved alongside the model (as a .save pickle) so
  predictions can be un-scaled back to real price values later.
"""
import os
import numpy as np
import pandas as pd
import joblib
from sklearn.preprocessing import MinMaxScaler
from tensorflow import keras
from tensorflow.keras import layers

from app.config import LSTM_LOOKBACK_DAYS, LSTM_EPOCHS, MODEL_DIR

os.makedirs(MODEL_DIR, exist_ok=True)


def _model_path(ticker: str) -> str:
    return os.path.join(MODEL_DIR, f"{ticker}_lstm.keras")


def _scaler_path(ticker: str) -> str:
    return os.path.join(MODEL_DIR, f"{ticker}_scaler.save")


def _build_sequences(scaled_close: np.ndarray, lookback: int):
    """Turns a 1D array of scaled closes into (X, y) sliding-window sequences."""
    X, y = [], []
    for i in range(lookback, len(scaled_close)):
        X.append(scaled_close[i - lookback:i, 0])
        y.append(scaled_close[i, 0])
    X, y = np.array(X), np.array(y)
    X = X.reshape((X.shape[0], X.shape[1], 1))  # [samples, timesteps, features]
    return X, y


def build_lstm_model(lookback: int) -> keras.Model:
    """
    A small 2-layer LSTM — deliberately modest in size since we're
    training per-ticker on a few hundred rows, not millions.
    """
    model = keras.Sequential([
        layers.Input(shape=(lookback, 1)),
        layers.LSTM(50, return_sequences=True),
        layers.Dropout(0.2),
        layers.LSTM(50, return_sequences=False),
        layers.Dropout(0.2),
        layers.Dense(25, activation="relu"),
        layers.Dense(1),
    ])
    model.compile(optimizer="adam", loss="mean_squared_error")
    return model


def train_model(closes: pd.Series, ticker: str, lookback: int = None, epochs: int = None) -> dict:
    """
    Trains (or retrains) an LSTM on the given close-price series and
    saves both the model and its scaler to MODEL_DIR.

    Returns basic training metrics for transparency.
    """
    lookback = lookback or LSTM_LOOKBACK_DAYS
    epochs = epochs or LSTM_EPOCHS

    if len(closes) < lookback + 20:
        raise ValueError(
            f"Not enough data to train: need at least {lookback + 20} rows, "
            f"got {len(closes)}. Try a longer period (e.g. '2y')."
        )

    values = closes.values.reshape(-1, 1).astype(float)

    scaler = MinMaxScaler(feature_range=(0, 1))
    scaled = scaler.fit_transform(values)

    # Simple time-based train/validation split (no shuffling — order matters for time series)
    split_idx = int(len(scaled) * 0.9)
    train_scaled, val_scaled = scaled[:split_idx], scaled[split_idx - lookback:]

    X_train, y_train = _build_sequences(train_scaled, lookback)
    X_val, y_val = _build_sequences(val_scaled, lookback)

    model = build_lstm_model(lookback)
    history = model.fit(
        X_train, y_train,
        validation_data=(X_val, y_val) if len(X_val) > 0 else None,
        epochs=epochs,
        batch_size=16,
        verbose=0,
    )

    model.save(_model_path(ticker))
    joblib.dump(scaler, _scaler_path(ticker))

    return {
        "ticker": ticker,
        "epochs_trained": epochs,
        "final_train_loss": float(history.history["loss"][-1]),
        "final_val_loss": float(history.history.get("val_loss", [None])[-1]) if "val_loss" in history.history else None,
        "training_samples": len(X_train),
    }


def predict_next_close(closes: pd.Series, ticker: str, lookback: int = None) -> dict:
    """
    Loads the trained model+scaler for `ticker` and predicts the next
    closing price from the most recent `lookback` days of closes.
    """
    lookback = lookback or LSTM_LOOKBACK_DAYS

    if not os.path.exists(_model_path(ticker)):
        raise FileNotFoundError(
            f"No trained model found for {ticker}. Call /train first."
        )

    model = keras.models.load_model(_model_path(ticker))
    scaler: MinMaxScaler = joblib.load(_scaler_path(ticker))

    recent = closes.values[-lookback:].reshape(-1, 1).astype(float)
    if len(recent) < lookback:
        raise ValueError(f"Need at least {lookback} recent closes to predict, got {len(recent)}.")

    scaled_recent = scaler.transform(recent)
    X = scaled_recent.reshape((1, lookback, 1))

    scaled_pred = model.predict(X, verbose=0)
    predicted_close = float(scaler.inverse_transform(scaled_pred)[0][0])

    last_actual_close = float(closes.values[-1])
    trend = "UP" if predicted_close > last_actual_close else "DOWN"
    pct_change = ((predicted_close - last_actual_close) / last_actual_close) * 100

    return {
        "ticker": ticker,
        "last_actual_close": last_actual_close,
        "predicted_close": predicted_close,
        "trend": trend,
        "percent_change": pct_change,
    }
