import pandas as pd
import numpy as np
from pathlib import Path
from classes.backtester import Backtester

ROOT_DIR = Path(__file__).resolve().parent
DATA_DIR = ROOT_DIR / "data"
PRICES_FILE = DATA_DIR / "sp500_prices.csv"
PAIR_STATS_FILE = DATA_DIR / "pair_statistics.csv"
OUTPUT_FILE = DATA_DIR / "portfolio_backtest.csv"

prices = pd.read_csv(PRICES_FILE, index_col=0, parse_dates=True)
size_train = int(len(prices) * 0.7)
size_validation = int(len(prices) * 0.85)
prices_validation = prices.iloc[size_train:size_validation-1]
prices_test = prices.iloc[size_validation:]
pair_stats = pd.read_csv(PAIR_STATS_FILE)

dates = prices_test.index
nr_days = len(dates)
INITIAL_CAPITAL = 1_000_000
nr_pairs = len(pair_stats)
SIZE_FRACTION = 1 / np.sqrt(nr_pairs)
MAX_HOLDING_BARS = 5 * 390
STOP_Z = 6


#PARAMETER CALIBRATION - GRID SEARCH
Z_ENTRIES = [2.5, 2, 1.75, 1.5, 1.25, 1, 0.75, 0.5]
Z_EXITS = [1.5, 1.25, 1, 0.75, 0.5, 0.25, 0]

parameter_calibration = Backtester(prices_validation, pair_stats)
max_objective = float("-inf")
for entry_z in Z_ENTRIES:
    for exit_z in Z_EXITS:
        if entry_z > exit_z:
            portfolio = parameter_calibration.run(
                entry_z,
                exit_z,
                SIZE_FRACTION,
                INITIAL_CAPITAL,
                MAX_HOLDING_BARS,
                STOP_Z
            )

            sharpe = portfolio.sharpe_ratio()
            calmar = portfolio.calmar_ratio()
            next_objective = 0.5*sharpe + 0.5*calmar
            # the objective function we maximize over
            if next_objective > max_objective:
                max_objective = next_objective
                best_entry = entry_z
                best_exit = exit_z
                  
best_backtest = Backtester(prices_test,pair_stats)
portfolio = best_backtest.run(
                    best_entry,
                    best_exit,
                    SIZE_FRACTION,
                    INITIAL_CAPITAL,
                    MAX_HOLDING_BARS,
                    STOP_Z
                )

max_value = portfolio.values[-1]
best_sharpe = portfolio.sharpe_ratio()
best_calmar = portfolio.calmar_ratio()
annual_return = (
    (portfolio.values[-1] / portfolio.values[0])
    ** ((252 * 390) / (len(portfolio.values) - 1))
    - 1
)
                
results = pd.DataFrame({
                        "date": dates,
                        "daily_pnl": portfolio.daily_pnl,
                        "portfolio_value": portfolio.values
                    }).set_index("date")

print("Number of Trades: ", portfolio.trade_count)
print("Sharpe Ratio: ", best_sharpe)
print("Calmar Ratio: ", best_calmar)
print("Entry Z-score:", best_entry)
print("Exit Z-score:", best_exit)
print("Size Fraction: ", SIZE_FRACTION)
print("Max Holding Bars: ", MAX_HOLDING_BARS)
print("Stop Z-score: ", STOP_Z)
results.to_csv(OUTPUT_FILE)

