"""GET /api/total — how much has arrived, and from how many wallets.

Returns {"usd": <int>, "wallets": <int>}. Both are zero when nothing could be
read, so the page hides the counter instead of printing a number it cannot
stand behind.

Balances, all from public endpoints except Etherscan's key:
  Solana    → JSON-RPC getBalance + getTokenAccountsByOwner (SOL, USDC, USDT)
  Ethereum  → Etherscan v2 balance / tokenbalance (ETH, USDC, USDT)
  BNB Chain → public BSC JSON-RPC, eth_getBalance + eth_call balanceOf
  Tron      → TronGrid account endpoint (TRX, TRC20 USDT)
  Bitcoin   → mempool.space address stats

Donor count comes from each chain's transfer history, capped per chain.
Prices come from CoinGecko.

Every reader runs in its own thread, so one slow chain costs one timeout
rather than five in a row. The result is cached per warm instance.
"""

from __future__ import annotations

import json
import os
import threading
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler
from typing import Any, Callable

# --- the five wallets -------------------------------------------------------

SOL_ADDR = "DsRqf5YAJau1Ju5NL84eFFvNt354PHjy7gxPDo4BRXa6"
EVM_ADDR = "0xFCFA9Fa671724B10aB958424B4fF3aBbCbDbb19B"
TRON_ADDR = "TKGq4daeEBQTzcYzUdJjfn9UUVreN1EMzE"
BTC_ADDR = "bc1qe32advjetsy6700qc89tr3e5xezjasmceqjn3w"

SPL_USDC = "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"
SPL_USDT = "Es9vMFrzaCERmJfrF4H2FYD4KCoNkY11McCe8BenwNYB"
ERC20_USDC = "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48"
ERC20_USDT = "0xdAC17F958D2ee523a2206206994597C13D831ec7"
BEP20_USDT = "0x55d398326f99059fF775485246999027B3197955"
TRC20_USDT = "TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t"

ETHERSCAN_KEY = os.environ.get("ETHERSCAN_API_KEY", "")
BSCSCAN_KEY = os.environ.get("BSCSCAN_API_KEY", "")
TIMEOUT = 6
HISTORY_CAP = 500  # transfers read per chain when counting senders

SOL_RPC = "https://api.mainnet-beta.solana.com"
BSC_RPC = "https://bsc-dataseed.binance.org"
TOKEN_PROGRAM = "TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA"

CACHE_TTL = 300
_cache: dict[str, Any] = {"at": 0.0, "body": None}

# --- abuse guard ------------------------------------------------------------
#
# The CDN caches this response for five minutes, but the cache key is the whole
# URL: every unique query string is a miss that lands here and fans out to ten
# upstream APIs, the Etherscan key among them. A loop over `?cb=<random>` spends
# that quota and the function invocations for free. Only requests that actually
# trigger a compute are counted here — cache hits cost nothing and never limit.

RATE_LIMIT = 20        # computes allowed per client per window
RATE_WINDOW = 60.0     # seconds
RATE_TRACK_MAX = 4096  # buckets kept before stale ones are swept

_hits: dict[str, tuple[float, int]] = {}
_hits_lock = threading.Lock()

# Per-IP budgets are only as good as the address they key on, and the address
# comes from a header. A spoofed x-forwarded-for walks straight past the limit,
# so the instance as a whole gets its own ceiling. When that ceiling is hit the
# counter keeps answering with the last figure it read instead of going dark:
# a stale total is worth more than a 429 on a donation page.

GLOBAL_LIMIT = 60
_global: dict[str, float] = {"start": 0.0, "count": 0.0}
_global_lock = threading.Lock()


def global_allow() -> bool:
    """Instance-wide ceiling on computes, immune to header spoofing."""
    with _global_lock:
        now = time.monotonic()
        if now - _global["start"] >= RATE_WINDOW:
            _global["start"], _global["count"] = now, 0.0
        if _global["count"] >= GLOBAL_LIMIT:
            return False
        _global["count"] += 1.0
        return True



def allow(ip: str) -> bool:
    """One compute per RATE_WINDOW / RATE_LIMIT, fixed window, per client."""
    now = time.monotonic()
    with _hits_lock:
        if len(_hits) > RATE_TRACK_MAX:
            for key, (start, _) in list(_hits.items()):
                if now - start >= RATE_WINDOW:
                    del _hits[key]
        start, count = _hits.get(ip, (now, 0))
        if now - start >= RATE_WINDOW:
            start, count = now, 0
        if count >= RATE_LIMIT:
            _hits[ip] = (start, count)
            return False
        _hits[ip] = (start, count + 1)
        return True


