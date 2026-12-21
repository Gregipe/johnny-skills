---
name: family-financial-planning
description: "Use when Greg's family SWP plan or planner page comes up."
version: 1.0.0
author: Johnny
license: MIT
metadata:
  hermes:
    tags: [finance, swp, mutual-funds, portfolio, family, planner]
    category: productivity
---

# Family Financial Planning (Greg)

Covers Greg's family investment plan (SWP income machine) and the planner HTML that models
it. Load when he asks about the plan, the four funds, additional capital deployment, or
wants the planner edited/verified.

## Plan of record (Nov 2026 analysis)

- Today's portfolio ₹1.31 Cr: Kotak Arbitrage ₹40.65L (92,921u, ~6.7%), Parag Parikh Flexi
  Cap ₹44.26L (46,736u, XIRR 6.27%), Quant Small Cap ₹45.60L (14,690u, XIRR 11.01%).
- Final plan ₹3.16 Cr (₹70L fresh into arbitrage + ~₹18.5L losing-stock rotation into PP):
  Arbitrage ₹1.11 Cr (35%), PP ₹62.8L (20%), Quant ₹45.6L (14%), ETFs ₹32.7L (10%), direct
  winners ₹64.2L (20%). Three automated SWPs — arb ₹61,800/mo @6.7%, PP ₹31,400/mo @6%,
  Quant @5% ₹19,000/mo = ₹1.12L/mo hands-free; dividends (~₹34K/yr) + one December winners
  trim (~₹4.2L/yr) close the gap to ₹1.5L/mo. Blended 8.8%, withdraw 5.7%.
- Three deploy options for NEW capital (% split): Balanced (a) Arb 38 / PP 34 / Small Cap 28;
  High Alpha (b) Arb 25 / PP 32 / Small Cap 35 / Momentum 8; Income Max (c) Arb 50 / PP 35 /
  Small Cap 15.
- Deeper detail lives on the server: `johnny-kb/thesis/portfolio-swp-analysis-2026-11.md`
  (holdings map, every lot, replays, stress test) and the Nov 20–21 WhatsApp planning
  session @session:johnny/20261017_124034_9b6d5364 (messages ~4811–5150; imported into the
  local DB Dec 2026, so the link resolves on the Mac).

### Plan of record — Dec 2026 update: full de-equitization (supersedes the Nov target shape)

- Greg's direction (19–21 Dec 2026): exit the ENTIRE ₹1.16 Cr direct-equity book (42
  positions) into a Stability Ladder — arbitrage / gold ETF (GoldBeES) / REITs / equity
  savings — phased for tax: Phase 0 = 11 sells Dec 2026 (~₹46L, net +₹1.05L, zero tax);
  FY28 tranches Apr/Jul/Oct 2027 (~₹32L / ~₹23L / ~₹15L, total tax ≈ ₹2.77L, exemption
  consumed in T1). End-state: 36% equity (PPFCF ₹44.8L + Quant ₹45.1L) / 64% stable
  (Arb ~₹96L, Gold ~₹26L, REITs ~₹20L, ESF ~₹15L). Ladder default split 48/22/17/13,
  editable by Greg in-page.
- Income-only SWP rule (Dec 2026): register 3 SWPs Jan 2027 sized on TODAY's corpus
  (Arb ₹22.8K + PP ₹22.4K + Quant ₹18.8K ≈ ₹64K/mo) and revise the arb leg after each
  tranche (Feb ₹35.1K → May ₹43.7K → Aug ₹49.8K → Nov ₹53.8K); corpus never erodes.
- New page: `/Users/greg/Personal/family-swp-command-center.html` — 2 tabs: Tab 1 iframes
  the planner; Tab 2 = action calendar (every sell/deploy/SWP revision, Dec 2026 → Oct 2027;
  checkboxes persist via localStorage) + additional-capital slider with 4 presets incl.
  editable Stability Ladder. Served on local + VPS dashboards; the iframe src is RELATIVE,
  so `family-swp-command-center.html` and `family-swp-planner.html` must ship together.
