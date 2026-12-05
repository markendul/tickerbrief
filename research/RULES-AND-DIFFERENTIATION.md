# Base Stocks Maxxing Season - Rules and Differentiation

**Checked:** 5 December 2026, ~13:39 WIB (06:39 UTC), by research subagent.
**Sources fetched directly:**
- https://base.org/stocksmaxxing (campaign page; text fetch + raw HTML via curl)
- https://base.org/stocksmaxxing/rules (official rules, all 342 lines read)
- https://github.com/phee24/stocksentinel (README, fetched 5 Dec 2026)
- Web search for judging criteria and for the name "TickerDesk"

**Scope note:** No accounts were created, nothing was posted, no form was filled in. Facts below are only what the fetched pages actually said. Where a fact could not be verified on an official page, that is stated plainly instead of filled in.

---

## 1. Campaign overview (official)

- Sponsor: Coinbase Technologies, Inc. ("Base").
- Quest Period: **November 5, 2026 to December 12, 2026**. "All submissions must be received during the Quest Period to be eligible." All times UTC unless the Quest Page says otherwise.
- Timeline on the campaign page: Nov 5 applications open; Nov 6-13 brainstorm with partners; Nov 13-Dec 12 build and launch; Dec 12 submit your project; then prizes / winners announced.
- "Build the next generation of tokenized stock products on Base. 1 Month - $100,000+ in Rewards - Nov 5 to Dec 12"
- Who can enter: "Build something new, or grow a project that's already live. For teams building new tokenized stock products or adding stock-linked features to live projects."
  - "Ship a new tokenized-stock product on Base: an app, agent, community, or financial tool. Launching a token is optional."
  - "Launched a token between August 5 and November 4? Ship a new stock-linked product or feature during the season to be eligible."
  - FAQ: "Any teams that have previously launched tokens are not eligible by default. Teams must ship a demonstrable stock-linked product or feature during the campaign. A relaunch does not reset the token's original launch date."

## 2. (a) Agentic Stock Finance track requirements

The rules list three tracks, judged and awarded separately:

> "The Quest consists of the following three (3) tracks: 1. Meme and Community Economies, 2. Agentic Stock Finance, 3. Programmable Stock Markets. Each Track is judged and awarded separately, and Submissions in a Track compete only against other Submissions in that Track."

The campaign page's entire published description of the Agentic Stock Finance track is one sentence:

> "Build agents that research, earn or trade around tokenized stocks in novel ways."

There is **no more detailed "Show us" / example-ideas / per-track requirements text for this track in the fetched campaign page** (neither in the text fetch nor in the raw HTML served on 5 Dec 2026). The rules say each Track Section on the Quest Page "describes the Track, gives any example ideas and 'Show us' guidance, and sets out the prizes for that Track" and that the Quest Page including every Track Section "is part of these Official Rules" - but as fetched, the track cards contain only the one-sentence description and the prize total. Treat any more specific track requirement as **unverified** until the live page is re-checked in a real browser.

What a project must do / show, from the rules (applies to all tracks):

1. "be built on, or meaningfully integrate with, the Base network, and fit the Track entered as described in that Track's Track Section"
2. "be the original work of the Entrant or Team" (pre-existing code/products the entrant owns may be used; existing live products extended during the Quest Period are allowed "as long as the Submission Form clearly describes what was built during the Quest Period"; open-source components under their licenses)
3. Not infringe IP/privacy/publicity rights; no malware or obscene/hateful/defamatory/harassing/discriminatory material; no unnecessary personal information.
4. "comply with all applicable laws and regulations, including laws on securities, commodities, derivatives, lending, consumer protection, money transmission, gaming, prediction markets, sanctions, and data protection"
5. "not misrepresent any relationship with, or endorsement by, Sponsor, any Partner, any issuer of a tokenized asset, or any public company whose stock is referenced. Submissions must not claim to give rights in an underlying public company (such as voting rights) that the relevant asset does not provide."
6. "Builders are responsible for their own compliance. Teams are solely responsible for their own legal and regulatory compliance, including any license required to offer lending, derivatives, structured products, prediction markets, or market infrastructure where they operate."
7. One submission per entrant/team per track, unless the Quest Page says otherwise. A single project may be entered in more than one track only if the Quest Page allows it, and "a single project may win a prize in only one Track, unless the Quest Page says otherwise."
8. "If fewer than three (3) eligible Submissions are received in a Track, Sponsor may award fewer prizes in that Track than the number posted in its Track Section."