# --- http helpers -----------------------------------------------------------


def get(url: str) -> Any:
    req = urllib.request.Request(
        url,
        headers={
            "accept": "application/json",
            "user-agent": "krov-baric/1.0 (+https://krov-baric.vercel.app)",
        },
    )
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        return json.loads(r.read().decode("utf-8"))


def rpc(url: str, method: str, params: list) -> Any:
    req = urllib.request.Request(
        url,
        data=json.dumps(
            {"jsonrpc": "2.0", "id": 1, "method": method, "params": params}
        ).encode(),
        headers={
            "content-type": "application/json",
            "accept": "application/json",
            "user-agent": "krov-baric/1.0 (+https://krov-baric.vercel.app)",
        },
    )
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        return json.loads(r.read().decode("utf-8"))


def rpc_batch(url: str, calls: list[tuple[str, list]]) -> list[Any]:
    """One HTTP round trip for many RPC calls."""
    payload = [
        {"jsonrpc": "2.0", "id": i, "method": m, "params": p}
        for i, (m, p) in enumerate(calls)
    ]
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode(),
        headers={
            "content-type": "application/json",
            "accept": "application/json",
            "user-agent": "krov-baric/1.0 (+https://krov-baric.vercel.app)",
        },
    )
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        raw = json.loads(r.read().decode("utf-8"))
    return raw if isinstance(raw, list) else [raw]


def hexint(value: str | None) -> int:
    if not value:
        return 0
    try:
        return int(value, 16)
    except (TypeError, ValueError):
        return 0


# --- prices -----------------------------------------------------------------

FALLBACK = {"USDT": 1.0, "USDC": 1.0}

# last good quote per symbol, kept across requests so a rate limit never
# degrades the page to "0 €"
_last_good: dict[str, float] = {}

COINGECKO_IDS = {
    "solana": "SOL",
    "ethereum": "ETH",
    "binancecoin": "BNB",
    "bitcoin": "BTC",
    "tether": "USDT",
    "usd-coin": "USDC",
    "tron": "TRX",
}

COINBASE_PAIRS = {
    "SOL": "SOL-USD",
    "ETH": "ETH-USD",
    "BNB": "BNB-USD",
    "BTC": "BTC-USD",
    "TRX": "TRX-USD",
}


def prices_coingecko() -> dict[str, float]:
    ids = ",".join(COINGECKO_IDS)
    raw = get(
        "https://api.coingecko.com/api/v3/simple/price"
        f"?ids={ids}&vs_currencies=usd"
    )
    return {
        sym: float(raw[key]["usd"])
        for key, sym in COINGECKO_IDS.items()
        if key in raw and raw[key].get("usd")
    }


def prices_coinbase() -> dict[str, float]:
    """Keyless second source; CoinGecko's free tier rate-limits hard."""
    out: dict[str, float] = {}
    for sym, pair in COINBASE_PAIRS.items():
        try:
            raw = get(f"https://api.coinbase.com/v2/prices/{pair}/spot")
            out[sym] = float(raw["data"]["amount"])
        except Exception:
            continue
    return out


def prices() -> dict[str, float]:
    for source in (prices_coingecko, prices_coinbase):
        try:
            fresh = source()
        except Exception:
            continue
        if fresh:
            _last_good.update(fresh)
    merged = dict(FALLBACK)
    merged.update(_last_good)
    return merged


# --- balances ---------------------------------------------------------------


def solana() -> dict[str, float]:
    out: dict[str, float] = {}

    bal = rpc(SOL_RPC, "getBalance", [SOL_ADDR])
    lamports = (bal.get("result") or {}).get("value") or 0
    if lamports:
        out["SOL"] = lamports / 1e9

    tok = rpc(
        SOL_RPC,
        "getTokenAccountsByOwner",
        [SOL_ADDR, {"programId": TOKEN_PROGRAM}, {"encoding": "jsonParsed"}],
    )
    for acc in (tok.get("result") or {}).get("value") or []:
        try:
            info = acc["account"]["data"]["parsed"]["info"]
            mint = info["mint"]
            amount = float(info["tokenAmount"]["uiAmount"] or 0)
        except (KeyError, TypeError, ValueError):
            continue
        if mint == SPL_USDC and amount:
            out["USDC"] = out.get("USDC", 0.0) + amount
        elif mint == SPL_USDT and amount:
            out["USDT"] = out.get("USDT", 0.0) + amount
    return out


