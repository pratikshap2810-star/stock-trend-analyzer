"""
Central configuration for the Stock Trend Analyzer backend.
All environment-specific values (DB credentials, API keys) are loaded
from a .env file so they never get hard-coded or committed to git.
"""
import os
from dotenv import load_dotenv

load_dotenv()

# --- Database ---
# Default falls back to a local SQLite file so the project runs out of
# the box during development. In production / on your machine, set
# DATABASE_URL in .env to your MySQL connection string, e.g.:
#   mysql+pymysql://stockapp:yourpassword@localhost/stock_analyzer
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./stock_analyzer.db")

# --- Email alerts (SendGrid) ---
SENDGRID_API_KEY = os.getenv("SENDGRID_API_KEY", "")
ALERT_FROM_EMAIL = os.getenv("ALERT_FROM_EMAIL", "alerts@example.com")

# --- Model / training ---
LSTM_LOOKBACK_DAYS = int(os.getenv("LSTM_LOOKBACK_DAYS", "60"))
LSTM_EPOCHS = int(os.getenv("LSTM_EPOCHS", "15"))
MODEL_DIR = os.getenv("MODEL_DIR", "./trained_models")

# --- App ---
APP_NAME = "Stock Market Trend Analyzer & Alert System"
