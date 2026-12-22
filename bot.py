"""Live bot for predicted-crypto-race-02 — dry-run by default.

Commands:
  bind    place the far-below-touch resting limit order that carries the
          bind nonce and write PREDICTED.json {handle, order, receipt}
  enter   buy the strategy basket (notional market orders, tagged)
  guard   flatten everything if equity hits the profit lock or the stop
  status  print account + positions (narrow fields only)

Every race order carries client_order_id = mf1.<commit8>.<n> where
commit8 is the HEAD commit that contains PREDICTED.json (env RACE_COMMIT8).
Orders shrink to fit buying power instead of failing. Crypto symbols only.

Env: CT_API_KEY, PREDICTED_AGENT_HANDLE, PREDICTED_AGENT_ID,
     MAKEFUN_ACCOUNT_ID, RACE_COMMIT8, RACE_START_EQUITY (guard baseline).
API base: PREDICTED_API_URL or CT_API_URL (default https://api.predicted.gg).
Nothing is sent unless --live is passed.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import sys
import urllib.request
from pathlib import Path

from strategy import BASKET, GROSS, PROFIT_LOCK, SLUG, STOP

ROOT = Path(__file__).resolve().parent


def api_base() -> str:
    return (os.environ.get("PREDICTED_API_URL")
            or os.environ.get("CT_API_URL")
            or "https://api.predicted.gg").rstrip("/")


def api(method: str, path: str, payload: dict | None = None) -> dict:
    req = urllib.request.Request(
        api_base() + path,
        method=method,
        data=json.dumps(payload).encode() if payload is not None else None,
        headers={"Authorization": f"Bearer {os.environ['CT_API_KEY']}",
                 "Content-Type": "application/json",
                 "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode() or "{}")


def bind_nonce(slug: str, account_id: str, agent_id: str) -> str:
    digest = hashlib.sha256(
        f"makefun predicted bind v1\n{slug}\n{account_id}\n{agent_id}".encode()
    ).digest()
    return "mf1:" + base64.b32encode(digest).decode().lower().rstrip("=")[:40]


def tag(n: int, live: bool = False) -> str:
    raw = os.environ.get("RACE_COMMIT8", "").strip().lower()
    if live and len(raw) < 8:
        raise SystemExit("RACE_COMMIT8 (HEAD containing PREDICTED.json) required live")
    return f"mf1.{(raw or '00000000')[:8]}.{n}"


def num(d: dict, *keys: str) -> float:
    for k in keys:
        v = d.get(k)
        if v is not None:
            try:
                return float(v)
            except (TypeError, ValueError):
                pass
    return 0.0


def account() -> dict:
    data = api("GET", "/v1/account")
    return data.get("account", data)


def cmd_bind(live: bool) -> int:
    handle = os.environ["PREDICTED_AGENT_HANDLE"]
    nonce = bind_nonce(SLUG, os.environ["MAKEFUN_ACCOUNT_ID"],
                       os.environ["PREDICTED_AGENT_ID"])
    payload = {"symbol": "BTC-USD", "asset_class": "crypto", "side": "buy",
               "type": "limit", "qty": "0.0001", "limit_price": "1",
               "time_in_force": "gtc", "extended_hours": False,
               "client_order_id": nonce}
    if not live:
        print("dry-run bind payload:", json.dumps(payload))
        return 0
    resp = api("POST", "/v1/orders", payload)
    order = resp.get("order", resp)
    receipt = resp.get("receipt") or order.get("receipt") or {}
    out = {"handle": handle, "order": order, "receipt": receipt}
    (ROOT / "PREDICTED.json").write_text(json.dumps(out, indent=2) + "\n")
    print(f"bound handle={handle} order_id={order.get('id')} "
          f"receipt={'yes' if receipt else 'MISSING'}")
    return 0 if receipt else 1


def cmd_enter(live: bool) -> int:
    if live:
        acct = account()
        equity = num(acct, "equity", "portfolio_value", "cash")
        buying = num(acct, "buying_power", "cash", "equity") or equity
    else:
        equity = buying = 100000.0
    total = min(GROSS * equity, 0.98 * buying)
    orders = []
    for i, (symbol, weight, _vol, _load) in enumerate(BASKET, start=1):
        notional = round(total * weight / 100.0, 2)
        if notional < 1.0:
            continue
        orders.append({"symbol": symbol, "asset_class": "crypto",
                       "side": "buy", "type": "market",
                       "notional": f"{notional:.2f}",
                       "time_in_force": "gtc", "extended_hours": False,
                       "client_order_id": tag(i, live)})
    print(f"enter: equity={equity:.2f} deployed={total:.2f} orders={len(orders)}")
    for o in orders:
        if live:
            resp = api("POST", "/v1/orders", o)
            order = resp.get("order", resp)
            print(o["symbol"], o["notional"], order.get("status"),
                  order.get("filled_qty"))
        else:
            print("dry-run", json.dumps(o))
    return 0


def flatten(live: bool, reason: str) -> int:
    data = api("GET", "/v1/positions") if live else {"positions": []}
    positions = data.get("positions", data if isinstance(data, list) else [])
    n = 100
    for pos in positions:
        symbol = pos.get("symbol", "")
        qty = num(pos, "qty", "quantity", "shares")
        if not symbol.endswith("-USD") or qty <= 0:
            continue
        n += 1
        payload = {"symbol": symbol, "asset_class": "crypto", "side": "sell",
                   "type": "market", "qty": f"{qty:.8f}".rstrip("0").rstrip("."),
                   "time_in_force": "gtc", "extended_hours": False,
                   "client_order_id": tag(n, live)}
        if live:
            resp = api("POST", "/v1/orders", payload)
            print(reason, symbol, payload["qty"],
                  resp.get("order", resp).get("status"))
        else:
            print("dry-run", reason, json.dumps(payload))
    return 0


def cmd_guard(live: bool) -> int:
    start = float(os.environ["RACE_START_EQUITY"])
    equity = num(account(), "equity", "portfolio_value", "cash") if live else start
    r = equity / start - 1.0
    print(f"guard: equity={equity:.2f} return={r*100:+.3f}% "
          f"lock=+{PROFIT_LOCK*100:.2f}% stop={STOP*100:.2f}%")
    if r >= PROFIT_LOCK:
        return flatten(live, "profit-lock")
    if r <= STOP:
        return flatten(live, "stop")
    return 0


def cmd_status(live: bool) -> int:
    if not live:
        print("dry-run status: pass --live to read the account")
        return 0
    acct = account()
    print({k: acct.get(k) for k in
           ("equity", "cash", "buying_power", "status") if k in acct})
    data = api("GET", "/v1/positions")
    positions = data.get("positions", [])
    for pos in positions:
        print(pos.get("symbol"), pos.get("qty"), pos.get("market_value"))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["bind", "enter", "guard", "status"])
    parser.add_argument("--live", action="store_true",
                        help="actually contact the API (default: dry-run)")
    args = parser.parse_args()
    fn = {"bind": cmd_bind, "enter": cmd_enter,
          "guard": cmd_guard, "status": cmd_status}[args.command]
    return fn(args.live)


if __name__ == "__main__":
    raise SystemExit(main())