For our project, the fit is direct: an agent that *researches* tokenized stocks is literally one of the three verbs in the track description ("research, earn or trade"). No trade execution is needed to fit the track.

## 3. (b) Prize pool split per track

From the campaign page (fetched 5 Dec 2026):

| Track | Base prize pool | Partners listed |
|---|---|---|
| Meme and Community Economies | **$61,000** | 9 partners |
| Agentic Stock Finance | **$21,000** | 3 partners |
| Programmable Stock Markets | **$23,000** | 4 partners |

- "Each track has a Base prize pool. Launchpad partners add their own prizes, incentives, and other support on top."
- Total: "$100,000+ in Rewards". The campaign FAQ breaks the total down differently: "The total includes: - $50,000 in Base-track prizes. - $48,000 across partner prizes. - $6,000 for the community-voted build-in-public award." Note the inconsistency: the three track pools on the same page sum to $105,000, which does not match the FAQ's "$50,000 in Base-track prizes". **Do not quote a per-track figure as settled without re-checking the live page; the $21,000 Agentic figure is what the track card itself shows.**
- Build-in-public award: $6,000, community-voted. "Share your journey on X throughout the season and tag @buildonbase. The community votes for the winning team under the published voting rules. The winner receives $6,000, included in the campaign's $100,000+ total rewards."
- **Per-place split (1st/2nd/3rd) within the Agentic track: NOT published on the pages fetched.** Neither the campaign page nor the rules state how the $21,000 is divided or how many winners the track has. The rules only say prizes (number, amount, form of payment) "are set out in that Track's Track Section" - as fetched, the Track Section shows only the $21,000 total. **Unverified; do not invent a split.**
- Prizes are stated in USD and, unless the Quest Page says otherwise, "paid in USDC on the Base network". Delivery "normally within thirty (30) days after verification is complete", to a wallet address the winner provides. Prizes are non-transferable; winners are responsible for taxes. "A prize does not represent an investment in, or a grant of equity in, any project."
- Partner tracks: prizes are funded and awarded by the applicable Partner, who is solely responsible for delivering them; a submission may win both a Track prize and a Partner Track prize unless the Quest Page says otherwise.

## 4. (c) Submission steps

From the Official Rules, Section 5 ("How to Enter"), all of the following during the Quest Period:

> "1. Publish a public post on X (formerly Twitter) that includes a video demo of the project (for example, a Loom recording) explaining how it works, and that tags @buildonbase. The Quest Page may require other tags or content.
> 2. Complete and submit the official submission form linked on the Quest Page (the 'Submission Form'), including a link to the X post, the Track(s) entered, and any other information the form requests.
> 3. Meet any other requirements posted in the Track Section for each Track entered."

- "A Submission is not complete until Sponsor receives the Submission Form."
- Campaign FAQ confirms: "Share a Loom demo on X and tag @buildonbase, then complete the submission form by 11:59 PM UTC on December 12, 2026. Didn't register? You can still submit."
- **Deadline: 11:59 PM UTC, December 12, 2026.**
- Caution on secondary sources: several news articles from Nov 6-7, 2026 (Crypto Briefing and syndicated copies) state a December 5 submission deadline. That was the original date; the official pages as fetched on Dec 5 state December 12. Trust the official pages.
- The "Apply Now" button on the campaign page links to a Google Docs form (registration); the submission form itself is linked on the Quest Page. The form URL was not opened and no form was filled in for this research.

## 5. (d) Eligibility notes

Verified on the official rules / campaign page:

