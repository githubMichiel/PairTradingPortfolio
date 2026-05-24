import pandas as pd
import numpy as np
from itertools import combinations
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT_DIR / "data"
RAW_PRICES_FILE = DATA_DIR / "sp500_prices_raw.csv"
CLEAN_PRICES_FILE = DATA_DIR / "sp500_prices.csv"
CLEAN_RETURNS_FILE = DATA_DIR / "sp500_returns.csv"
OUTPUT_FILE = DATA_DIR / "high_corr_pairs.csv"
CORR_THRESHOLD = 0.7  # only keep pairs with correlation above this
MARKET_TIMEZONE = "America/New_York"
MARKET_OPEN = "09:30"
MARKET_CLOSE = "16:00"


def clean_prices(prices):
    prices = prices.sort_index()
    prices = prices[~prices.index.duplicated(keep="last")]
    prices = keep_regular_trading_hours(prices)
    prices = prices.dropna(axis=1, thresh=int(0.95 * len(prices)))
    prices = prices.ffill()
    prices = prices.dropna(axis=0, how="any")
    return prices


def keep_regular_trading_hours(prices):
    if prices.index.tz is None:
        prices.index = prices.index.tz_localize("UTC")

    market_index = prices.index.tz_convert(MARKET_TIMEZONE)
    regular_hours = (
        (market_index.dayofweek < 5)
        & (market_index.strftime("%H:%M") >= MARKET_OPEN)
        & (market_index.strftime("%H:%M") < MARKET_CLOSE)
    )
    return prices.loc[regular_hours]


prices = pd.read_csv(RAW_PRICES_FILE, index_col=0, parse_dates=True)
prices = clean_prices(prices)
prices.to_csv(CLEAN_PRICES_FILE)

returns = np.log(prices / prices.shift(1)).fillna(0)
returns.to_csv(CLEAN_RETURNS_FILE)

print(returns.head())
size = len(returns)
train_size = int(0.7 * size)
returns_train = returns.iloc[0:train_size-1]
print(returns_train.head())
tickers = returns.columns.tolist()
print(f"Loaded log returns for {len(tickers)}")

pairs = []
for t1, t2 in combinations(tickers, 2):
    corr = returns_train[t1].corr(returns_train[t2])
    pairs.append((t1, t2, corr))

corr_pairs = pd.DataFrame(pairs, columns=["ticker1", "ticker2", "correlation"])
print(f"Computed correlations for {len(corr_pairs)} pairs")

high_corr_pairs = corr_pairs[corr_pairs["correlation"] > CORR_THRESHOLD].copy()
high_corr_pairs = high_corr_pairs.sort_values(by="correlation", ascending=False).reset_index(drop=True)

# Remove GOOG/GOOGL, FOX/FOXA and NWS/NWSA
high_corr_pairs = high_corr_pairs[~(
    ((high_corr_pairs['ticker1'] == 'GOOG') & (high_corr_pairs['ticker2'] == 'GOOGL')) |
    ((high_corr_pairs['ticker1'] == 'GOOGL') & (high_corr_pairs['ticker2'] == 'GOOG')) |
    ((high_corr_pairs['ticker1'] == 'NWS') & (high_corr_pairs['ticker2'] == 'NWSA')) |
    ((high_corr_pairs['ticker1'] == 'FOXA') & (high_corr_pairs['ticker2'] == 'FOX')) |
    ((high_corr_pairs['ticker1'] == 'FOX') & (high_corr_pairs['ticker2'] == 'FOXA')) |
    ((high_corr_pairs['ticker1'] == 'NWSA') & (high_corr_pairs['ticker2'] == 'NWS'))
)].reset_index(drop=True)


print(f"Selected {len(high_corr_pairs)} pairs with correlation > {CORR_THRESHOLD}")
print(high_corr_pairs.head(10))

high_corr_pairs.to_csv(OUTPUT_FILE, index=False)
print(f"Saved high correlation pairs to {OUTPUT_FILE}")
