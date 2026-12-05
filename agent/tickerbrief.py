#!/usr/bin/env python3
"""TickerBrief: an on-demand research analyst for Coinbase tokenized stocks on Base.

What it is
----------
You ask TickerBrief about a ticker (e.g. NVDA) and it writes a readable analyst
brief: a verdict, key facts with sources, risks, and what to watch next. Every
figure in the report comes from a live fetch made during that run. If a fetch
fails, the report says the figure is unavailable. Nothing is invented.

What it is NOT (differentiation vs a watchdog/monitor)
------------------------------------------------------
TickerBrief is not a watchdog. There is no monitoring loop, no alerts, no
signals feed, no dashboard of dislocations, and no trade execution. It does
not watch prices around the clock and it does not tell anyone to buy or sell.
It answers one question on demand: "what does the on-chain data say about
this ticker right now, and what should I watch next?" The output is the
report itself. Research only, not investment advice.

Data sources (all public, no API key, no paid APIs)
---------------------------------------------------
1. Coinbase Tokenized Stocks API - token universe, NAV price, multiplier:
   GET https://api.coinbase.com/v1/tokenized-stocks (paginated, page_token)
   GET https://api.coinbase.com/v1/tokenized-stocks/nav-feeds (feed addresses)
2. Chainlink NAV feed on Base mainnet, read via public RPC
   https://mainnet.base.org - latestRoundData() (8 decimals). Read with
   `cast` when available, otherwise with a plain eth_call over urllib.
3. DexScreener API - Aerodrome DEX price (highest-liquidity Aerodrome USDC
   pool): GET https://api.dexscreener.com/latest/dex/tokens/<token_address>

Why DexScreener and not a direct on-chain quote: a direct on-chain DEX quote
was attempted during research (Dec 5, 2026) and failed - getReserves()
reverted on the Aerodrome v2 pairs and slot0() failed ABI decoding on the
Slipstream pools. DexScreener's indexed pool data is used instead, with the
pair address recorded so the price can be checked independently.

Weekend NAV freeze (read this before trusting any gap)
------------------------------------------------------
The Chainlink NAV feed follows the underlying equity market 24/5 and freezes
on weekends and holidays, while Aerodrome DEX pools trade 24/7. On a weekend
a gap is therefore "live DEX price vs frozen Friday NAV", NOT a live
fair-value dislocation. TickerBrief labels it exactly that way and caps the
verdict at Neutral while NAV is frozen, because a gap against a stale
reference cannot support a directional call.

Verdict logic (explicit, documented, deterministic)
--------------------------------------------------
The verdict is an analyst-style judgement about DEX demand vs the NAV
reference, NOT a trading signal. Rules, applied in order:
1. If the NAV fetch or the DEX fetch failed, verdict is Neutral
   ("insufficient data") and the report says which figure is missing.
2. Base lean from the DEX/NAV gap:
     gap > +0.5%  -> lean Bullish (DEX trading at a premium to NAV)
     gap < -0.5%  -> lean Bearish (DEX trading at a discount to NAV)
     otherwise    -> Neutral (inside Chainlink's 0.5% deviation band, i.e.
                     within normal oracle lag / noise)
   The 0.5% band is Chainlink's published deviation threshold for these
   24/5 NAV feeds, so a gap inside it is not treated as meaningful.
3. If NAV is stale/frozen, the verdict is capped at Neutral regardless of
   the gap, and the report states the cap and why. A gap vs a frozen NAV
   measures weekend DEX flow against Friday's close, not mispricing.
4. DEX liquidity is a confidence input, not a verdict input: liquidity
   below ~$100k is flagged as thin (the gap is less reliable); liquidity
   above ~$500k is flagged as deep. The 24h price change is reported as
   context only and never flips the verdict.

Usage
-----
    python3 tickerbrief.py report NVDA
    python3 tickerbrief.py report TSLA
    python3 tickerbrief.py brief            # NVDA, TSLA, AAPL, MSFT
    python3 tickerbrief.py brief AAPL MSFT  # custom watchlist

Reports are saved as Markdown under ../reports/ with a timestamped filename.

No wallet, no private key, no seed, no on-chain write, no trade execution.
Python 3.10+ standard library only.
"""

import json
import os
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone, timedelta

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