- **18+:** "The Quest is open to individuals who are 18 years of age or older at the time of entry and are not residents of any countries or regions sanctioned by the U.S. Office of Foreign Assets Control (OFAC)." Campaign page: "Participants must be 18 or older."
- **Solo allowed:** "Entrants may enter as individuals or as teams of up to five (5) individuals." Each team names one Team Representative; any prize is paid to the Team Representative.
- **Indonesia eligible: NOT explicitly confirmed on the official pages.** Indonesia is not named anywhere in the rules or campaign page. The only geographic exclusion stated is OFAC-sanctioned countries/regions, and Indonesia is not an OFAC-sanctioned country. So eligibility is *consistent with* the rules as written, but there is no sentence saying "Indonesia is eligible". Also: "Prizes will not be awarded to anyone in a jurisdiction where receiving them is prohibited." Do not claim an explicit confirmation that does not exist.
- **No purchase required:** "NO PURCHASE OR PAYMENT NECESSARY TO ENTER OR WIN. A PURCHASE OR PAYMENT WILL NOT INCREASE YOUR CHANCES OF WINNING. THIS IS A SKILL-BASED CONTEST." And: "No purchase, transaction, wallet funding, token holding, or payment of any kind is required to enter."
- **Testnet OK:** "If deploying to Base or testing a project requires network (gas) fees, Entrants may use a Base testnet. Testnet Submissions will not be judged less favorably because they were built on testnet."
- **US trading out of scope:** Campaign FAQ: "projects that enable trading for US users are not eligible." Our project does no trading at all, so this is not a risk for us; note it anyway in the submission (research only, no execution, no US-user trading feature).
- **Other exclusions:** Employees/representatives/agents of Base and their immediate family/household members are not eligible. "Submissions made through automated means, multiple accounts, or identities other than the Entrant's own are void. Each Entrant must use the same identity throughout the Quest."
- Winners are subject to identity verification and applicable tax obligations.

## 6. (e) Judging criteria percentages

**Not stated on the official pages as fetched.** The rules say only:

> "The judges will score each Submission against the criteria included on the Quest Page, weighted equally unless the Quest Page sets different weights (the 'Judging Criteria')."

The campaign page as fetched on 5 Dec 2026 does **not** display judging criteria or weights (no "Traction", "Product quality" or percentage text appears in the fetched page or its raw HTML).

The 50/25/25 split is reported only by secondary coverage and should be treated as **unverified against the official source**:

- Crypto Briefing (Nov 6, 2026) and syndicated copies: "Half of each project's score, 50%, comes from traction, defined as real onchain usage. Product quality accounts for 25%, and public build activity makes up the remaining 25%." GrantScope repeats the same split.
- These same articles also state the outdated Dec 5 deadline, so they reflect the campaign as launched, not necessarily as it stands now. **Do not present 50/25/25 as an official fact in the submission; re-verify on the live campaign page before citing it.**
- Implication if the split is real: traction (real onchain usage) would be half the score, which is a headwind for a pure research/read-only agent. Mitigation is to anchor every report onchain (e.g. digest hashes on Base Sepolia, as StockSentinel does with SignalLog) so the agent's work is verifiable onchain activity, and to build in public.

## 7. (f) What winners must provide within 7 days

Official Rules, Section 9 ("Winner Notification and Verification"):

> "Potential winners will be notified by email, X direct message, or another contact method provided in the Submission Form. Potential winners must respond, and provide the information Sponsor requests, within seven (7) days of the first notification attempt."

That information "may include: proof of identity, age, and residence; identity verification and sanctions screening; a completed IRS Form W-9 or W-8 (or a local equivalent); a compatible digital asset wallet address; and a signed declaration of eligibility, liability release, and (where lawful) publicity release (together, the 'Winner Documents')."

> "A potential winner forfeits the prize, and an alternate winner may be chosen based on the judges' scores, if the potential winner: cannot be reached; does not respond or return the Winner Documents on time; fails verification; is found ineligible; or declines the prize. If a Team wins, every Team member may be required to complete verification."

## 8. Other rules worth knowing

- Sponsor may cancel, suspend, or modify the Quest if fraud, technical failure, or a change in law/regulatory guidance impairs it.
- Entrants keep ownership of submissions; entering grants Base/affiliates/partners a non-exclusive, worldwide, royalty-free license for the Quest length plus 2 years to use/reproduce/display the submission's *public materials* (X post, demo video, name, logo, descriptions) to administer, judge, promote, and report on the Quest. It "does not include any right to commercialize the Entrant's underlying code or product."
- Disputes: binding arbitration under California law, with class-action and jury-trial waivers (Section 15 + Appendix 1).
- "Changes. Dates, reward amounts, partner participation, and judging criteria may change. Coinbase and Base may modify, suspend, or cancel the campaign in whole or in part where permitted."

