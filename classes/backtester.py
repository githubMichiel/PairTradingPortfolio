from classes.pair import Pair
from classes.portfolio import Portfolio

class Backtester:
    def __init__(self,prices, pair_stats):
        self.prices = prices
        self.pair_stats = pair_stats
        self.dates = prices.index
    def create_pairs(self):
        pairs = []
        for _, row in self.pair_stats.iterrows():
            pairs.append(
                Pair(
                    row["ticker1"],
                    row["ticker2"],
                    row["beta"],
                    row["spread_mean"],
                    row["spread_std"]
                )
            )
        return pairs

    def run(
        self,
        entry_z,
        exit_z,
        size_fraction,
        initial_capital,
        max_holding_bars=None,
        stop_z=None
    ):

        portfolio = Portfolio(initial_capital, size_fraction)
        pairs = self.create_pairs()
        price_arrays = {
            ticker: self.prices[ticker].to_numpy()
            for pair in pairs
            for ticker in (pair.ticker_y, pair.ticker_x)
        }

        for t, _ in enumerate(self.dates):
            daily_pnl = 0
            is_last_day = (t == len(self.dates) - 1)

            for pair in pairs:

                price_y = price_arrays[pair.ticker_y][t]
                price_x = price_arrays[pair.ticker_x][t]

                old_spread = pair.current_spread
                pair.update_spread(price_y, price_x)

                if old_spread is not None and pair.direction != 0:
                    pnl = pair.direction * pair.units * (pair.current_spread - old_spread)
                    daily_pnl += pnl
                    pair.update_holding_period()

                entry_allowed_by_stop = (
                    stop_z is None
                    or abs(pair.z_score) < stop_z
                )

                if pair.direction == 0 and entry_allowed_by_stop:
                    if pair.z_score > entry_z:
                        pair.enter(-1, portfolio.capital_per_trade(), price_y, price_x)
                        daily_pnl -= portfolio.transaction_costs(
                            pair.units, pair.beta, price_x, price_y
                        )
                        portfolio.trade_count += 1

                    elif pair.z_score < -entry_z:
                        pair.enter(1, portfolio.capital_per_trade(), price_y, price_x)
                        daily_pnl -= portfolio.transaction_costs(
                            pair.units, pair.beta, price_x, price_y
                        )
                        portfolio.trade_count += 1

                elif pair.should_exit(exit_z, is_last_day, max_holding_bars, stop_z):
                    daily_pnl -= portfolio.transaction_costs(
                        pair.units, pair.beta, price_x, price_y
                    )
                    pair.exit()
                    portfolio.trade_count += 1

            portfolio.record_day(daily_pnl)
        portfolio.values.pop(0)    

        return portfolio    