def evm_balance(chain_id: int, token: str | None = None) -> float:
    """Native balance, or an ERC20/BEP20 balance, in whole units."""
    if not ETHERSCAN_KEY:
        return 0.0
    params = {
        "chainid": str(chain_id),
        "module": "account",
        "action": "balance" if token is None else "tokenbalance",
        "address": EVM_ADDR,
        "apikey": ETHERSCAN_KEY,
    }
    if token:
        params["contractaddress"] = token
    raw = get(f"https://api.etherscan.io/v2/api?{urllib.parse.urlencode(params)}")
    try:
        return int(raw.get("result", "0")) / (1e18 if token is None else 1e6)
    except (TypeError, ValueError):
        return 0.0


def ethereum() -> dict[str, float]:
    out: dict[str, float] = {}
    eth = evm_balance(1)
    if eth:
        out["ETH"] = eth
    for sym, contract in (("USDC", ERC20_USDC), ("USDT", ERC20_USDT)):
        amt = evm_balance(1, contract)
        if amt:
            out[sym] = amt
    return out


def bnb() -> dict[str, float]:
    """BNB Chain: BscScan's v2 API needs a paid plan, so read the public RPC.

    Native balance is eth_getBalance; the BEP20 USDT balance is a balanceOf
    eth_call against the token contract. Both are keyless, batched into one
    request.
    """
    out: dict[str, float] = {}

    # balanceOf(address): selector plus the address left-padded to 32 bytes
    data = "0x70a08231" + "0" * 24 + EVM_ADDR[2:].lower()
    replies = rpc_batch(
        BSC_RPC,
        [
            ("eth_getBalance", [EVM_ADDR, "latest"]),
            ("eth_call", [{"to": BEP20_USDT, "data": data}, "latest"]),
        ],
    )

    by_id = {r.get("id"): r.get("result") for r in replies if isinstance(r, dict)}
    native = hexint(by_id.get(0)) / 1e18
    if native:
        out["BNB"] = native
    usdt = hexint(by_id.get(1)) / 1e6
    if usdt:
        out["USDT"] = usdt
    return out


def tron() -> dict[str, float]:
    out: dict[str, float] = {}
    acct = get(f"https://api.trongrid.io/v1/accounts/{TRON_ADDR}")
    data = (acct.get("data") or [{}])[0]
    for trc in data.get("trc20") or []:
        try:
            amt = float(trc.get(TRC20_USDT, 0) or 0) / 1e6
        except (TypeError, ValueError):
            continue
        if amt:
            out["USDT"] = out.get("USDT", 0.0) + amt
    sun = float(data.get("balance", 0) or 0) / 1e6  # TRX arrives in sun
    if sun:
        out["TRX"] = sun
    return out


def bitcoin() -> dict[str, float]:
    raw = get(f"https://mempool.space/api/address/{BTC_ADDR}")
    stats = raw["chain_stats"]
    sats = max(0, int(stats["funded_txo_sum"]) - int(stats["spent_txo_sum"]))
    return {"BTC": sats / 1e8} if sats else {}


# --- how many wallets sent --------------------------------------------------


def solana_senders() -> int:
    sigs = rpc(
        SOL_RPC, "getSignaturesForAddress", [SOL_ADDR, {"limit": HISTORY_CAP}]
    )
    return len((sigs.get("result") or []))


def evm_senders(chain_id: int) -> int:
    """Distinct senders into the EVM wallet on one chain.

    Etherscan v2 covers Ethereum on the free plan; BNB Chain needs a BscScan
    key, and without one this returns 0 rather than a wrong number.
    """
    senders: set[str] = set()
    base = {
        "module": "account",
        "address": EVM_ADDR,
        "startblock": "0",
        "endblock": "99999999",
        "page": "1",
        "offset": str(HISTORY_CAP),
        "sort": "desc",
    }

    if chain_id == 1:
        if not ETHERSCAN_KEY:
            return 0
        base.update(chainid="1", apikey=ETHERSCAN_KEY)
        host = "https://api.etherscan.io/v2/api"
    else:
        if not BSCSCAN_KEY:
            return 0
        base.update(apikey=BSCSCAN_KEY)
        host = "https://api.bscscan.com/api"

    for action in ("txlist", "tokentx"):
        params = dict(base, action=action)
        try:
            raw = get(f"{host}?{urllib.parse.urlencode(params)}")
        except Exception:
            continue
        for tx in raw.get("result") or []:
            if not isinstance(tx, dict):
                continue
            if (tx.get("to") or "").lower() != EVM_ADDR.lower():
                continue
            src = (tx.get("from") or "").lower()
            if src:
                senders.add(src)
    return len(senders)