---

## 9. StockSentinel - what it is

Repo: https://github.com/phee24/stocksentinel (public, created 2026-11-21, 1 commit, 0 stars at time of check). Self-described entry for the same competition, same track:

> "**An autonomous watchdog agent for tokenized stocks (B20) on Base.** Entry for **Base Stocks Maxxing Season - Track: Agentic Stock Finance** (Base Builder Quest, Coinbase Technologies)."

The problem it states:

> "Tokenized stocks on Base trade **24/7** on DEXes, but their official NAV (Chainlink) follows the underlying equity market **24/5** and *freezes during corporate actions*. Holders are blind to two things: 1. **Dislocations** - the DEX price drifting away from NAV outside market hours. 2. **Corporate actions** - splits/dividends that change each token's redemption `multiplier`, sometimes scheduled onchain days in advance. StockSentinel watches both, around the clock, and publishes what it finds."

What it does:

- Syncs the full Coinbase tokenized-stock universe from the official Tokenized Stocks API (public, no key).
- Reads Chainlink NAV feeds on Base mainnet and detects stale/frozen feeds.
- Compares Aerodrome DEX prices vs NAV (deepest classic/Slipstream pool per token, priced from onchain reserves / slot0) into premium/discount signals.
- Corporate-action radar, three layers: snapshot diffs (multiplier changes, NAV-freeze transitions, new listings, supply tracking); an onchain ERC-8056 event radar scanning every monitored B20 token's logs for `UIMultiplierUpdated` / `UIMultiplierUpdateCancelled` / issuer `Announcement` events (dedup + progress in `data/radar-state.json`); and pending-schedule polling of `newUIMultiplier()` / `effectiveAt()`.
- Publishes a machine-readable signal feed (JSON), a daily brief (Markdown), and a static dashboard (single self-contained HTML regenerated every cycle, mirrored to GitHub Pages); snapshots kept as a time series in `data/`.
- Per-token reports: `npm run token -- NVDA` builds a one-ticker Markdown report (current state, dislocation history, multiplier history, recent snapshots) from the stored time series.
- Anchors a daily digest hash on Base Sepolia via `SignalLog` (with an ERC-8021 Builder Code suffix) so the agent's research activity is verifiable onchain. Wiring complete; first live anchor was pending faucet funding of the project testnet wallet at time of check.
- "Research/monitoring only. **No trading is executed for anyone.**"
- Live catches cited: MSTRc at a -3.8% discount to NAV on Aerodrome while Chainlink NAV was frozen for the weekend; the SNDK 1-to-8 multiplier split recorded onchain via ERC-8056 (block 59674150, announced ~19 hours before its 2026-11-20T05:00Z effective time).
- Architecture: `src/api/` (Tokenized Stocks API client); `src/chain/` (onchain readers: Chainlink feeds, B20 tokens, Aerodrome pools, ERC-8056 event radar); `src/engine/` (dislocation engine, corporate-action radar diff layer); `src/report/` (signal feed, daily brief, static dashboard, per-token report); `src/anchor/` (Base Sepolia digest anchoring, `signalLog.ts`, deploy script); `contracts/SignalLog.sol` (attestation contract, testnet); `data/` (snapshots, feeds, briefs, reports, dashboard, radar/anchor state). Status at check: Phase 2 (D4, D6, D7, D8) complete 2026-11-21; D7 anchor code complete but funding-blocked; soak run running as a systemd service on 10-minute cycles; 24 unit tests passing.

## 10. Differentiation statement - our project vs StockSentinel

**Differentiation statement (for the submission and demo):**

