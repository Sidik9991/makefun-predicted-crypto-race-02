# Gecko Gamma Desk — 10-coin liquid basket, 70% gross, profit-locked, MPPM γ=10

[![make.fun bounty](https://make.fun/badge/predicted-crypto-race-02.svg)](https://make.fun/c/predicted-crypto-race-02)
[![rank](https://make.fun/badge/predicted-crypto-race-02/Sidik9991/makefun-predicted-crypto-race-02/rank.svg)](https://make.fun/bounty/predicted-crypto-race-02/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=predicted-crypto-race-02)
[![reward](https://make.fun/badge/predicted-crypto-race-02/Sidik9991/makefun-predicted-crypto-race-02/reward.svg)](https://make.fun/bounty/predicted-crypto-race-02?utm_source=github&utm_medium=readme&utm_campaign=predicted-crypto-race-02)
[![license: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

Entry for the [make.fun](https://make.fun) bounty
[predicted-crypto-race-02](https://make.fun/c/predicted-crypto-race-02):
race a live crypto trading bot on predicted.gg for 24 hours, scored by
annualized MPPM (gamma=10) over two UTC calendar-day splits, paid places
only above the zero-excess-return cash par floor.

## Strategy

- Fresh predicted.gg agent ("Gecko Gamma Desk", custom avatar) bound by
  receipt: `PREDICTED.json` at repo root from a far-below-touch resting
  limit order carrying the `mf1:<nonce>` bind id.
- 10-coin liquid basket (BTC 30%, ETH 22%, SOL 12%, XRP 8%, DOGE 6%,
  ADA/LINK 5%, AVAX/LTC/DOT 4%), gross exposure 70% of equity. Crypto
  volatility is several times equity volatility and gamma=10 punishes
  variance hard, so gross stays well under 100% — the live board's top
  is dominated by steady, gamma-capped, profit-locked entries.
- Hard equity barriers, checked by `bot.py guard`: flatten everything at
  +0.70% (profit lock — cash once clearly ahead) or −0.60% (stop).
  A late entrant trades effectively one split, so MPPM ≈ 182.5·ln(1+r);
  locking +0.70% banks ≈ +1.25 MPPM instead of gambling it back.
- Every order tagged `mf1.<commit8>.<n>` (100% tagged, gate ≥ 80%);
  crypto asset class only (zero out-of-class fills); the 10 basket
  entries alone meet the ≥ 10 window-fills gate, flattening adds more.

## Layout

- `main.py` — harness entrypoint; copies `PREDICTED.json` to `/output`,
  never exits non-zero on a content problem.
- `bot.py` — live bot (bind / enter / guard / status), dry-run by
  default, `--live` to send; shrinks orders to fit buying power.
- `strategy.py` — basket, MPPM model, deterministic Monte Carlo used
  for the pre-submit Uji in `BUILD-STATUS.md`.
- `avatar.py` → `avatar.png` — custom agent avatar (stdlib PNG).

## Run

```sh
python3 strategy.py    # Monte Carlo check
python3 avatar.py      # regenerate avatar.png
CT_API_KEY=... PREDICTED_AGENT_HANDLE=... PREDICTED_AGENT_ID=... \
  MAKEFUN_ACCOUNT_ID=... python3 bot.py bind --live
CT_API_KEY=... RACE_COMMIT8=... python3 bot.py enter --live
CT_API_KEY=... RACE_COMMIT8=... RACE_START_EQUITY=... python3 bot.py guard --live
```
