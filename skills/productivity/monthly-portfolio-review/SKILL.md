---
name: monthly-portfolio-review
description: Use for the monthly portfolio review and decision point.
---

# Monthly Portfolio Review & Financial Decision Point

Runs on the 1st of every month (server cron, profile johnny). This is a full review & rebalance brief: exits, holds, and the buy side (fund deployment + entry/re-entry candidates). READ-ONLY analysis: never place orders, never redeem funds without Greg's explicit confirmation.

Framing rule: always present the deliverable as a full portfolio review & rebalance (exits + holds + buy side + re-entry watchlist) — never frame it as a 'sell report'; the exit list is one of three movements, not the headline.

## Data sources (server profile johnny)
- Live equities + Coin MFs: MCP server `kite` (tools: `mcp_kite_portfolio`, `mcp_kite_mutual_funds`, `mcp_kite_positions` as available). Read-only. First-run gate: kite MCP must be configured AND authenticated on the SERVER profile (the job runs there) — headless OAuth setup is in the johnny-mcp-onboarding skill (probe device flow, then `hermes mcp login kite` paste-back); tokens auto-refresh once logged in.
- Do NOT trust the `realised_quantity` field in kite holdings output — the hosted mapper fills it spuriously; cross-check against `mcp_kite_orders` (current-day only) or Greg's confirmation before assuming any liquidation.
- Multi-year trade history is NOT available via MCP. Full XIRR refresh needs Zerodha Console tradebook CSVs (Mac: `/Users/greg/Personal/zerodha/FY*.csv`, engine `/Users/greg/Personal/zerodha/xirr.py`). The monthly job uses live P&L + the standing lists below; only re-run XIRR when Greg supplies fresh CSVs.
- Corporate actions (bonus/split) are NOT recorded in tradebooks; when reconciling quantities, verify against announcements. Known mappings: TATAGLOBAL→TATACONSUM, ZOMATO→ETERNAL, ORIANA→ORIANA-SM, Bajaj Finance 4:1 bonus + 1:2 split, SBI Life 1:1 bonus, Lal PathLabs 1:1 bonus, Oriana 1:5 split.

## Standing framework (established 19 Dec 2026 — revise only with new evidence)
- SWP corpus: 3 funds. Real-world reference returns: Kotak Arbitrage ~6.7%, Parag Parikh Flexi Cap ~6.3%, Quant Small Cap ~11%. A holding compounding below the relevant fund benchmark weakens the SWP corpus.
- Deployment presets (of freed capital): Income Max 50/35/15 (Arbitrage/PPFCF/Quant); Balanced 38/34/28; High Alpha 25/32/35/8 (last = Momentum 30). Income Max is the SWP-engine default.
- PLAN OF RECORD (21 Dec 2026): full de-equitization of the ₹1.16 Cr direct-equity book into a Stability Ladder by Oct 2027. End-state: 36% equity (PPFCF + Quant only) / 64% stable (Arbitrage ~₹96L + GoldBeES ~₹26L + REITs ~₹20L + Equity Savings ~₹15L). The monthly review now tracks TRANCHE EXECUTION, not stock-level holds.
- Phase 0 (execute Dec 2026, zero tax — net gain +₹1.05L inside the exemption): NIFTYBEES, Muthoot, Natco, DMART, JioFin, CanFin, Adani Green, MGL, Fusion, Oriana, Suzlon (~₹46L). FY28 tranches: T1 Apr 2027 (~₹32L), T2 Jul 2027 (~₹23L), T3 Oct 2027 (~₹15L) — total tax ≈ ₹2.77L, exemption consumed in T1. Per-tranche name lists live in the command center (`/Users/greg/Personal/family-swp-command-center.html`, Action Calendar tab).
- Deploy defaults: Stability Ladder 48/22/17/13 (Arbitrage/GoldBeES/REITs/Equity Savings — Greg may edit the split in-page); the 3-fund presets (Income Max 50/35/15, Balanced, High Alpha) remain for capital Greg routes to funds instead.
- SWP revision schedule (income-only, corpus-preserving): register Jan 2027 (Arb ₹22.8K + PP ₹22.4K + Quant ₹18.8K/mo); revise arb leg after each tranche — Feb ₹35.1K, May ₹43.7K, Aug ₹49.8K, Nov ₹53.8K (arb corpus × 6.7%/12). PP/Quant legs stay constant. Monthly brief re-flags any missed revision.
- RE-ENTRY watchlist is retired while de-equitization runs; do not pitch new direct-equity buys — the whole book is exiting.
- Tax rules: all existing holdings are >1yr → LTCG 12.5% on net gains after ₹1.25L/yr exemption. Selling losers and NIFTYBEES together nets near-zero tax.

## Monthly workflow
1. Fetch kite holdings + mutual-fund holdings. If kite MCP is unavailable (tokens expired, auth needed), SKIP live data, say so in the brief, and use the last snapshot.
2. Build a snapshot table: name, sector, current value, P&L (₹ and %), MoM change.
3. Check each HOLD trigger; check the SELL list for anything still unexecuted (re-flag it).
4. Check the 3 fund values; note corpus total and any drift vs the SWP plan.
5. Produce the decision brief (plain text, no emoji):
   - State: portfolio total, equity vs MF split, biggest MoM movers (1 line each).
   - Moves: any new exits/triggers fired, any entry/re-entry candidates promoted from the watchlist, with 1-line reasons.
   - Decision point: the month's question for Greg — e.g. "Deploy ₹X into funds per Income Max preset? Reply CONFIRM and I'll prepare the order list" — plus any fresh entry ideas ONLY if a sector/fundamental shift is evident (do not churn).
6. Deliver the brief: the cron job's delivery channel is Telegram (the VPS WhatsApp bridge serves another profile and may not deliver). Also write the brief to `/root/.hermes/profiles/johnny/scratch/monthly-review/<YYYY-MM>.md` on the server.

## Pitfalls
- The VPS gateway can be down without warning — if cron shows jobs overdue, the scheduler is dead; tell Greg to `systemctl restart hermes-gateway-johnny` (agent sessions are guard-blocked from restarting it).
- Kite MCP connection can take >60s on first call after token refresh; retry once before declaring it down.
- Never present broker targets or sector calls as certainty; label them as views with the source.
- If Greg replies to the monthly brief with questions mid-month, route to this skill.
