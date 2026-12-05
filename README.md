# TickerBrief

An on-demand research analyst for Coinbase tokenized stocks on Base.
Entry for Base Stocks Maxxing Season, track: Agentic Stock Finance.

You ask TickerBrief about a ticker and it writes a readable analyst brief:
a verdict, key facts with sources, risks, and what to watch next, grounded
in live on-chain data. Every figure comes from a live fetch made during
that run. If a fetch fails, the report says the figure is unavailable.
Nothing is invented.

## How it differs from a watchdog

StockSentinel (another entry in this track) is a watchdog: it monitors
prices against NAV around the clock and raises signals when something
moves. TickerBrief is not a watchdog. There is no monitoring loop, no
alerts, no signals feed, no dashboard of dislocations, and no trade
execution. It answers one question on demand: "what does this mean for
this stock, and what should I watch next?" The output is the report
itself: a human-readable brief a holder can act on, with every claim
traceable to its source.

| | StockSentinel | TickerBrief |
|---|---|---|
| Job | Watchdog / monitoring | Research analyst / brief writer |
| Trigger | Continuous cycles, price vs NAV | On-demand question about a ticker |
| Output | Signal feed (JSON), dashboard, alerts | Analyst report: verdict, key facts, risks, what to watch |
| Core question | Did the price dislocate? | What does this mean, and what should I watch? |
| Signals / alerts | Yes | No |
| Trade execution | No | No |

## Setup

Requirements: Python 3.10+ only. No paid dependencies, no API keys,
no wallet, no private key, no seed. The agent is read-only and never
writes on-chain or executes trades.

```bash
git clone <repo-url>
cd tickerbrief
python3 agent/tickerbrief.py report NVDA
```

Optional but recommended: Foundry `cast` on PATH. TickerBrief uses
`cast` to read the Chainlink NAV feed when available, and falls back
automatically to a plain `eth_call` over urllib when `cast` is missing.
Either path reads the same public Base RPC (`https://mainnet.base.org`).

## Usage

```bash
# On-demand analyst report for one ticker
python3 agent/tickerbrief.py report NVDA
python3 agent/tickerbrief.py report TSLA

# Daily brief over the default watchlist (NVDA, TSLA, AAPL, MSFT)
python3 agent/tickerbrief.py brief

# Daily brief over a custom watchlist
python3 agent/tickerbrief.py brief AAPL MSFT
```

Each run saves a timestamped Markdown report under `reports/`, with a
"Data checked at" timestamp in WIB and UTC.

## Verdict logic

The verdict is an analyst-style judgement about DEX demand vs the NAV
reference, not a trading signal. Rules, in order (also documented in
`agent/tickerbrief.py`):

1. If the NAV fetch or the DEX fetch failed, verdict is Neutral
   ("insufficient data").
2. Base lean from the DEX/NAV gap: above +0.5% leans Bullish (DEX at a
   premium to NAV), below -0.5% leans Bearish (DEX at a discount),
   inside the band is Neutral. The 0.5% band is Chainlink's published
   deviation threshold for these 24/5 NAV feeds.
3. If NAV is stale or frozen, the verdict is capped at Neutral: a gap
   against a frozen reference cannot support a directional call.
4. DEX liquidity is a confidence input, not a verdict input: below
   ~$100k is flagged thin, above ~$500k deep. The 24h price change is
   context only and never flips the verdict.

## Data sources

1. Coinbase Tokenized Stocks API (public, no key): token universe, NAV
   price, multiplier, total supply.
   `GET https://api.coinbase.com/v1/tokenized-stocks` (paginated)
   `GET https://api.coinbase.com/v1/tokenized-stocks/nav-feeds`
2. Chainlink NAV feed on Base mainnet, public RPC
   `https://mainnet.base.org`, `latestRoundData()` (8 decimals).
   Cross-checked against the Coinbase API NAV in every report.
3. DexScreener API (public, no key): Aerodrome DEX price, highest
   liquidity Aerodrome USDC pool.
   `GET https://api.dexscreener.com/latest/dex/tokens/<token_address>`

Why DexScreener and not a direct on-chain quote: a direct on-chain DEX
quote was attempted during research (Dec 5, 2026) and failed:
`getReserves()` reverted on the Aerodrome v2 pairs and `slot0()` failed
ABI decoding on the Slipstream pools. DexScreener's indexed pool data
is used instead, with the pair address recorded in every report so the
price can be checked independently.

## Weekend NAV freeze: read this before trusting any gap

The Chainlink NAV feed follows the underlying equity market 24/5 and
freezes on weekends and holidays, while Aerodrome DEX pools trade 24/7.
On a weekend, a gap is "live DEX price vs frozen Friday NAV", not a
live fair-value dislocation. TickerBrief labels it exactly that way and
caps the verdict at Neutral while NAV is frozen.

Example, verified live Sat Dec 5, 2026 ~13:42 WIB: NVDA NAV
$134.07948788 (Fri Dec 4 23:01:48 UTC) vs DEX $134.24, gap +0.12%;
TSLA NAV $405.884 (Fri Dec 4 23:10:36 UTC) vs DEX $408.94, gap +0.75%.
Both gaps are DEX vs frozen Friday NAV.

## Project layout

```text
agent/tickerbrief.py   the agent (Python stdlib only)
reports/               timestamped Markdown reports from live runs
research/              rules/differentiation notes and live-data verification
```

## Disclaimer

Research only, not investment advice. TickerBrief does not execute
trades, does not hold funds, and does not claim any rights in the
underlying public company. Tokenized stocks are certificates, not
shares: no voting rights. Figures are a snapshot at the check time and
move tick by tick; re-run before acting on anything. Projects that
enable trading for US users are not eligible for this campaign;
TickerBrief enables no trading for anyone.

## Pushing to GitHub

Status Dec 5, 2026: `gh` is NOT authenticated on this machine
(`gh auth status` reports "You are not logged into any GitHub hosts"),
so the repo is local only for now. To publish it under your existing
GitHub identity (do not create a new account), run:

```bash
cd ~/workspace/stocks-maxxing
gh auth login
gh repo create tickerbrief --public --source=. --remote=origin --push
```

If you prefer to create the repo on github.com first, use this instead:

```bash
cd ~/workspace/stocks-maxxing
git remote add origin https://github.com/<your-username>/tickerbrief.git
git branch -M main
git push -u origin main
```

Replace `<your-username>` with your GitHub username. The repo contains
no secrets, no private keys, no seeds, and no wallet files.
