---
name: monthly-portfolio-review
description: Use for the monthly portfolio review and decision point.
---

# Monthly Portfolio Review & Financial Decision Point

Runs on the 1st of every month (server cron, profile johnny). This is a full review & rebalance brief: exits, holds, and the buy side (fund deployment + entry/re-entry candidates). READ-ONLY analysis: never place orders, never redeem funds without Greg's explicit confirmation.

## Data sources (server profile johnny)
- Live equities + Coin MFs: MCP server `kite` (tools: `mcp_kite_portfolio`, `mcp_kite_mutual_funds`, `mcp_kite_positions` as available). Read-only.
- Do NOT trust the `realised_quantity` field in kite holdings output — the hosted mapper fills it spuriously; cross-check against `mcp_kite_orders` (current-day only) or Greg's confirmation before assuming any liquidation.
- Multi-year trade history is NOT available via MCP. Full XIRR refresh needs Zerodha Console tradebook CSVs (Mac: `/Users/greg/Personal/zerodha/FY*.csv`, engine `/Users/greg/Personal/zerodha/xirr.py`). The monthly job uses live P&L + the standing lists below; only re-run XIRR when Greg supplies fresh CSVs.
- Corporate actions (bonus/split) are NOT recorded in tradebooks; when reconciling quantities, verify against announcements. Known mappings: TATAGLOBAL→TATACONSUM, ZOMATO→ETERNAL, ORIANA→ORIANA-SM, Bajaj Finance 4:1 bonus + 1:2 split, SBI Life 1:1 bonus, Lal PathLabs 1:1 bonus, Oriana 1:5 split.

## Standing framework (established 19 Dec 2026 — revise only with new evidence)
- SWP corpus: 3 funds. Real-world reference returns: Kotak Arbitrage ~6.7%, Parag Parikh Flexi Cap ~6.3%, Quant Small Cap ~11%. A holding compounding below the relevant fund benchmark weakens the SWP corpus.
- Deployment presets (of freed capital): Income Max 50/35/15 (Arbitrage/PPFCF/Quant); Balanced 38/34/28; High Alpha 25/32/35/8 (last = Momentum 30). Income Max is the SWP-engine default.
- SELL list (11, from the Dec 2026 review — mark as done once Greg confirms execution): NIFTYBEES, Muthoot Finance, Natco Pharma, DMART, Jio Financial, Can Fin Homes, Adani Green, MGL, Fusion Finance, Oriana Power, Suzlon Energy. Reasons in `/Users/greg/Personal/zerodha/portfolio-rebalance-2026-12-19.html`.
- RE-ENTRY watchlist (buy only when the thesis repairs): Suzlon (execution normalizes, margins >16%) · Natco (post-Revlimid launch slate delivers) · DMart (SSSG >10%, Ready economics) · Adani Green (net debt/EBITDA <4x).
- HOLD list (6) with watch triggers — if a trigger fires, move to sell list:
  - Zen Technologies (order-to-revenue conversion) · BEL (MoD award lag) · Aptus Value Housing (NBFC 30+ DPD, 7.1%) · Narayana Hrudayalaya (Cayman insurance repricing) · Ixigo (hotel margin burn) · Avantel (margins/working capital).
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
6. Deliver the brief: send to Greg via the WhatsApp self-chat (deliver channel of the cron job) and write it to `/root/.hermes/profiles/johnny/scratch/monthly-review/<YYYY-MM>.md` on the server.

## Pitfalls
- The VPS gateway can be down without warning — if cron shows jobs overdue, the scheduler is dead; tell Greg to `systemctl restart hermes-gateway-johnny` (agent sessions are guard-blocked from restarting it).
- Kite MCP connection can take >60s on first call after token refresh; retry once before declaring it down.
- Never present broker targets or sector calls as certainty; label them as views with the source.
- If Greg replies to the monthly brief with questions mid-month, route to this skill.
