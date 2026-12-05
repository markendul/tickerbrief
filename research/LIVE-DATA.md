# Live Data Verification: Tokenized Stocks on Base (NVDAc / TSLAc)

- **Check date:** Saturday, 2026-12-05 (WIB, UTC+7)
- **Check window:** 13:39-13:40 WIB (06:39-06:40 UTC)
- **Day context:** Saturday. US equity markets closed (Friday session ended 2026-12-04). NAV feeds run 24/5, so a frozen NAV is the expected state, not an error.
- **Tools used:** `curl`, `python3`, `cast` (Foundry 1.10.0, `~/.foundry/bin/cast`). No accounts created, no money spent, no paid APIs.
- **Raw files saved in this directory:**
  - `tokenized-stocks-api.json` (Coinbase list endpoint, page 1, 100 tokens)
  - `tokenized-stocks-api-page2.json` (page 2, contains NVDAc)
  - `nav-feeds.json` (Coinbase NAV-feed address list, 14 feeds)
  - `dexscreener-nvdac.json`, `dexscreener-tslac.json` (DexScreener pair lists)

## Summary table

Canonical snapshot: DEX prices from DexScreener fetch at **13:40:01-02 WIB**; NAV from Chainlink feeds read on-chain at **13:39:48 WIB** (identical to the Coinbase API values).

| Ticker | Token contract (Base) | NAV (USD) | NAV updated at | DEX price (USDC) | Gap % (DEX vs NAV) | NAV source | DEX source |
|---|---|---|---|---|---|---|---|
| NVDAc | `0xb20000000000000000000078ee7ce2fE4908108C` | 134.07948788 | 2026-12-04 23:01:48 UTC / 2026-12-05 06:01:48 WIB | 134.26 | **+0.1346%** | Chainlink `0x04689a41629776563E6822F76f2e57D148d28513` (8 dec) + Coinbase API | Aerodrome Slipstream NVDAc/USDC `0xF668e21993f0ACd7ab00BB1cFbAeD0df28A3C8EC` via DexScreener |
| TSLAc | `0xb2000000000000000000001e800a7f5189430cD0` | 405.884 | 2026-12-04 23:10:36 UTC / 2026-12-05 06:10:36 WIB | 408.90 | **+0.7431%** | Chainlink `0xFaf869185383a24F8cb00e27BdA6b63B9905DCb4` (8 dec) + Coinbase API | Aerodrome Slipstream TSLAc/USDC `0x7A33000372f3F028f074182CCb9d16cBEEfBF920` via DexScreener |

Gap formula: `(DEX - NAV) / NAV * 100`. Both gaps are positive: DEX trades **above** frozen Friday NAV on Saturday.

## 1. Coinbase Tokenized Stocks API

### Commands

```bash
curl -sS -m 30 https://api.coinbase.com/v1/tokenized-stocks -o research/tokenized-stocks-api.json
# page 2 (NVDAc is not on page 1; the list is paged at 100 records):
curl "https://api.coinbase.com/v1/tokenized-stocks?page_token=<next_page_token>"
```

### Result

- `GET https://api.coinbase.com/v1/tokenized-stocks` at 13:39:29 WIB: **HTTP 200, 1.16 s, 243,164 bytes**, `tokens` array of 100 records + `next_page_token`. Page 2 returned another 100 records (252,526 bytes).
- No API key required. Response is public and read-only.

### NVDAc (from page 2)

| Field | Value |
|---|---|
| contract_address | `0xb20000000000000000000078ee7ce2fE4908108C` |
| symbol / name | NVDAc / NVIDIA Corporation |
| decimals | 8 |
| total_supply | 79904.11706068 |
| isin / adgm_isin | US67066G1040 / AE000A4AV8A0 |
| multiplier | 1.0005379395763694 |
| **nav_price** | **134.07948788** |
| **nav_price_updated_at** | **2026-12-04T23:01:48Z** |
| first_mint_date | 2026-08-12T12:40:59Z |

### TSLAc (from page 1)

