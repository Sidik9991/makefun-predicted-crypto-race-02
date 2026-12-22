"""Basket + MPPM(gamma=10) model + deterministic Monte Carlo.

Fresh design for predicted-crypto-race-02. The race window covers two UTC
calendar-day splits (2026-12-21 and 2026-12-22); a late entrant effectively
trades only the second split, so the model scores splits [0, r] and the
annualized MPPM is roughly 365/2 * ln(1+r) before the gamma variance term.

Field read (live board, metrics withheld): the top of the board is dominated
by "steady / gamma-capped / profit-locked" titles, one explicitly at 24%
deployed. With gamma=10 the variance penalty is steep, so this entry runs a
moderate gross, a diversified liquid basket, and hard equity barriers:
lock the profit once clearly ahead, cut the loss before it compounds.
"""
from __future__ import annotations

import math
import random
import statistics

AGENT_NAME = "Gecko Gamma Desk"
SLUG = "predicted-crypto-race-02"

# symbol, weight (% of equity at 100% gross), daily vol %, factor loading
BASKET = [
    ("BTC-USD", 30.0, 2.6, 0.92),
    ("ETH-USD", 22.0, 3.4, 0.90),
    ("SOL-USD", 12.0, 4.6, 0.84),
    ("XRP-USD", 8.0, 4.0, 0.72),
    ("DOGE-USD", 6.0, 5.2, 0.70),
    ("ADA-USD", 5.0, 4.2, 0.74),
    ("LINK-USD", 5.0, 4.8, 0.76),
    ("AVAX-USD", 4.0, 5.0, 0.78),
    ("LTC-USD", 4.0, 3.6, 0.80),
    ("DOT-USD", 4.0, 4.4, 0.74),
]
GROSS = 0.70            # fraction of equity deployed
PROFIT_LOCK = 0.0070    # flatten at +0.70% equity
STOP = -0.0060          # flatten at -0.60% equity
HOURS_LEFT = 9.0        # approx. tradable hours at prep time
GAMMA = 10.0
PERIODS = 365.0


def mppm(split_returns: list[float], rf: float = 0.0) -> float:
    """Annualized MPPM via the log form: (P/(1-g)) * ln(mean((1+r)/(1+rf))^(1-g)).

    Positive split returns give positive MPPM; cash at rf=0 gives exactly 0
    (the par floor). One +0.70% split beside a flat split scores +1.253.
    """
    t = len(split_returns)
    if t == 0 or any(1.0 + r <= 0 for r in split_returns):
        return -100.0
    g = sum(((1.0 + r) / (1.0 + rf)) ** (1.0 - GAMMA) for r in split_returns) / t
    return (PERIODS / (1.0 - GAMMA)) * math.log(g)