COINBASE_API = "https://api.coinbase.com/v1/tokenized-stocks"
NAV_FEEDS_API = "https://api.coinbase.com/v1/tokenized-stocks/nav-feeds"
DEXSCREENER_API = "https://api.dexscreener.com/latest/dex/tokens"
BASE_RPC = "https://mainnet.base.org"
WIB = timezone(timedelta(hours=7))

# Chainlink deviation band for the 24/5 NAV feeds (see module docstring).
DEVIATION_BAND_PCT = 0.5
STALE_AFTER_SECONDS = 3600  # NAV older than ~1 hour counts as stale
THIN_LIQUIDITY_USD = 100_000
DEEP_LIQUIDITY_USD = 500_000

DEFAULT_WATCHLIST = ["NVDA", "TSLA", "AAPL", "MSFT"]

DISCLAIMER = (
    "Research only, not investment advice. TickerBrief does not execute "
    "trades, does not hold funds, and does not claim any rights in the "
    "underlying public company. Tokenized stocks are certificates, not "
    "shares: no voting rights. Figures are a snapshot at the check time "
    "and move tick by tick; re-run before acting on anything."
)

# ---------------------------------------------------------------------------
# Small HTTP helpers (stdlib only)
# ---------------------------------------------------------------------------

def http_get_json(url, timeout=30):
    """GET a URL and parse the JSON body. Raises on HTTP/network/JSON error."""
    req = urllib.request.Request(url, headers={"User-Agent": "TickerBrief/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def http_post_json(url, payload, timeout=30):
    """POST a JSON body and parse the JSON response."""
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url, data=data,
        headers={"Content-Type": "application/json", "User-Agent": "TickerBrief/1.0"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))

# ---------------------------------------------------------------------------
# Coinbase Tokenized Stocks API
# ---------------------------------------------------------------------------

def fetch_token(ticker):
    """Find one token in the Coinbase list by ticker.

    Accepts 'NVDA' or 'NVDAc'. Returns the token dict, or None if not found.
    Raises on fetch failure.
    """
    wanted = ticker.strip().upper()
    if not wanted.endswith("C"):
        wanted += "C"
    page_token = None
    for _ in range(10):  # paginated at 100 records; ~200+ tokens exist
        url = COINBASE_API
        if page_token:
            url += "?page_token=" + urllib.request.quote(page_token)
        data = http_get_json(url)
        for token in data.get("tokens", []):
            if token.get("symbol", "").upper() == wanted:
                return token
        page_token = data.get("next_page_token")
        if not page_token:
            break
    return None


def fetch_nav_feed_map():
    """Return {token_contract_lower: nav_feed_address} from Coinbase."""
    data = http_get_json(NAV_FEEDS_API)
    mapping = {}
    for entry in data.get("nav_feeds", []):
        mapping[entry["contract_address"].lower()] = entry["nav_feed_address"]
    return mapping

# ---------------------------------------------------------------------------
# Chainlink NAV feed on Base mainnet
# ---------------------------------------------------------------------------

def _eth_call_python(to_address, call_data):
    """Raw eth_call via urllib. Returns the hex result string."""
    payload = {
        "jsonrpc": "2.0",
        "method": "eth_call",
        "params": [{"to": to_address, "data": call_data}, "latest"],
        "id": 1,
    }
    resp = http_post_json(BASE_RPC, payload)
    if "error" in resp:
        raise RuntimeError("RPC error: %s" % resp["error"])
    return resp["result"]


def _parse_latest_round_data(hex_result):
    """Parse latestRoundData() return: (roundId, answer, startedAt, updatedAt,
    answeredInRound). Answer is a signed int256 with 8 decimals."""
    raw = bytes.fromhex(hex_result[2:] if hex_result.startswith("0x") else hex_result)
    if len(raw) < 160:
        raise ValueError("latestRoundData returned %d bytes, expected >= 160" % len(raw))
    answer = int.from_bytes(raw[32:64], "big", signed=True)
    updated_at = int.from_bytes(raw[96:128], "big")
    return answer, updated_at


def read_chainlink_nav(feed_address):
    """Read a Chainlink NAV feed. Returns dict with price, updated_at (UTC
    datetime), decimals, and method used. Uses `cast` when available,
    otherwise a plain eth_call over urllib. Raises on failure."""
    cast = shutil.which("cast")
    if cast:
        try:
            dec_out = subprocess.run(
                [cast, "call", feed_address, "decimals()(uint8)",
                 "--rpc-url", BASE_RPC],
                capture_output=True, text=True, timeout=30, check=True,
            ).stdout.strip()
            decimals = int(dec_out.split()[0])
            # cast annotates big numbers, e.g. "13407948788 [1.34e10]":
            # take the first whitespace-separated token.
            out = subprocess.run(
                [cast, "call", feed_address,
                 "latestRoundData()(uint80,int256,uint256,uint256,uint80)",
                 "--rpc-url", BASE_RPC],
                capture_output=True, text=True, timeout=30, check=True,
            ).stdout.strip().splitlines()
            answer = int(out[1].strip().split()[0])
            updated_at = int(out[3].strip().split()[0])
            return {
                "price": answer / (10 ** decimals),
                "updated_at": datetime.fromtimestamp(updated_at, tz=timezone.utc),
                "decimals": decimals,
                "method": "cast latestRoundData() via %s" % BASE_RPC,
                "raw_answer": answer,
            }
        except Exception as exc:  # fall through to the python eth_call path
            last_cast_error = exc
    else:
        last_cast_error = None
    try:
        dec_hex = _eth_call_python(feed_address, "0x313ce567")  # decimals()
        decimals = int(dec_hex, 16) & 0xFF
        result = _eth_call_python(feed_address, "0xfeaf968c")  # latestRoundData()
        answer, updated_at = _parse_latest_round_data(result)
        return {
            "price": answer / (10 ** decimals),
            "updated_at": datetime.fromtimestamp(updated_at, tz=timezone.utc),
            "decimals": decimals,
            "method": "python eth_call latestRoundData() via %s" % BASE_RPC,
            "raw_answer": answer,
        }
    except Exception as exc:
        if last_cast_error is not None:
            raise RuntimeError("cast failed (%s); python eth_call also failed (%s)"
                               % (last_cast_error, exc))
        raise

# ---------------------------------------------------------------------------
# Aerodrome DEX price via DexScreener
# ---------------------------------------------------------------------------

def fetch_dex_price(token_address):
    """Best Aerodrome USDC pool for a token via DexScreener.

    Prefers Aerodrome (dexId 'aero' = Slipstream, 'aerodrome' = v2) USDC
    pairs, highest liquidity first. Returns a dict, or None if no Aerodrome
    pair is listed. Raises on fetch failure.
    """
    data = http_get_json("%s/%s" % (DEXSCREENER_API, token_address))
    pairs = data.get("pairs") or []
    aero = [p for p in pairs if p.get("dexId") in ("aero", "aerodrome")]
    if not aero:
        return None
    usdc = [p for p in aero if (p.get("quoteToken") or {}).get("symbol") == "USDC"]
    pool = sorted(usdc or aero,
                  key=lambda p: (p.get("liquidity") or {}).get("usd") or 0,
                  reverse=True)[0]
    liq = (pool.get("liquidity") or {}).get("usd")
    vol = (pool.get("volume") or {}).get("h24")
    chg = (pool.get("priceChange") or {}).get("h24")
    return {
        "price": float(pool["priceUsd"]),
        "dex": pool.get("dexId"),
        "pair_address": pool.get("pairAddress"),
        "pair_label": "%s/%s" % (pool.get("baseToken", {}).get("symbol"),
                                 pool.get("quoteToken", {}).get("symbol")),
        "liquidity_usd": liq,
        "volume_24h_usd": vol,
        "change_24h_pct": chg,
        "url": pool.get("url"),
    }

# ---------------------------------------------------------------------------
# Analysis
# ---------------------------------------------------------------------------

def nav_freshness(nav_updated_at, now):
    """Assess NAV freshness. Returns (status, age_seconds, note).

    Status is 'fresh' or 'stale'. Stale if older than ~1 hour or from a
    prior UTC calendar day. Weekends are called out explicitly: NAV is
    24/5 and freezes while markets are closed.
    """
    age = (now - nav_updated_at).total_seconds()
    weekday = now.weekday()  # Monday=0 ... Saturday=5, Sunday=6
    weekend = weekday >= 5
    if age > STALE_AFTER_SECONDS or nav_updated_at.date() < now.date():
        if weekend:
            note = ("NAV is frozen: it is a weekend, US equity markets are "
                    "closed, and the 24/5 NAV feed does not update until "
                    "markets reopen. The gap below is live DEX price vs "
                    "frozen Friday NAV, not a live fair-value dislocation.")
        else:
            note = ("NAV is stale (older than ~1 hour / from a prior trading "
                    "day). Treat the gap as indicative only until NAV resumes.")
        return "stale", age, note
    return "fresh", age, "NAV is fresh (updated within the last hour)."


def decide_verdict(gap_pct, nav_status, dex_liquidity_usd):
    """Apply the documented verdict rules. Returns (verdict, reasons list).

    gap_pct may be None (DEX or NAV fetch failed) -> Neutral, insufficient data.
    """
    reasons = []
    if gap_pct is None:
        return "Neutral", ["Insufficient data: NAV or DEX price could not be "
                           "fetched in this run, so no directional read is possible."]
    if abs(gap_pct) <= DEVIATION_BAND_PCT:
        lean, why = "Neutral", ("gap of %+.2f%% is inside Chainlink's %.1f%% "
                                "deviation band, i.e. within normal oracle "
                                "lag / noise" % (gap_pct, DEVIATION_BAND_PCT))
    elif gap_pct > 0:
        lean, why = "Bullish", ("DEX trades %+.2f%% above NAV, outside the "
                                "%.1f%% deviation band: on-chain demand is "
                                "paying a premium to the reference value"
                                % (gap_pct, DEVIATION_BAND_PCT))
    else:
        lean, why = "Bearish", ("DEX trades %+.2f%% below NAV, outside the "
                                "%.1f%% deviation band: on-chain flow is "
                                "pricing below the reference value"
                                % (gap_pct, DEVIATION_BAND_PCT))
    reasons.append(why)
    if nav_status == "stale":
        reasons.append("Verdict capped at Neutral: NAV is stale/frozen, so the "
                       "gap is DEX vs a frozen reference, not vs live fair value.")
        verdict = "Neutral"
    else:
        verdict = lean
    if dex_liquidity_usd is not None:
        if dex_liquidity_usd < THIN_LIQUIDITY_USD:
            reasons.append("Thin DEX liquidity ($%s): the gap is less reliable, "
                           "small flows can move the pool price."
                           % format(int(dex_liquidity_usd), ","))
        elif dex_liquidity_usd >= DEEP_LIQUIDITY_USD:
            reasons.append("Deep DEX liquidity ($%s): the pool price is a "
                           "credible read of on-chain demand."
                           % format(int(dex_liquidity_usd), ","))
    return verdict, reasons

# ---------------------------------------------------------------------------
# Per-ticker analysis (fetch everything, never invent)
# ---------------------------------------------------------------------------

def analyze_ticker(ticker, now):
    """Run all live fetches for one ticker. Returns a result dict; any failed
    fetch is recorded as an error string, never replaced with a guess."""
    result = {"ticker_input": ticker, "checked_at_utc": now, "errors": []}

    # 1. Coinbase API: token record (NAV, multiplier, supply, contract)
    try:
        token = fetch_token(ticker)
    except Exception as exc:
        result["errors"].append("Coinbase Tokenized Stocks API fetch failed: %s" % exc)
        token = None
    if token is None and not result["errors"]:
        result["errors"].append("Ticker %s not found in the Coinbase Tokenized "
                                "Stocks API." % ticker.upper())
        return result
    if token is None:
        return result
    result["token"] = token
    result["symbol"] = token.get("symbol")
    result["name"] = token.get("name")
    result["contract_address"] = token.get("contract_address")
    result["multiplier"] = token.get("multiplier")
    result["total_supply"] = token.get("total_supply")
    result["nav_price"] = token.get("nav_price")
    result["nav_price_updated_at_raw"] = token.get("nav_price_updated_at")

    # 2. NAV freshness (from the Coinbase API timestamp)
    nav_updated = None
    if token.get("nav_price_updated_at"):
        try:
            nav_updated = datetime.fromisoformat(
                token["nav_price_updated_at"].replace("Z", "+00:00"))
        except ValueError:
            pass
    if nav_updated is not None:
        status, age, note = nav_freshness(nav_updated, now)
        result["nav_status"] = status
        result["nav_age_seconds"] = age
        result["nav_freshness_note"] = note
        result["nav_updated_at"] = nav_updated
    else:
        result["nav_status"] = "unknown"
        result["nav_freshness_note"] = "NAV update time not reported by the API."
        result["errors"].append("Coinbase API returned no nav_price_updated_at.")

    # 3. Chainlink NAV feed on Base (independent on-chain cross-check)
    try:
        feeds = fetch_nav_feed_map()
        feed_addr = feeds.get(token["contract_address"].lower())
        result["chainlink_feed_address"] = feed_addr
        if not feed_addr:
            result["chainlink"] = None
            result["errors"].append(
                "No Chainlink NAV feed configured for this token "
                "(Coinbase nav-feeds endpoint lists only 14 feeds); "
                "on-chain cross-check unavailable.")
        else:
            cl = read_chainlink_nav(feed_addr)
            result["chainlink"] = cl
            api_nav = token.get("nav_price")
            if api_nav is not None:
                result["chainlink_vs_api_diff_pct"] = (
                    (cl["price"] - float(api_nav)) / float(api_nav) * 100)
    except Exception as exc:
        result["chainlink"] = None
        result["errors"].append("Chainlink NAV feed read failed: %s" % exc)

    # 4. Aerodrome DEX price via DexScreener
    try:
        dex = fetch_dex_price(token["contract_address"])
        result["dex"] = dex
        if dex is None:
            result["errors"].append(
                "No Aerodrome pair found for this token on DexScreener; "
                "DEX price unavailable.")
    except Exception as exc:
        result["dex"] = None
        result["errors"].append("DexScreener fetch failed: %s" % exc)

    # 5. Gap
    nav = token.get("nav_price")
    dex = result.get("dex")
    if nav is not None and dex is not None:
        result["gap_pct"] = (dex["price"] - float(nav)) / float(nav) * 100
    else:
        result["gap_pct"] = None

    # 6. Verdict
    verdict, reasons = decide_verdict(
        result["gap_pct"], result.get("nav_status", "unknown"),
        (dex or {}).get("liquidity_usd"))
    result["verdict"] = verdict
    result["verdict_reasons"] = reasons
    return result

# ---------------------------------------------------------------------------
# Report rendering
# ---------------------------------------------------------------------------

def _fmt_usd(value, decimals=2):
    if value is None:
        return "unavailable"
    try:
        return "$%s" % format(float(value), ",.%df" % decimals)
    except (TypeError, ValueError):
        return "unavailable"


def _fmt_age(seconds):
    if seconds is None:
        return "unknown"
    seconds = int(seconds)
    hours, rem = divmod(seconds, 3600)
    minutes = rem // 60
    if hours:
        return "%dh %dm" % (hours, minutes)
    return "%dm" % minutes


def _stamp(dt):
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def render_report(r):
    """Render one ticker's analysis as Markdown."""
    now = r["checked_at_utc"]
    wib = now.astimezone(WIB)
    lines = []
    sym = r.get("symbol") or r["ticker_input"].upper()
    lines.append("# TickerBrief: %s" % sym)
    lines.append("")
    lines.append("**Data checked at:** %s WIB / %s UTC"
                 % (_stamp(wib), _stamp(now)))
    lines.append("")
    lines.append("**Verdict: %s**" % r.get("verdict", "Neutral"))
    for reason in r.get("verdict_reasons", []):
        lines.append("- %s" % reason)
    lines.append("")
    lines.append("## Key facts")
    lines.append("")
    tok = r.get("token") or {}
    if r.get("name"):
        lines.append("- **Token:** %s (%s), contract `%s`"
                     % (r["name"], sym, r.get("contract_address")))
        lines.append("  Source: Coinbase Tokenized Stocks API")
    if r.get("nav_price") is not None:
        upd = r.get("nav_updated_at")
        upd_txt = _stamp(upd) + " UTC" if upd else str(
            r.get("nav_price_updated_at_raw"))
        lines.append("- **NAV:** %s (updated %s, age %s, status: %s)"
                     % (_fmt_usd(r["nav_price"], 8 if float(r["nav_price"]) < 1000 else 2),
                        upd_txt, _fmt_age(r.get("nav_age_seconds")),
                        r.get("nav_status", "unknown")))
        lines.append("  Source: Coinbase Tokenized Stocks API "
                     "(nav_price / nav_price_updated_at)")
        lines.append("  %s" % r.get("nav_freshness_note", ""))
    else:
        lines.append("- **NAV:** unavailable in this run (Coinbase API fetch "
                     "failed or returned no value).")
    cl = r.get("chainlink")
    if cl is not None:
        lines.append("- **Chainlink NAV feed on Base:** %s (feed `%s`, %d decimals, "
                     "updated %s UTC)"
                     % (_fmt_usd(cl["price"], 8 if cl["price"] < 1000 else 2),
                        r.get("chainlink_feed_address"), cl["decimals"],
                        _stamp(cl["updated_at"])))
        lines.append("  Source: on-chain read, %s" % cl["method"])
        diff = r.get("chainlink_vs_api_diff_pct")
        if diff is not None:
            lines.append("  Cross-check vs Coinbase API NAV: %+.4f%%"
                         % diff)
    elif r.get("chainlink_feed_address"):
        lines.append("- **Chainlink NAV feed on Base:** unavailable in this run "
                     "(feed `%s`, read failed; see Errors)."
                     % r["chainlink_feed_address"])
    else:
        lines.append("- **Chainlink NAV feed on Base:** no feed configured for "
                     "this token (only 14 tokens have one).")
    dex = r.get("dex")
    if dex is not None:
        lines.append("- **Aerodrome DEX price:** %s (%s, pair `%s`)"
                     % (_fmt_usd(dex["price"]), dex["pair_label"],
                        dex["pair_address"]))
        lines.append("  Source: DexScreener API, %s pool (%s)"
                     % (dex["dex"], dex.get("url") or "no URL returned"))
        if dex.get("liquidity_usd") is not None:
            lines.append("  Liquidity: $%s | 24h volume: $%s | 24h change: %s%%"
                         % (format(int(dex["liquidity_usd"]), ","),
                            format(int(dex["volume_24h_usd"]), ",")
                            if dex.get("volume_24h_usd") is not None else "n/a",
                            dex.get("change_24h_pct")))
        lines.append("  Note: direct on-chain DEX quoting failed in research "
                     "(getReserves reverted, slot0 ABI decode failed), so the "
                     "DEX price rests on DexScreener's indexed pool data.")
    else:
        lines.append("- **Aerodrome DEX price:** unavailable in this run.")
    if r.get("gap_pct") is not None:
        gap_label = ("DEX vs frozen Friday NAV" if r.get("nav_status") == "stale"
                     else "DEX vs NAV")
        lines.append("- **Gap (%s):** %+.2f%% (DEX %s minus NAV %s, divided by NAV)"
                     % (gap_label, r["gap_pct"],
                        _fmt_usd(dex["price"]) if dex else "n/a",
                        _fmt_usd(r.get("nav_price"))))
    else:
        lines.append("- **Gap:** cannot be computed, NAV or DEX price is missing.")
    if r.get("multiplier") is not None:
        lines.append("- **Multiplier:** %s (corporate actions adjust this, not "
                     "balances)" % r["multiplier"])
        lines.append("  Source: Coinbase Tokenized Stocks API")
    if r.get("total_supply") is not None:
        lines.append("- **Total supply:** %s tokens" % r["total_supply"])
        lines.append("  Source: Coinbase Tokenized Stocks API")
    lines.append("")
    lines.append("## Risks")
    lines.append("")
    lines.append("- NAV staleness: the 24/5 NAV feed freezes on weekends and "
                 "holidays while DEX pools keep trading, so weekend gaps can "
                 "vanish when NAV resumes on Monday.")
    lines.append("- Oracle lag: even in market hours, Chainlink's 0.5% "
                 "deviation band means NAV can trail the underlying by up to "
                 "~0.5%.")
    lines.append("- Thin DEX liquidity can exaggerate the gap: the pool price "
                 "is a marginal price, not a market-wide consensus.")
    lines.append("- DEX price is a moving snapshot; it can move several cents "
                 "within seconds. Re-run before relying on any figure here.")
    if r.get("nav_status") == "stale":
        lines.append("- This report's NAV is stale/frozen; do not read the gap "
                     "as a live mispricing signal.")
    lines.append("")
    lines.append("## What to watch next")
    lines.append("")
    if r.get("nav_status") == "stale":
        lines.append("- Monday's NAV resumption: does the gap persist once NAV "
                     "updates again, or does it close?")
    else:
        lines.append("- Next NAV update: does NAV move toward the DEX price, or "
                     "does the DEX price revert toward NAV?")
    lines.append("- Aerodrome liquidity and 24h volume: is the pool deep enough "
                 "for the price to be trusted?")
    lines.append("- Multiplier changes on the Coinbase API: a corporate action "
                 "(split/dividend) changes the multiplier, not balances.")
    lines.append("- Any new Chainlink NAV feed for this token if none exists yet.")
    lines.append("")
    if r.get("errors"):
        lines.append("## Errors / missing data")
        lines.append("")
        for err in r["errors"]:
            lines.append("- %s" % err)
        lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("_%s_" % DISCLAIMER)
    lines.append("")
    return "\n".join(lines)


def render_brief(results, now):
    """Render the daily brief covering several tickers."""
    wib = now.astimezone(WIB)
    lines = []
    lines.append("# TickerBrief: Daily Brief")
    lines.append("")
    lines.append("**Data checked at:** %s WIB / %s UTC"
                 % (_stamp(wib), _stamp(now)))
    lines.append("")
    lines.append("## Summary")
    lines.append("")
    lines.append("| Ticker | NAV | DEX (Aerodrome) | Gap | NAV status | Verdict |")
    lines.append("|---|---|---|---|---|---|")
    for r in results:
        nav = _fmt_usd(r.get("nav_price")) if r.get("nav_price") is not None else "unavailable"
        dex = r.get("dex")
        dex_txt = _fmt_usd(dex["price"]) if dex else "unavailable"
        gap = "%+.2f%%" % r["gap_pct"] if r.get("gap_pct") is not None else "n/a"
        if r.get("nav_status") == "stale":
            gap += " (vs frozen NAV)"
        lines.append("| %s | %s | %s | %s | %s | %s |"
                     % (r.get("symbol") or r["ticker_input"].upper(), nav,
                        dex_txt, gap, r.get("nav_status", "unknown"),
                        r.get("verdict", "Neutral")))
    lines.append("")
    for r in results:
        lines.append(render_report(r))
        lines.append("")
        lines.append("---")
        lines.append("")
    lines.append("_%s_" % DISCLAIMER)
    lines.append("")
    return "\n".join(lines)

# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def project_root():
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def save_report(text, filename):
    reports_dir = os.path.join(project_root(), "reports")
    os.makedirs(reports_dir, exist_ok=True)
    path = os.path.join(reports_dir, filename)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    return path


def cmd_report(ticker):
    now = datetime.now(timezone.utc)
    result = analyze_ticker(ticker, now)
    text = render_report(result)
    stamp = now.astimezone(WIB).strftime("%Y-%m-%d-%H%M%S")
    sym = (result.get("symbol") or ticker.upper()).replace("c", "")
    filename = "%s-%s.md" % (stamp, sym)
    path = save_report(text, filename)
    print(text)
    print("Saved: %s" % path)
    return 0


def cmd_brief(tickers):
    now = datetime.now(timezone.utc)
    results = [analyze_ticker(t, now) for t in tickers]
    text = render_brief(results, now)
    stamp = now.astimezone(WIB).strftime("%Y-%m-%d-%H%M%S")
    path = save_report(text, "%s-brief.md" % stamp)
    print(text)
    print("Saved: %s" % path)
    return 0


def main(argv):
    if len(argv) < 2 or argv[1] not in ("report", "brief"):
        print("Usage:")
        print("  python3 tickerbrief.py report <TICKER>   e.g. report NVDA")
        print("  python3 tickerbrief.py brief [TICKERS...]  default: "
              + " ".join(DEFAULT_WATCHLIST))
        return 2
    if argv[1] == "report":
        if len(argv) < 3:
            print("Usage: python3 tickerbrief.py report <TICKER>")
            return 2
        return cmd_report(argv[2])
    tickers = argv[2:] or DEFAULT_WATCHLIST
    return cmd_brief(tickers)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
