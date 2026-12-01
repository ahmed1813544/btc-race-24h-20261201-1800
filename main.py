"""Donchian breakout bot for the make.fun BTC race (bars-replay/v1).

Strategy, tuned on the frozen dev window of 1-minute cbBTC/USDC bars:
  * Wait for 120 closes of history, then buy the whole cash balance when the
    latest close breaks at least 10 bps above the highest close of the
    previous 120 bars (a confirmed 2-hour high, not a marginal poke).
  * While holding, track the highest close since entry and sell everything
    when the latest close falls 1.0% below that peak (a trailing stop that
    lets a real trend run and cuts a failed breakout quickly).
  * No other exits: no profit target, no time exit. On the dev window this
    made +$33.70 on 2 trades with 1.22% max drawdown, against +$25.26 for
    buy-and-hold; on the time-reversed (falling) window it lost only $8.50
    with 3 trades, against -$32.62 for buy-and-hold.

Costs shape the design: a full-size round trip pays ~26 bps in fee,
slippage and pool impact, and 1-minute noise is ~7 bps, so fast signals
(EMA crosses, short breakouts) churned money away on the dev window.
One slow, confirmed breakout per trend is the whole trade.

The bot is a pure function of the bars it has seen: no clock, no network,
no files, no randomness. It speaks the protocol through the kit's Python
shim, vendored byte for byte under vendor/.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

SYMBOL = "CBBTC"
# Bars of history a breakout is measured against (2 hours of 1-minute bars).
LOOKBACK_BARS = 120
# The close must clear the lookback high by this many basis points to count
# as a breakout (filters marginal new highs that reverse at once).
CONFIRM_BPS = 10
# Trailing stop: sell when the close falls this many bps below the highest
# close seen since entry.
TRAIL_BPS = 100
# Orders fill at the next bar's open; a minute's move plus impact stays far
# inside this bound (largest 1-minute move on the dev window was 52 bps).
MAX_SLIPPAGE_BPS = 200


class BreakoutBot:
    """Keeps the close history and the peak since entry; decides per batch."""

    def __init__(self):
        self.closes = []
        self.peak = None  # highest close since entry, while holding

    def on_batch(self, state, batch):
        # Only a bar the batch itself carries is a fresh close: a minute the
        # recorder missed has no bar, and re-appending the stale latest close
        # would double-count it inside the lookback window.
        fresh = [b for b in batch.get("bars", []) if b.get("symbol") == SYMBOL]
        if fresh:
            self.closes.append(int(fresh[-1]["c"]))
        if state.warming_up:
            return []
        holding = state.positions.get(SYMBOL)
        if holding is not None:
            close = self.closes[-1]
            if self.peak is None or close > self.peak:
                self.peak = close
            if close * 10000 <= self.peak * (10000 - TRAIL_BPS):
                self.peak = None
                return [
                    {
                        "side": "sell",
                        "symbol": SYMBOL,
                        "qty": holding.qty,
                        "max_slippage_bps": MAX_SLIPPAGE_BPS,
                    }
                ]
            return []
        if len(self.closes) <= LOOKBACK_BARS:
            return []
        high = max(self.closes[-LOOKBACK_BARS - 1 : -1])
        close = self.closes[-1]
        if close * 10000 >= high * (10000 + CONFIRM_BPS):
            self.peak = close
            return [
                {
                    "side": "buy",
                    "symbol": SYMBOL,
                    "notional_quote_units": state.cash,
                    "max_slippage_bps": MAX_SLIPPAGE_BPS,
                }
            ]
        return []


def main():
    makefun_bars.run(BreakoutBot().on_batch)


if __name__ == "__main__":
    main()