def simulate(gross: float, lock: float | None, stop: float | None,
             paths: int = 20000, seed: int = 20261222,
             hours: float = HOURS_LEFT, drift_bp_day: float = 4.0) -> dict:
    """Intraday factor model in 5-minute steps; barriers checked per step.

    drift_bp_day is a deliberately small momentum edge assumption (4bp/day
    on the basket); the verdict must not hinge on it, so the report also
    runs drift=0.
    """
    rng = random.Random(seed)
    steps = max(1, int(hours * 12))
    dt = (hours / 24.0) / steps            # fraction of a day per step
    # Aggregate the factor model exactly: basket step return is normal with
    # variance w'Σw, Σij = vol_i·vol_j·load_i·load_j (i≠j), vol_i² on diagonal.
    var_day = 0.0
    for i, bi in enumerate(BASKET):
        for j, bj in enumerate(BASKET):
            corr = 1.0 if i == j else bi[3] * bj[3]
            var_day += (bi[1] / 100.0) * (bj[1] / 100.0) \
                * (bi[2] / 100.0) * (bj[2] / 100.0) * corr
    step_sd = math.sqrt(var_day * dt)
    drift = drift_bp_day / 10000.0 * dt
    rets, mppms, maxdd = [], [], []
    beat = 0
    for _ in range(paths):
        equity = 1.0
        peak = 1.0
        dd = 0.0
        alive = True
        for _s in range(steps):
            if not alive:
                break
            step_ret = drift + step_sd * rng.gauss(0.0, 1.0)
            equity *= 1.0 + gross * step_ret
            peak = max(peak, equity)
            dd = min(dd, equity / peak - 1.0)
            r = equity - 1.0
            if lock is not None and r >= lock:
                equity = 1.0 + lock
                alive = False
            elif stop is not None and r <= stop:
                equity = 1.0 + stop
                alive = False
        r = equity - 1.0
        rets.append(r)
        m = mppm([0.0, r])
        mppms.append(m)
        maxdd.append(dd)
        if m > 0:
            beat += 1
    rets.sort(); mppms.sort(); maxdd.sort()
    q = lambda xs, p: xs[min(len(xs) - 1, int(p * len(xs)))]
    return {
        "mean_r": statistics.fmean(rets), "median_r": q(rets, 0.5),
        "p05_r": q(rets, 0.05), "p95_r": q(rets, 0.95),
        "p_beat_par": beat / paths,
        "median_mppm": q(mppms, 0.5), "mean_mppm": statistics.fmean(mppms),
        "p95_mppm": q(mppms, 0.95), "median_dd": q(maxdd, 0.5),
    }


def btc_hold(paths: int = 20000, seed: int = 20261222,
             hours: float = HOURS_LEFT) -> dict:
    rng = random.Random(seed + 7)
    sd = 0.026 * math.sqrt(hours / 24.0)
    rets = [math.exp(rng.gauss(-0.5 * sd * sd, sd)) - 1.0 for _ in range(paths)]
    mppms = sorted(mppm([0.0, r]) for r in rets)
    rets.sort()
    q = lambda xs, p: xs[min(len(xs) - 1, int(p * len(xs)))]
    return {"mean_r": statistics.fmean(rets), "median_r": q(rets, 0.5),
            "p05_r": q(rets, 0.05), "p95_r": q(rets, 0.95),
            "p_beat_par": sum(1 for m in mppms if m > 0) / paths,
            "median_mppm": q(mppms, 0.5), "mean_mppm": statistics.fmean(mppms),
            "p95_mppm": q(mppms, 0.95), "median_dd": q(rets, 0.5)}


def fmt(name: str, s: dict) -> str:
    return (f"{name:22s} mean {s['mean_r']*100:+.3f}% median {s['median_r']*100:+.3f}% "
            f"p05 {s['p05_r']*100:+.3f}% p95 {s['p95_r']*100:+.3f}% "
            f"P(beat par) {s['p_beat_par']:.3f} median MPPM {s['median_mppm']:+.3f} "
            f"mean MPPM {s['mean_mppm']:+.3f} p95 MPPM {s['p95_mppm']:+.3f}")


if __name__ == "__main__":
    print(f"basket {len(BASKET)} names, weights sum {sum(b[1] for b in BASKET):.0f}%")
    print(fmt("cash (par)", {"mean_r": 0, "median_r": 0, "p05_r": 0, "p95_r": 0,
                             "p_beat_par": 0.0, "median_mppm": mppm([0.0, 0.0]),
                             "mean_mppm": mppm([0.0, 0.0]), "p95_mppm": mppm([0.0, 0.0]),
                             "median_dd": 0}))
    print(fmt("BTC hold 100%", btc_hold()))
    print(fmt("basket hold 70%", simulate(GROSS, None, None)))
    for gross, lock, stop in [(0.45, 0.0045, -0.0040), (0.70, 0.0070, -0.0060),
                              (1.00, 0.0100, -0.0085), (0.70, 0.0050, -0.0060)]:
        print(fmt(f"barriers g={gross:.2f} +{lock*100:.2f}/{stop*100:.2f}",
                  simulate(gross, lock, stop)))
    print(fmt("chosen, drift=0", simulate(GROSS, PROFIT_LOCK, STOP, drift_bp_day=0.0)))