| Field | Value |
|---|---|
| contract_address | `0xb2000000000000000000001e800a7f5189430cD0` |
| symbol / name | TSLAc / Tesla Inc. |
| decimals | 8 |
| total_supply | 6108.29066844 |
| isin / adgm_isin | US88160R1014 / AE000A4AWG09 |
| multiplier | 1 |
| **nav_price** | **405.884** |
| **nav_price_updated_at** | **2026-12-04T23:10:36Z** |
| first_mint_date | 2026-09-03T18:16:27Z |

### Freshness assessment: NAV is FROZEN, as expected on a Saturday

- At check time (13:40 WIB = 06:40 UTC, Sat Dec 5), NVDA NAV was **7 h 38 min old** and TSLA NAV **7 h 29 min old**.
- Both `nav_price_updated_at` values are Friday evening UTC (Friday ~18:01 ET for NVDA, ~18:10 ET for TSLA), i.e. the last prints of the Friday 24/5 session. No update since, because the 24/5 equity session does not run on weekends.
- The API `nav_price` values match the on-chain Chainlink feed values exactly (see section 2), confirming the API mirrors the feed.

## 2. Chainlink NAV feed on Base mainnet

### Feed addresses: NOT guessed

Feed addresses were taken from Coinbase's own endpoint, which is the authoritative mapping:

```bash
curl -sS -m 30 https://api.coinbase.com/v1/tokenized-stocks/nav-feeds -o research/nav-feeds.json
# HTTP 200 at 13:39:45 WIB; nav_feeds array has 14 entries
```

Relevant entries (verbatim from that response):

```json
{"contract_address": "0xb2000000000000000000001e800a7f5189430cD0", "nav_feed_address": "0xFaf869185383a24F8cb00e27BdA6b63B9905DCb4"}
{"contract_address": "0xb20000000000000000000078ee7ce2fE4908108C", "nav_feed_address": "0x04689a41629776563E6822F76f2e57D148d28513"}
```

So TSLAc -> `0xFaf869185383a24F8cb00e27BdA6b63B9905DCb4`, NVDAc -> `0x04689a41629776563E6822F76f2e57D148d28513`. These also match the feed table in Base docs / BaseHub. Only 14 of the ~200 tokens have a configured NAV feed.

### On-chain reads (public RPC `https://mainnet.base.org`, 13:39:48 WIB)

```bash
export PATH="$HOME/.foundry/bin:$PATH"
cast call 0x04689a41629776563E6822F76f2e57D148d28513 "decimals()(uint8)" --rpc-url https://mainnet.base.org
cast call 0x04689a41629776563E6822F76f2e57D148d28513 "latestRoundData()(uint80,int256,uint256,uint256,uint80)" --rpc-url https://mainnet.base.org
cast call 0x04689a41629776563E6822F76f2e57D148d28513 "description()(string)" --rpc-url https://mainnet.base.org
# same three calls for 0xFaf869185383a24F8cb00e27BdA6b63B9905DCb4
cast block-number --rpc-url https://mainnet.base.org   # -> 66312090
```

Raw outputs (verbatim):

```
=== NVDA feed 0x04689a41629776563E6822F76f2e57D148d28513 ===
decimals(): 8
latestRoundData(): roundId 36893488147419105462, answer 13407948788, startedAt 1796425295, updatedAt 1796425308, answeredInRound 36893488147419105462
description(): "Coinbase NVDA"

=== TSLA feed 0xFaf869185383a24F8cb00e27BdA6b63B9905DCb4 ===
decimals(): 8
latestRoundData(): roundId 36893488147419105062, answer 40588400000, startedAt 1796425823, updatedAt 1796425836, answeredInRound 36893488147419105062
description(): "Coinbase TSLA"
```

Decoded:

| Feed | Decimals | latestAnswer (raw) | Price (USD) | updatedAt (UTC) | updatedAt (WIB) |
|---|---|---|---|---|---|
| Coinbase NVDA | 8 | 13407948788 | 134.07948788 | 2026-12-04 23:01:48 | 2026-12-05 06:01:48 |
| Coinbase TSLA | 8 | 40588400000 | 405.884 | 2026-12-04 23:10:36 | 2026-12-05 06:10:36 |