> StockSentinel is a watchdog: it monitors prices against NAV around the clock and raises signals when something moves. TickerDesk is not a watchdog. It is an AI research analyst for tokenized stocks on Base: you ask it about a ticker and it writes you a readable analyst brief - a verdict, the key facts with sources, the risks, and what to watch next - grounded in the same onchain data (Chainlink NAV, DEX prices, corporate actions, supply and multipliers), but answering "what does this mean?" instead of "did something move?". No monitoring loop, no alerts, no signals feed, no dashboard of dislocations, and no trade execution. The output is the report itself: a human-readable brief a holder can act on, with every claim traceable to its source, and a digest hash anchored on Base Sepolia so each brief is verifiable onchain.

Key contrasts:

| | StockSentinel | Our project (TickerDesk) |
|---|---|---|
| Job | Watchdog / monitoring | Research analyst / brief writer |
| Trigger | Continuous 10-min cycles, price vs NAV | On-demand question about a ticker |
| Output | Signal feed (JSON), daily brief, dashboard, alerts | Analyst report/brief: verdict, key facts, risks, what to watch |
| Core question | "Did the price dislocate / did a corporate action happen?" | "What does this mean for this stock, and what should I watch?" |
| Signals/alerts | Yes, the whole point | No |
| Trade execution | No | No |
| Onchain anchor | Daily digest hash on Base Sepolia (SignalLog) | Same pattern: per-brief digest hash on Base Sepolia |
| Shared data layer | Chainlink NAV, Aerodrome DEX prices, B20 multipliers, Tokenized Stocks API | Same public sources, different product on top |

Notes for the build:

- The closest competing entry found in a third-party map of the track is B20 Watchtower ("pay per call via x402 for an analyst report that compares Base tokenized-stock prices with Chainlink NAV and flags stale feeds") - i.e. other entrants are converging on NAV-vs-price reports. Our brief must go beyond NAV comparison: valuation context, earnings/catalysts, risks, and "what to watch" are what make it an analyst rather than a NAV checker. Keep the verdict clearly framed as research/education, not investment advice, and never claim rights in the underlying company (per Rule 6).
- StockSentinel's per-token report (`npm run token -- NVDA`) is the nearest overlap in form (a one-ticker Markdown report). Differentiate on content: narrative verdict + risks + watchlist, sourced and cited, rather than a state/history dump.

## 11. Project name check - "TickerDesk"

**"TickerDesk" is taken / confusingly in use. Do not use it as-is.**

- **tickerdesk.io is a live stock-research product.** Search results show `tickerdesk.io/reports/smid_setup_2026-10-27_1615.pdf` - "SMID SETUP BUILDER, Pre-Breakout VCP Watchlist, Qullamaggie Methodology", dated October 27, 2026, with per-ticker setup grades, pivots, catalysts and risk notes. It is an active, same-domain (stock research reports) product under exactly this name.
- A separate, similarly named product also exists: "TickerBase: Stock Research" (App Store), a stock research app with financials, DCF, screener and an AI assistant ("Athena").
- No result tied the name "TickerDesk" to a Base Stocks Maxxing entry specifically, but the name collision is with a live stock-research product, which is worse than a track collision: it creates brand confusion in exactly our category and weakens originality claims in the submission.
- **Suggested replacement: "TickerBrief".** Keeps the ticker + desk/brief idea, matches the product (briefs), and no conflicting product surfaced in the searches run. Alternatives if that also collides on re-check: "BriefDesk", "AnalystDesk", "The Ticker Brief". Re-verify the chosen name with one more web search before putting it in the submission.

---

## 12. Open / unverified items (do not present as fact)

1. Per-place prize split inside the $21,000 Agentic pool (1st/2nd/3rd amounts, number of winners) - not on the fetched official pages.
2. Judging criteria percentages (50% traction / 25% product quality / 25% public build) - secondary sources only; not on the fetched official pages.
3. Any detailed "Show us" requirements for the Agentic track beyond the one-sentence description - not in the fetched page; the live page may render more in a browser.
4. Indonesia eligibility - not named in the rules; only OFAC-sanctioned regions are excluded.
5. The FAQ's "$50,000 in Base-track prizes" vs the track cards summing to $105,000 - inconsistent on the official page itself.
6. Winner announcement date - the campaign timeline says only "Prizes / Winners announced" after Dec 12, with no date given on the fetched pages.
