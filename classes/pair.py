class Pair:
    def __init__(self, ticker_y, ticker_x, beta, spread_mean, spread_std):
        self.ticker_y = ticker_y
        self.ticker_x = ticker_x
        self.beta = beta
        self.spread_mean = spread_mean
        self.spread_std = spread_std

        self.direction = 0
        self.units = 0
        self.entry_spread = None
        self.entry_z = None
        self.bars_held = 0
        self.current_spread = None
        self.z_score = None
    
    def update_spread(self, price_y, price_x):
        self.current_spread = price_y - self.beta * price_x
        self.z_score = (self.current_spread - self.spread_mean) / self.spread_std

    def net_exposure(self, price_y, price_x):
        return abs(price_y) + abs(self.beta * price_x)

    def compute_pnl(self, new_spread):
        if self.direction == 0:
            return 0
        pnl = self.direction * self.units * (new_spread - self.current_spread)
        return pnl    
    
    def enter(self, direction, capital, price_y, price_x):
        exposure = self.net_exposure(price_y, price_x)
        self.units = capital / exposure
        self.direction = direction
        self.entry_spread = self.current_spread
        self.entry_z = abs(self.z_score)
        self.bars_held = 0

    def update_holding_period(self):
        if self.direction != 0:
            self.bars_held += 1

    def should_exit(self, exit_z, is_last_day, max_holding_bars=None, stop_z=None):
        if self.direction == 0:
            return False
        mean_reversion = abs(self.z_score) < exit_z
        max_holding_period = (
            max_holding_bars is not None
            and self.bars_held >= max_holding_bars
        )
        stop_loss = stop_z is not None and abs(self.z_score) > stop_z

        return mean_reversion or max_holding_period or stop_loss or is_last_day
    
    def exit(self):
        self.direction = 0
        self.units = 0
        self.entry_spread = None
        self.entry_z = None
        self.bars_held = 0
