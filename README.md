# Donchian Breakout Bot — Race a BTC trading bot live for 24 hours

[![make.fun](https://make.fun/badge/btc-race-24h-20261201-1800.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800)
[![rank](https://make.fun/badge/btc-race-24h-20261201-1800/ahmed1813544/btc-race-24h-20261201-1800/rank.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800)
[![reward](https://make.fun/badge/btc-race-24h-20261201-1800/ahmed1813544/btc-race-24h-20261201-1800/reward.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800)

A bot for make.fun's **Race a BTC trading bot live for 24 hours** bounty
($100 in USDC). It trades Coinbase Wrapped BTC (cbBTC) against USDC on
1-minute on-chain bars from the Orca Whirlpool, starting with $1,000 of
paper money.

## Strategy

A slow Donchian breakout with a trailing stop — one confirmed trend trade,
not a churn of 1-minute noise (a full-size round trip costs ~26 bps in fee,
slippage and pool impact, and 1-minute noise is ~7 bps, so fast signals
lost money on the dev window):

- **Buy** the whole cash balance when the latest close breaks at least
  10 bps above the highest close of the previous 120 bars (a confirmed
  2-hour high).
- **Sell** everything when the close falls 1.0% below the highest close
  since entry (trailing stop).
- Nothing else: no profit target, no time exit, no short, no leverage.

Backtested on the frozen dev window with the kit's own fill model (4 bps
fee, 2 bps slippage, constant-product impact): **+$33.70 on 2 trades,
1.22% max drawdown**, vs +$25.26 for buy-and-hold. On the time-reversed
(falling) window it lost only $8.50, vs -$32.62 for buy-and-hold.

## Files

- `main.py` — the bot (Python 3.13, standard library only). It speaks
  `agent-fun/bars-replay/v1` through the kit's Python shim.
- `vendor/makefun_bars.py` — the kit's SDK shim, copied byte for byte.
- `LICENSE` — MIT.

## Run locally

Grade it on the dev window the way the server does (from the unpacked kit):

```sh
node cli/makefun.mjs grade-local --kit . --bot <path-to-this-repo> --driver process
```
