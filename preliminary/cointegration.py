import pandas as pd
import time
from statsmodels.tsa.stattools import coint
from pathlib import Path

# Files
ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT_DIR / "data"
PRICE_FILE = DATA_DIR / "sp500_prices.csv"           # adjusted close prices
PAIR_FILE = DATA_DIR / "high_corr_pairs.csv"    # your high-correlation pairs
OUTPUT_FILE = DATA_DIR / "cointegrated_pairs.csv"

# Parameters
PVAL_THRESHOLD = 0.05   # cointegration significance level
COINT_MAXLAG = 1
COINT_AUTOLAG = None

# Load data
prices = pd.read_csv(PRICE_FILE, index_col=0, parse_dates=True)
size_train = int(len(prices) * 0.7)
prices_train = prices.iloc[0:size_train-1]
pairs_df = pd.read_csv(PAIR_FILE)

cointegrated_pairs = []

print(f"Testing {len(pairs_df)} high-correlation pairs for cointegration...")
start_time = time.time()

for i, row in pairs_df.iterrows():
    t1, t2, corr = row["ticker1"], row["ticker2"], row["correlation"]

    # Engle-Granger test
    score, pvalue, _ = coint(
        prices_train[t1],
        prices_train[t2],
        maxlag=COINT_MAXLAG,
        autolag=COINT_AUTOLAG
    )

    print(f"{i + 1}/{len(pairs_df)} {t1}-{t2}: pvalue={pvalue:.6f}")

    # Keep only cointegrated pairs
    if pvalue < PVAL_THRESHOLD:
        cointegrated_pairs.append((t1, t2, corr, pvalue))

# Create DataFrame
coint_df = pd.DataFrame(cointegrated_pairs, columns=["ticker1", "ticker2", "correlation", "pvalue"])
coint_df = coint_df.sort_values(by="pvalue").reset_index(drop=True)

# Save results
coint_df.to_csv(OUTPUT_FILE, index=False)
elapsed = time.time() - start_time
print(f"Found {len(coint_df)} cointegrated pairs. Saved to {OUTPUT_FILE}")
print(f"Elapsed seconds: {elapsed:.2f}")
