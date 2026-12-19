# Equity XIRR reconciliation from Zerodha tradebook

Engine: `/Users/greg/Personal/zerodha/xirr.py` (stdlib only).

## Usage

```bash
python3 xirr.py <kite_holdings.json> FY*.csv
```

Holdings JSON: dump from the Kite MCP `portfolio` tool (holdings mode). CSVs: Zerodha
Console → Reports → Tradebook → Equity → one download per FY (Console caps ~1 year/file).
Engine auto-detects Tradebook vs Tax P&L format; terminal inflow = live qty × live price at
last trading day.

## Pitfalls (all hit on 2026-12-19)

- **Kite API has no history**: orders/trades endpoints are today-only; tradebook must come
  from Console CSVs. Never trust holdings `realised_quantity` (mapper noise).
- **Corporate actions NEVER appear in tradebook** — bonuses/splits create qty without rows.
  A qty-gap flag with matching money = corporate action, XIRR still valid. A money gap =
  missing file (missing year).
- **Symbol renames split the history**: TATAGLOBAL→TATACONSUM (2020), ZOMATO→ETERNAL
  (2025), MOTHERSUMI→MOTHERSON (2022), ORIANA→ORIANA-SM (holdings display). Alias map in
  xirr.py ALIASES.
- **Zerodha avg-price quirks**: broker avg price ≠ weighted-all-buys and ≠ FIFO exactly;
  don't reverse-engineer it — XIRR only needs dated cash flows + live terminal value.
- **Missing FY files skew XIRR**: any held name with zero rows in files, or net-qty < held
  without a known action, means a missing year. Greg's account has files FY18, FY19, FY22,
  FY24, FY25, FY26. FY20, FY21, FY27 confirmed EMPTY by Greg (book frozen since 2025-12-05).
  FY23 (Apr 2022–Mar 2023) was never downloaded — AUBANK (82sh @~₹568) and SUNPHARMA
  (33sh @~₹1,103) point there. Still unexplained after that: SBILIFE +21sh/~₹14.7K (maybe
  an FY21 lot Greg forgot) and HDFCBANK +32 post-split shares (maybe merger/corp-action
  adjustment). Both are KEEP-side names; immaterial to reroute verdict.

## Verified corporate actions for Greg's book

| Stock | Action | Date | Effect |
|---|---|---|---|
| EICHERMOT | 1:10 split | Aug 2020 | 1→10 |
| TATASTEEL | 1:10 split | Jul 2022 | 40→400 |
| MOTILALOFS | 1:4 split | Jun 2024 | pre-2024 lots ×4 |
| BAJFINANCE | 4:1 bonus + 1:2 split | Jun 2025 | ×10 |
| MOTHERSON | 1:2 bonus | Jul 2025 | 700→1050 |
| SBILIFE | 1:1 bonus | Jul 2025 | 30→60 |
| HUDCO | ×3 action (bonus/split) | Nov 2025 | 100→300 |
| LALPATHLAB | 1:1 bonus | Dec 2025 | 106→212 |
| AIIL | 4:1 bonus and/or 1:5 split | Jan 2026 | ×5 |
| ORIANA | 1:5 split | Sep 2026 | 75→375 |

## Book benchmark (for reroute decisions)

Fund XIRRs (real, from SWP plan): Kotak Arbitrage 6.7%, Parag Parikh 6.3%, Quant Small
Cap 11%. Equity XIRR < 11% = below the active fund; < 6.7% = below even the arbitrage
floor. Dividends are excluded from the equity XIRRs — note it when comparing.