- On-chain `updatedAt` values match the Coinbase API `nav_price_updated_at` to the second: the API value is the feed value.
- These are 24/5 **Total Return Value** feeds (underlying equity price x multiplier, dividends/corporate actions included), 0.5% deviation threshold, 24 h heartbeat. They do not publish while markets are closed, so the Friday close is carried through the weekend.
- Note: separate Chainlink 24/7 smoothed feeds for NVDA/TSLA/GOOGL reportedly exist (priced off perpetual futures during off-hours). They were **not** read or verified here; the gap table uses the 24/5 NAV feeds only, which are the feeds the Coinbase API mirrors.

## 3. Aerodrome DEX price on Base

### Method

Token contract addresses were taken from the Coinbase API (section 1), not guessed. Prices were fetched from the public DexScreener API and filtered to Aerodrome pairs:

```bash
curl -sS -m 30 'https://api.dexscreener.com/latest/dex/tokens/0xb20000000000000000000078ee7ce2fE4908108C' -o research/dexscreener-nvdac.json
curl -sS -m 30 'https://api.dexscreener.com/latest/dex/tokens/0xb2000000000000000000001e800a7f5189430cD0' -o research/dexscreener-tslac.json
# fetched 13:40:01-02 WIB
```

DexScreener labels Aerodrome's concentrated-liquidity pools `aero` (Slipstream) and its v2 pools `aerodrome`. Headline price below uses the highest-liquidity Aerodrome USDC pool (`aero`).

### NVDAc pairs (30 pairs found; Aerodrome ones)

| DEX (DexScreener label) | Pair | Pair address | priceUsd | Liquidity (USD) | Vol 24h (USD) | Chg 24h |
|---|---|---|---|---|---|---|
| aero (Slipstream) | NVDAc/USDC | `0xF668e21993f0ACd7ab00BB1cFbAeD0df28A3C8EC` | **134.26** | 2,358,466 | 28,389,529 | -6.99% |
| aero (Slipstream) | NVDAc/WETH | `0xCe56168C09f4B7FCa30523822C48008705C01156` | 134.29 | 228,280 | 11,174,306 | -6.46% |
| aerodrome (v2) | NVDAc/USDC | `0x853F5f1B92b16714Fe6CDA67CAad0856B83C7ab9` | 134.31 | 255,843 | 14,659 | -6.84% |
| aerodrome (v2) | NVDAc/WETH | `0x20E5fAd2661Ee9Eb0c04824524030AF31943B62D` | 134.31 | 14,479 | 557,396 | -6.50% |

An earlier print at 13:39:56 WIB showed the same Slipstream NVDAc/USDC pool at 134.28 (priceNative 134.2860); it printed 134.26 seconds later. DEX prices move tick by tick; the 13:40:02 fetch is the canonical snapshot.

### TSLAc pairs (11 pairs found; Aerodrome ones)

| DEX (DexScreener label) | Pair | Pair address | priceUsd | Liquidity (USD) | Vol 24h (USD) | Chg 24h |
|---|---|---|---|---|---|---|
| aero (Slipstream) | TSLAc/USDC | `0x7A33000372f3F028f074182CCb9d16cBEEfBF920` | **408.90** | 126,333 | 5,254,601 | -1.37% |
| aerodrome (v2) | TSLAc/USDC | `0x469337fDcc5E8f38e2E4B670B04F57865D13a7BB` | 408.92 | 30,127 | 14,671 | -1.37% |

For context, the top Uniswap v4 TSLAc/USDC pool printed 409.22 at 13:39:56 WIB (liquidity only $44,469), so the Aerodrome price is not an outlier; venues cluster within ~0.1% of each other.

### Cross-checks

