import numpy as np

TRADING_DAYS_PER_YEAR = 252
MINUTE_BARS_PER_DAY = 390
BARS_PER_YEAR = TRADING_DAYS_PER_YEAR * MINUTE_BARS_PER_DAY

class Portfolio:
    def __init__(self, initial_capital, size_fraction):
        self.initial_capital = initial_capital
        self.values = []
        self.values.append(initial_capital)
        self.size_fraction = size_fraction   

        # average bid-ask spread of 0.03% of share price
        self.bid_ask = 0.0003
        # minimum bid-ask spread of 0.01$
        self.min_bid_ask = 0.01
        # commission of 0.005$ for each share
        self.commission = 0.005
        # minimum commission of 1$ per order
        self.min_commission = 1
        
        self.daily_pnl = []
        self.trade_count = 0

    def capital_per_trade(self):
        return self.values[-1] * self.size_fraction

    def transaction_costs(self, units, beta, price_x, price_y):
        number_of_shares = (1 + beta) * units
        position_value = (price_y + beta * price_x) * units

        spread_costs = max(
            number_of_shares * self.min_bid_ask,
            0.5 * self.bid_ask * position_value
        )

        commission_costs = max(
            self.min_commission,
            self.commission * number_of_shares
        )

        return spread_costs + commission_costs

    def record_day(self, pnl):
        self.values.append(self.values[-1] + pnl)
        self.daily_pnl.append(pnl)

    def sharpe_ratio(self):
        returns = np.diff(self.values) / self.values[:-1]
        return np.sqrt(BARS_PER_YEAR) * np.mean(returns) / np.std(returns)    
    
    def calmar_ratio(self):
        values = np.array(self.values)

        # annualized return
        total_return = values[-1] / values[0]
        n = len(values) - 1
        annual_return = total_return ** (BARS_PER_YEAR / n) - 1

        # max drawdown
        running_max = np.maximum.accumulate(values)
        drawdowns = values / running_max - 1
        max_drawdown = abs(drawdowns.min())

        return annual_return / max_drawdown
