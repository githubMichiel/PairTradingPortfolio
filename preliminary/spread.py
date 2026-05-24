import pandas as pd
import statsmodels.api as sm
from pathlib import Path

# Files
ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT_DIR / "data"
PRICES_FILE = DATA_DIR / "sp500_prices.csv" 
COINT_PAIRS_FILE = DATA_DIR / "cointegrated_pairs.csv"
PAIR_STATS_FILE = DATA_DIR / "pair_statistics.csv"
DAILY_SPREAD_FILE = DATA_DIR / "pair_daily_spread.csv"

# Load prices
prices = pd.read_csv(PRICES_FILE, index_col=0, parse_dates=True)
size_train = int(len(prices) * 0.7)
prices_train = prices.iloc[0:size_train-1]

# Load cointegrated pairs
coint_pairs = pd.read_csv(COINT_PAIRS_FILE)  # columns: ticker1, ticker2

# Prepare lists to store results
pair_stats = []

for idx, row in coint_pairs.iterrows():
    t1 = row['ticker1']
    t2 = row['ticker2']

    Y = prices_train[t1]
    X = prices_train[t2]

    model = sm.OLS(Y, X).fit()
    beta = model.params[X.name]

    # Step 2: Compute spread
    spread = Y -  (beta * X)

    # Step 3: Compute spread statistics
    spread_mean = spread.mean()
    spread_std = spread.std()


    # Store pair-level statistics
    pair_stats.append({
        'ticker1': t1,
        'ticker2': t2,
        'beta': beta,
        'spread_mean': spread_mean,
        'spread_std': spread_std
    })



# Save pair-level statistics
pair_stats_df = pd.DataFrame(pair_stats)
pair_stats_df.to_csv(PAIR_STATS_FILE, index=False)
print(f"Saved pair statistics to {PAIR_STATS_FILE}")