- B20 Onchain Registry from the task brief, `0x3f3E8cf41cdd3b1D118c16471aB0113DfDDd5CaD`: `cast code` returns deployed bytecode (`0x60806040...`), i.e. the address exists on Base mainnet. The token contracts themselves return `0xef` from `cast code`, consistent with B20 native precompiles (no regular bytecode).
- The two Aerodrome v2 pairs return `token0() = 0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913` (USDC) and `token1()` = the NVDAc/TSLAc token address, confirming the pair composition on-chain.
- **Failed cross-check (recorded honestly):** a direct on-chain reserve/price read failed. `getReserves()` on both v2 pairs reverted (`execution reverted`, error code 3), and `slot0()` on the Slipstream pairs failed ABI decoding (wrong return tuple for these pools). No independent on-chain quote was obtained; the DEX price therefore rests on DexScreener's indexed pool data, with pair addresses verified as above. The Aerodrome API itself was not used (no keyless public price endpoint confirmed in this check).

## 4. DEX/NAV gap

Computed in Python from the verified numbers above (DEX snapshot 13:40:01-02 WIB, NAV frozen Friday close):

```
NVDA: DEX 134.26, NAV 134.07948788, diff +0.18051212, gap +0.1346%
TSLA: DEX 408.90, NAV 405.884, diff +3.016, gap +0.7431%
```

| Ticker | NAV | DEX price | Gap % |
|---|---|---|---|
| NVDAc | 134.07948788 | 134.26 | **+0.13%** |
| TSLAc | 405.884 | 408.90 | **+0.74%** |

### Why a gap can exist (structural reason)

- **NAV is 24/5, DEX is 24/7.** The Chainlink NAV feed only updates during US equity market hours (24/5 session) and freezes at the last close on weekends/holidays. The DEX pools keep trading around the clock, so the DEX price keeps moving on weekend order flow, crypto-market sentiment, and Friday after-hours news while NAV stands still.
- On this Saturday check, both DEX prices sit **above** Friday's frozen NAV. That does not by itself prove mispricing: the NAV is ~7.5 hours stale, and Friday's session itself was sharply down (NVDAc -6.99% / TSLAc -1.37% over 24h on DexScreener), so weekend DEX flow may partly reflect a bounce, thin weekend liquidity, or noise. The gap is only "real" arbitrage if it persists after NAV resumes updating on Monday (or against the 24/7 smoothed feed, which was not verified here).
- Secondary contributors: DEX price is a marginal pool price (slippage, pool depth; TSLAc's Aerodrome liquidity is only ~$126k vs NVDAc's ~$2.36M, so TSLA's larger +0.74% gap is consistent with thinner liquidity), while NAV is a total-return reference value (price x multiplier) that excludes DEX microstructure. Chainlink's 0.5% deviation threshold also means NAV can lag the underlying by up to ~0.5% even during market hours.
- Note the asymmetry: NVDA's gap (+0.13%) is inside Chainlink's 0.5% deviation band and could be pure oracle lag/noise; TSLA's (+0.74%) is outside it, but the NAV is frozen, so the band does not apply the same way on a weekend.

## Caveats and limits

1. **DEX prices are a moving snapshot.** NVDAc moved 134.28 -> 134.26 within ~6 seconds. Recompute the gap from a fresh fetch before using it for any trade or demo; the numbers above are only valid for 13:40 WIB, Dec 5 2026.
2. **DexScreener `priceUsd` is rounded to 2 decimals**, so the gap carries roughly +/-0.004% rounding error.
3. **NAV is stale by construction on weekends.** The +0.13% / +0.74% gaps measure "live DEX vs Friday close", not "DEX vs live fair value".
4. **No Aerodrome API was used** (DexScreener aggregates Aerodrome pools). A direct Aerodrome quoter call would be a useful second DEX source for the demo.
5. **24/7 Chainlink smoothed feeds** for NVDA/TSLA were not verified in this check; if the hackathon needs a weekend-fresh oracle, those feeds (reportedly separate proxies) should be read on-chain and compared before relying on them.
6. All checks were read-only against public endpoints from this VM. Nothing was invented: every number above traces to a command output in this file.
