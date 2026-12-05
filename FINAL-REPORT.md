# FINAL REPORT - TickerBrief (Base Stocks Maxxing Season, Agentic Stock Finance)

Built: Dec 5, 2026. Submission deadline: **Dec 12, 2026, 11:59 PM UTC**.

## What was built

**TickerBrief** - an AI research analyst agent for tokenized stocks on Base. On demand
(`report <TICKER>`) or daily (`brief`), it fetches live data, compares the Aerodrome DEX
price on Base with the Chainlink NAV, checks whether the NAV feed is fresh or stale, notes
corporate actions, and writes a short analyst report: verdict (bullish / bearish / neutral
with reasons), key facts with sources, risks, and what to watch next. Output is written
research, not monitoring alerts and not trading signals. No trade execution, no payments,
no wallet, no on-chain writes.

## Differentiation from StockSentinel

StockSentinel (github.com/phee24/stocksentinel) is a watchdog: it monitors DEX prices vs
Chainlink NAV around the clock, detects dislocation and corporate actions, and publishes
on-chain signals (SignalLog). TickerBrief is a different kind of agent: a research analyst
that answers "what does this mean?" in a readable report. No monitoring loop, no alerts,
no signals feed, no trade execution. (Name check: "TickerDesk" was rejected - tickerdesk.io
is a live stock-research product; "TickerBrief" was verified free of any product by that
name in this track.)

## Links

- Local git repo: `~/workspace/stocks-maxxing/` (commits: `fd64060` + video/docs commit; see `git log`)
- GitHub repo: NOT YET CREATED - `gh` is not authenticated in this VM. Push instructions are in
  `README.md` and `SUBMISSION-CHECKLIST.md`. Intended URL: https://github.com/markendul/tickerbrief
- Demo video: `demo-video.mp4` - 87.07 s, 1280x720, H.264 + AAC, 2.8 MB. Sources in `video/`.
- X post draft: `X-POST-DRAFT.md` (draft only - not posted)
- Submission checklist: `SUBMISSION-CHECKLIST.md` (all form fields pre-filled)
- Agent: `agent/tickerbrief.py` (Python 3.12, stdlib only, no paid deps)
- Research: `research/RULES-AND-DIFFERENTIATION.md`, `research/LIVE-DATA.md`

## Evidence - live checks (all run from this VM, Dec 5, 2026)

| Check | Time (WIB) | Result |
|---|---|---|
| Coinbase Tokenized Stocks API | 13:39–13:40 | HTTP 200; NVDA NAV $134.07948788, TSLA NAV $405.884 |
| Chainlink NAV feeds on Base mainnet (via `cast`, block 66312090) | 13:39–13:40 | NVDA feed `0x04689a…8513`, TSLA feed `0xFaf86…DCb4`; values matched API to the second |
| Aerodrome DEX prices (DexScreener, verified pools) | 13:40 | NVDA $134.26, TSLA $408.90 |
| `report NVDA` | 13:42:24 | NAV $134.07948788 (frozen Fri Dec 4 23:01:48 UTC), DEX $134.24, gap +0.12%, Neutral |
| `report TSLA` | 13:42:38 | NAV $405.884 (frozen Fri Dec 4 23:10:36 UTC), DEX $408.94, gap +0.75%, Neutral |
| `brief` (NVDA/TSLA/AAPL/MSFT) | 13:42:42 | All Neutral; AAPL +0.05%, MSFT +0.18%; all Chainlink cross-checks +0.0000% |
| Fresh runs for the video | 13:43:46 / 13:43:51 | NVDA DEX $134.24, gap +0.12%; TSLA DEX $408.96, gap +0.76%; both Neutral |

Real reports saved in `reports/` (5 files, timestamped). NAV was frozen as expected - Saturday,
markets closed; the agent labels every gap "DEX vs frozen Friday NAV". Direct on-chain DEX
quoting failed during research (`getReserves` reverted, `slot0` ABI decode failed), so DEX prices
come from DexScreener on verified Aerodrome pool addresses; this is documented in the code and README.

## Video audit (all PASS)

- Transcription check: faster-whisper transcript of the full voiceover matches the script and the
  live runs; only ASR renderings differ ("chain link" = Chainlink, "decks" = DEX, "arrow drum" =
  Aerodrome). The closing "TickerBrief." was confirmed spoken via a base-model re-check.
- Frame inspection: 9 frames extracted, 7 inspected - readable, no typos, no overflow. Two defects
  found and fixed before delivery (ticker-tape/footer overlap; gap-bar marker scaling).
- Number verification: every on-screen figure cross-checked against the fresh live reports and the
  research files; no figure invented. On-screen text, voiceover, and data all agree.
- Caveats: voiceover is a generic system TTS voice; the terminal scene is an animated re-render of
  genuine captured output (verbatim lines), not a screen recording.

## Track facts (verified Dec 5, 2026 from base.org/stocksmaxxing and /rules)

- Agentic Stock Finance prize: $21,000; total pool $100,000+. Per-place split inside the $21,000
  is not published on official pages.
- Submission: public X post with video demo tagging @buildonbase, then the official Apply form.
- Eligibility: 18+, solo allowed (teams max 5), no purchase required, testnet judged no less
  favorably, projects enabling trading for US users are ineligible. Indonesia is not named; only
  OFAC-sanctioned regions are excluded.
- Judging percentages (50% traction / 25% product / 25% public build) appear only in secondary
  coverage, NOT on the fetched official pages - treat as unverified.
- If you win: identity/age/residency proof, verification + sanctions screening, IRS W-8BEN,
  wallet address, signed declaration - within 7 days of first notification or forfeited.

## What is left for the user

1. `gh auth login`, then create the public repo and push (`gh repo create tickerbrief --public --source=. --remote=origin --push`).
2. Post on X from @EndulMark with the video attached, using `X-POST-DRAFT.md`.
3. Fill the Apply form on https://base.org/stocksmaxxing with `SUBMISSION-CHECKLIST.md` and submit
   before **Dec 12, 2026, 11:59 PM UTC**.
4. Optional (not required): re-run `report`/`brief` on a weekday when NAV is live, for fresher
   numbers in any follow-up build-in-public post.
