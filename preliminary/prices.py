from massive import RESTClient
import os
from pathlib import Path

import numpy as np
import pandas as pd

ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT_DIR / "data"
ENV_FILE = ROOT_DIR / ".env"
TICKER_FILE = DATA_DIR / "sp500_tickers.csv"
RAW_PRICES_FILE = DATA_DIR / "sp500_prices_raw.csv"
API_KEY_ENV = "MASSIVE_API_KEY"

START_DATE = "2024-01-01"
END_DATE = "2025-12-31"


def load_tickers():
    return pd.read_csv(TICKER_FILE)["ticker"].tolist()


def load_env_file():
    if not ENV_FILE.exists():
        return

    for line in ENV_FILE.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def create_client():
    load_env_file()
    api_key = os.environ.get(API_KEY_ENV)
    if not api_key:
        raise RuntimeError(f"Set {API_KEY_ENV} in {ENV_FILE} before downloading data.")

    return RESTClient(api_key)


def download_adj_close(tickers, start):
    close_series = []
    client = create_client()

    for ticker in tickers:
        rows = []
        for a in client.list_aggs(
            ticker,
            1,
            "minute",
            start,
            END_DATE,
            adjusted="true",
            sort="asc",
            limit=50000,
        ):
            rows.append({
                "timestamp": pd.to_datetime(a.timestamp, unit="ms", utc=True),
                "close": a.close,
            })

        if not rows:
            print(ticker, 0)
            continue

        close = pd.DataFrame(rows).set_index("timestamp")["close"].rename(ticker)
        close_series.append(close)
        print(ticker, len(close))

    return pd.concat(close_series, axis=1)


if __name__ == "__main__":
    tickers = load_tickers()
    print(f"Total tickers: {len(tickers)}")

    adj_close = download_adj_close(tickers, START_DATE)
    adj_close.to_csv(RAW_PRICES_FILE)