- Gold: no new SGB tranches since Feb 2024, and secondary-market SGB buyers lost the
  maturity capital-gains exemption from FY27 → gold exposure defaults to GoldBeES ETF
  (12.5% LTCG). Debt/bond funds stay off the table (slab-taxed since Apr 2023).
- REITs: Brookfield (~7.2% yield) / Embassy / Nexus / Mindspace, split 41/23/20/16;
  quarterly payouts reinvested into arbitrage.

## The planner page

- File: `/Users/greg/Personal/family-swp-planner.html` — single self-contained HTML, no
  build step. It moved once from `~/`; edit ONLY this path, never a stale copy. Backup
  first: `cp file file.bak-$(date +%Y%m%d)`.
- Structure: hero → KPI strip → deploy-additional-capital panel (one 0–4 Cr slider +
  Balanced/High Alpha/Income Max buttons + per-fund breakdown) → preset bar (today/a/b/c/
  final) → fund cards (corpus + SWP-rate sliders) → 20-yr stacked chart → option cards.
- Math invariant: EVERY number flows through
  `corpusOf(id) = (state.corpus[id] + addOf(id)) * 1e5`. Never compute payouts, projections,
  or tax from `state.corpus` directly, or the additional-capital layer is silently ignored.
- Deployment model is an ADDITIVE new-money split (`DEPLOY` map, % of the slider amount),
  not a target rebalance — rebalancing to the option's total-portfolio percentages breaks
  for small slider amounts because it would require selling existing holdings.
- Presets are absolute corpus targets: `applyPreset` must zero `state.additional` and
  re-render the deploy panel, or the slider stacks on top of preset corpuses.
- When additional > 0 the state is custom: the preset-match check in `onManualChange` must
  be guarded with `state.additional === 0`, and deploy-option/slider handlers must clear
  `activePreset` themselves.
- Verify edits in the browser, not by patch success: browser_exec →
  `file:///Users/greg/Personal/family-swp-planner.html`, click a `.deploy-option`, set the
  slider value, `dispatchEvent(new Event('input', {bubbles:true}))`, then read back
  `#deploySliderVal`, `.deploy-cell`, `#kpiCorpus`, `#kpiPayout` and check the numbers
  against hand-computed splits.

## SWP domain rules (from the Nov 2026 analysis)

- Arbitrage funds are equity-taxed: LTCG 12.5% with ₹1.25L/yr exemption → SWP effective tax
  ~0–1%. Debt funds lost indexation in Apr 2023 and are slab-taxed — never pitch debt-fund
  SWP as tax-efficient.
- Growth sleeves (small-cap, momentum) are never sold monthly — they compound untouched;
  income legs are arbitrage + Parag Parikh only. One December harvest, not monthly selling.
- For ₹1L/mo net, an arbitrage SWP needs ~₹1.8–2 Cr; a dividend portfolio needs ~₹4.3 Cr at
  4% yield. Show this side-by-side before he commits to a dividend build.
- FIFO works in his favour: oldest lots (Mar 2025) redeem first, so redemptions stay in
  LTCG territory for years.

## Portfolio review & rebalance reports

- Portfolio reviews are always full REBALANCE documents, never sell-only: three movements —
  Exit (positions to cut: XIRR + sale P&L + one-line why), Hold (each with a concrete watch
  trigger that demotes it to Exit if fired), and Buy (the deployment side: freed capital into
  the 3 funds by preset split, PLUS a re-entry watchlist where every name carries the exact
  repair condition that makes it a buy again). A report with no buy side is incomplete
  framing, not a smaller scope.
- Buy-side default while consolidating: no new direct-equity buys — the buy list is the
  funds; new entries only when a watchlist thesis repairs or a sector shift is evident.
- Standing review doc: `/Users/greg/Personal/zerodha/portfolio-rebalance-2026-12-19.html`
  (11 exits / 6 holds / re-entry watchlist). The 1st-of-month automated review, its standing
  lists, and its decision-brief format live in the `monthly-portfolio-review` skill.
