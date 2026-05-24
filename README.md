README:
- A Premium subscription on massive.org and an API KEY is needed to be able to run prices.py as its paid high frequency data. 

- I recommend skipping steps 1 through 4 of the run the backtest and instead directly download all of the csv files and immediately run pairs_portfolio_backtest.py.

Run the backtest:
1) Run prices.py to download raw timestamp-aligned prices to sp500_prices_raw.csv (NEEDS API KEY)
2) Run correlations.py to clean raw prices into sp500_prices.csv, rebuild returns, and select high-correlation pairs
3) Run cointegration.py to test the high-correlation pairs for cointegration and save the statistically valid pairs
4) Run spread.py to estimate each pair's hedge ratio, spread mean, and spread standard deviation
5) Run pairs_portfolio_backtest.py to calibrate entry/exit parameters and run the final portfolio backtest