def tron_senders() -> int:
    senders: set[str] = set()
    raw = get(
        "https://api.trongrid.io/v1/accounts/"
        f"{TRON_ADDR}/transactions/trc20"
        f"?only_to=true&limit={min(HISTORY_CAP, 200)}"
    )
    for tx in raw.get("data") or []:
        src = tx.get("from")
        if src:
            senders.add(src)
    return len(senders)


def btc_senders() -> int:
    raw = get(f"https://mempool.space/api/address/{BTC_ADDR}")
    # incoming outputs, a stable floor on how many transfers landed
    return int(raw["chain_stats"]["funded_txo_count"])


BALANCES: list[Callable[[], dict[str, float]]] = [
    solana,
    ethereum,
    bnb,
    tron,
    bitcoin,
]

SENDERS: list[Callable[[], int]] = [
    solana_senders,
    lambda: evm_senders(1),
    lambda: evm_senders(56),
    tron_senders,
    btc_senders,
]

# --- aggregate --------------------------------------------------------------


def compute() -> dict[str, Any]:
    held: dict[str, float] = {}
    wallets = 0

    with ThreadPoolExecutor(max_workers=8) as pool:
        price_future = pool.submit(prices)
        bal_futures = [pool.submit(f) for f in BALANCES]
        sender_futures = [pool.submit(f) for f in SENDERS]

        for f in bal_futures:
            try:
                for sym, amt in f.result().items():
                    held[sym] = held.get(sym, 0.0) + amt
            except Exception:
                # one dead endpoint must not take the whole page down
                continue

        for f in sender_futures:
            try:
                wallets += f.result()
            except Exception:
                continue

        try:
            p = price_future.result()
        except Exception:
            p = dict(FALLBACK)

    usd = sum(amt * p.get(sym, 0.0) for sym, amt in held.items())
    # prices ride along so the quick-amount chips can turn euros into coin units
    return {
        "usd": int(round(usd)),
        "wallets": wallets,
        "prices": {k: p[k] for k in ("SOL", "ETH", "BNB", "BTC", "USDT", "USDC") if k in p},
    }


def fresh() -> dict[str, Any] | None:
    """The cached body while it is younger than CACHE_TTL, else None."""
    if _cache["body"] is not None and time.time() - _cache["at"] < CACHE_TTL:
        return _cache["body"]
    return None


def body() -> dict[str, Any]:
    cached = fresh()
    if cached is not None:
        return cached
    try:
        result = compute()
    except Exception:
        result = {"usd": 0, "wallets": 0}
    _cache["at"] = time.time()
    _cache["body"] = result
    return result


# --- entrypoint -------------------------------------------------------------


class handler(BaseHTTPRequestHandler):
    """Vercel's Python runtime mounts this class as the function."""

    CACHE = "public, max-age=60, s-maxage=300, stale-while-revalidate=600"

    def client_ip(self) -> str:
        forwarded = (self.headers.get("x-forwarded-for") or "").split(",")[0].strip()
        return forwarded or (self.headers.get("x-real-ip") or "").strip() or self.client_address[0]

    def _send(self, status: int, payload: bytes, cache: str | None = None,
              extra: dict[str, str] | None = None) -> None:
        self.send_response(status)
        self.send_header("content-type", "application/json; charset=utf-8")
        self.send_header("cache-control", cache or self.CACHE)
        self.send_header("content-length", str(len(payload)))
        for key, value in (extra or {}).items():
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self) -> None:  # noqa: N802 — stdlib naming
        if fresh() is None and (not global_allow() or not allow(self.client_ip())):
            stale = _cache["body"]
            if stale is not None:
                # Under abuse keep answering with the last figure read: a stale
                # total beats a 429 on a page whose whole job is the counter.
                self._send(200, json.dumps(stale).encode("utf-8"))
            else:
                self._send(
                    429,
                    json.dumps({"error": "rate_limited"}).encode("utf-8"),
                    cache="no-store",
                    extra={"retry-after": str(int(RATE_WINDOW))},
                )
            return
        self._send(200, json.dumps(body()).encode("utf-8"))

    def do_HEAD(self) -> None:  # noqa: N802
        self.send_response(200)
        self.send_header("content-type", "application/json; charset=utf-8")
        self.send_header("cache-control", self.CACHE)
        self.end_headers()


if __name__ == "__main__":
    # local:  python api/total.py
    print(json.dumps(body(), indent=2))
