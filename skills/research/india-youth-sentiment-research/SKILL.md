---
name: india-youth-sentiment-research
description: "Use when researching Indian youth sentiment on Reddit/Quora."
version: 1.1.0
author: Johnny (Chief of Staff)
license: MIT
---

# India Youth Sentiment Research

Purpose: understand what young Indians are feeling about careers, money, education, and life — for Greg's LinkedIn content and India-startup thesis.

## When to Use

- Greg asks where/how to gauge Indian youth opinion (Reddit, Quora, social)
- Content research for LinkedIn, startup thesis, or market-pulse work on India
- Any request to summarize an r/India-related thread

## Channel reality (Nov 2026)

Reddit India is the live signal: the 18–30, urban, English-speaking cohort moved here (India subs roughly tripled in traffic while Quora hit multi-year lows). Quora is a legacy archive, not a live pulse — its youth-facing content is heavily polluted with AI-generated answers and spam. Use Quora for pre-2023 high-quality answers on specific career questions and for secondary dips; follow Quora *Topics* (Life in India, Indian Students, Higher Education in India, Careers), not Spaces — most Spaces are dormant.

## Subreddit map (verified active Nov 2026)

Careers & education (biggest anxiety cluster):
| Sub | Signal |
|---|---|
| r/developersIndia | Richest single source: fresher hiring freezes, AI-displacement fear, salary threads |
| r/IndiaCareers | General career advice; "is studying abroad still worth it" debates |
| r/Indian_Academia | Stream/college choice, exam-path decisions |
| r/Indians_StudyAbroad | Study-abroad dream vs debt calculus |
| r/indianmedschool, r/UPSC | Aspirant burnout, "is it still worth it" threads |

Money:
| Sub | Signal |
|---|---|
| r/personalfinanceindia | Salary-saving-investing from 20-somethings; "survive on 30K in Bangalore" genre |
| r/IndiaFinance | Younger/poorer money crowd — debt, loan apps, frozen accounts; grew ~15x while personalfinanceindia shrank ~2x (2024-26) |
| r/IndianStreetBets | Retail F&O culture, loss porn — behavioral read on Gen Z risk appetite |
| r/CreditCardsIndia | Card-optimization consumerism, rewards hacking |
| r/IndiaInvestments, r/FIRE_Ind | Long-term investing, early-retirement ambition |

General life & sentiment:
| Sub | Signal |
|---|---|
| r/AskIndia | Highest-volume open questions: marriage, moving abroad, life choices |
| r/IndianTeenagers | Rawest Gen Z: loneliness, parental pressure, dating, identity |
| r/Arrangedmarriage | Family/money/life-expectation dynamics (salary filters, property questions) |
| r/TwoXIndia | Women's view: careers vs marriage, safety, workplace |
| r/indiasocial | Casual everyday chatter |
| r/bangalore, r/mumbai, r/delhi | Cost-of-living, rent, layoff angst — city-specific |

Relationships, dating & marriage (verified Dec 2026):
| Sub | Signal |
|---|---|
| r/Arrangedmarriage | The marriage-market hub — AM/LM decisions, salary/looks filters, process meta; users write "AM"/"LM"/"rishta", rarely "arranged marriage" |
| r/RelationshipIndia | Dating + relationship advice/questions |
| r/Indiangirlsontinder, r/IndianBoysOnTinder | Dating-app culture from each gender's view |
| r/IndiaTalksSex | Sex/intimacy/consent discourse + M4F personal ads |
| r/AskIndianWomen, r/AskIndianMen | "What do men/women want" cross-examination (2024-era subs, no 2022 archive) |
| r/onexindia, r/TwoXIndia | Gendered marriage/dating grievances; onexindia = male loneliness + legal-fear hub |
| r/InsideIndianMarriage | Post-marriage life (2023+ sub, no 2022 archive) |
| r/childfreeindia | Marriage/settle decisions from the CF dissent view |
| r/LegalAdviceIndia | Dowry/divorce/498A/alimony problem statements (keyword-filter to marriage law) |

Maintained directories: r/IndiaTrending/wiki/indiansubs and r/india/wiki/related_subreddits.

## Reading method

- Sort by Top (this month/week), then read the comments — consensus and fights are the signal, not the posts.
- Count recurring complaint themes, not individual posts: fresher hiring, AI job fear, rent, F&O losses, study-abroad debt, marriage pressure. Frequency = theme.
- Verify a sub is alive by recency of its top posts, not subscriber counts.
- Bias rule: Reddit India = English-speaking, urban, male-skewed, tech-heavy. It does NOT represent rural/tier-3 youth — that cohort lives on Instagram Reels, YouTube comments, WhatsApp groups. Label Reddit-sourced claims as "urban educated youth voice" and triangulate before using them in a thesis or post.

## Access & honesty rules

Reddit blocks most automated access paths; the working playbook is in `references/reddit-quora-access.md`. When a thread's comments can't be retrieved: summarize ONLY what was actually retrieved, state plainly what was unreachable, and offer alternatives (user pastes comments from their logged-in app, or retry after indexing). Never invent what commenters said — fabricated comment content is a hard trust-break with Greg.

## Multi-year trend analysis

When Greg asks to analyze a sub/theme "the same way" across years, this is the shape he expects — build it in without being asked:

1. **Same calendar window every year** ("same period for consistency"), cap 1000 posts/year, and REPORT each corpus's actual covered date range — per-year density differences are themselves a finding (a sub that fills 1000 posts in 4 days vs 32 days is a signal). When quota-sampling a fixed N per window from dense subs, NEVER take newest-first — that collapses "late 2024" into the last 3 days of December; deepen the walk (cap ~800/combo) and sample quarter-stratified across each sub's covered range so the whole window is represented.
2. **Probe both archives before fetching** (limit=100 sample); arctic-shift is the workhorse for 2024-2026. Mechanics in `references/reddit-quora-access.md`. Save corpora as JSON in cache/scratch so re-analyses never refetch.
3. **Buckets:** multi-label regex on title+selftext, IDENTICAL across every year and sub (deltas are meaningless otherwise). Taxonomy sets in `references/analysis-taxonomies.md`. Report per-theme %, micro word-counts, and sample titles. ≥2pp = signal. Before bucketing, learn the sub's NATIVE JARGON — r/arrangedmarriage writes "AM"/"LM"/"rishta", not "arranged marriage", so a taxonomy without `\bAM\b` undercounts that sub ~5x; sanity-check bucket counts against sub-membership counts (keep `subreddit` in saved records so you can).
4. **Corpus sanity check before trusting a mid-year dip:** avg selftext length per year (a year of much shorter posts depresses every bucket — a universal V-shape across all themes is an artifact, not sentiment) + duplicate/automod-thread titles.
5. **Validation chain (Greg will ask for it — run it up front):** a surprising delta is not a finding until a second window (e.g. H1 vs H2) and a two-year-back baseline agree. Classify each theme: monotonic structural / spike→plateau / spike→reversion.
6. **Deliverable:** per-year table with deltas → "intensifying vs relaxing" verdicts → the meta-story of the tone shift → bias caveat (urban/English/male/tech-heavy).
7. **Problem deep-dive:** filter all posts in the theme, sub-cluster into concrete problem statements with real title quotes, then mine the best threads' COMMENTS (comments API in the access file) for the solutions people suggest, quoting real comment text. Never fabricate. For a full docket: fetch comments for the top threads per theme (rank by selftext length), save per-thread comment JSONs, then delegate theme deep-reads to parallel subagents pointing at those files — the orchestrator stays clean for the quantitative backbone.
8. **Sub-mix-proof anchors when older years force a different sub mix:** if the archive's old-year coverage lands on different subs than the baseline years (e.g. investor-heavy subs only), anchor verdicts on three checks that survive mix bias instead of raw aggregate % deltas: (a) within-sub comparison on the one sub present in both years, even if the older slice is thin (n≈50 is still directional); (b) absolute-zero counts on cross-cutting filters (0 income-shock×EMI posts is a finding regardless of mix); (c) presence/absence of problem-statement GENRES (first-person "trapped in loan-app debt" posts vs loan apps discussed as policy news). State the mix caveat, then lead with the three anchors.

## Findings library (completed analyses, Nov–Dec 2026)

- **Relationships docket (Dec 2026):** at `~/research/india-relationships/` — India relationship/marriage Reddit study across 2022-mid / 2022-late / 2024-late / 2026-late (report.html + docket md + corpora/ + comments/). 1,000-post final corpus (250/window), 15-slot sub mix (arrangedmarriage, Indiangirlsontinder, IndianBoysOnTinder, IndiaTalksSex, TwoXIndia, RelationshipIndia, AskIndia, indiasocial, IndianTeenagers, childfreeindia, LegalAdviceIndia all four windows; AskIndianWomen/AskIndianMen/InsideIndianMarriage/onexindia from 2024 — no 2022 archive). Headlines: loneliness 0.4%→4.8% (12×), AM discourse is the biggest theme (17.6→21.6%), gender-war emerged Dec 2024 (Atul Subhash), kundli/horoscope died (2.3→0%), within-AM salary 2.1× / looks 6.5× / women's career 3.3×. Archive trap: r/arrangedmarriage posts say “AM”/“LM”, not “arranged marriage” — include \bAM\b in the taxonomy or the bucket undercounts ~4×. Relationship subs have BETTER 2022 archive coverage than money subs (June + December slices for most).

Baseline multi-year studies — reuse their tables instead of re-deriving; re-run only for NEW windows:
- `references/careers-3y-trend-2024-2026.md` — r/IndiaCareers 3-year buckets, validation-chain verdicts (structural vs spike), referral/AI/laid-off micros.
- `references/personalfinance-3y-trend-2024-2026.md` — r/personalfinanceindia + r/IndiaFinance 3-year buckets, the two-Indias split, 8 debt problem statements. Warns about the 2025 verbosity artifact.
- `references/emi-deep-dive-2024-2026.md` — EMI>income deep-dive: 2-year arc, why-amplifying drivers, solutions clustered from 935 comments, one-line thesis.
- **Health insurance docket (Dec 2026):** at `~/research/health-insurance-india/health-insurance-docket-2026.md` with corpora+comments JSONs beside it. 2,906 insurance posts (PFI/IndiaInvestments/IndiaFinance 2024+2026), 1,382 comments, bucket deltas, super top-up deep-dive, market stats. Reuse its tables; re-run only for NEW windows.
- **Germany migration docket (Dec 2026):** at `~/research/germany-india-migration/` — India→Germany Reddit study 2023 vs 2026 (HTML report `german-gate-report.html` + corpus/bucket/comment JSONs in `corpora/`) AND the routes playbook `germany-routes-playbook.html` (all legal entry routes: study/Ausbildung/Blue Card/Opportunity Card/PR+citizenship, with 2026 numbers). Key facts: make-it-in-germany.com is Radware-bot-walled for fetchers — use recover_page.py --out (Wayback/archive.today both work); the fully accessible OFFICIAL source is india.diplo.de/in-en/service (visa checklists, APS, blocked account €11,904, Blue Card thresholds, Opportunity Card €1,091/mo). 2026 Blue Card thresholds €50,700/€45,934.20; PR 2yr (German grads)/3yr (skilled)/21-27mo (Blue Card); citizenship 5yr, 3yr fast-track repealed 30 Oct 2025; 90,000-visa target is political, not quota. Reuse the bucket table + quotes; re-run only for new windows.
- **Germany routes research (Dec 2026):** same docket folder — all India→Germany entry routes (student/Ausbildung/skilled-worker/PR) as an HTML playbook. Route prevalence in the corpora: scan title+selftext with route keywords (ausbildung, nursing, blue_card, opportunity_card, study_ug/pg, aps, blocked_account, spouse, pr_citizenship); India-side subs are masters-heavy (28.3%) while Germany-side subs carry the employment routes (ausbildung 4.6%, blue card 3.0%, opportunity card 2.7%). Official-source map (which sites are accessible and what each carries): `references/germany-official-sources.md`.
- **Archive coverage for Germany/India migration subs (verified Dec 2026):** arctic-shift has 2023 for germany, AskAGerman, German, IWantOut, AskGermany, Germany_Jobs; NO 2023 for India-side subs (Indians_StudyAbroad, studying_in_germany, IndianInGermany, GermanCitizenship — 2026 only). pullpush is dead for all of these. For any 2023-vs-2026 comparison, use the pattern: same Germany-side subs both years (apples-to-apples) + new India-side subs as a separate 2026-only corpus. r/germany India-relevant share: ~1% (2023) → ~4% (2026).
- **2022 baseline docket (Dec 2026):** at `~/research/india-youth-finance-2022-baseline/` — Nov–Dec 2022 money corpora (IndiaInvestments 974, IndianStreetBets 760, FIREIndia 234, CreditCardsIndia 94, pfi 48-slice; IndiaFinance ZERO) bucketed with the identical taxonomy vs the 2024-26 baseline. Verdict: corroborates build→defend pivot; what sharply emerged post-2022 is FIRST-PERSON debt distress (EMI-stress filter: 0 income-shock posts in 2022) and the family-dependency squeeze (pfi 6.2%→26.8%, 4×); CIBIL anxiety + education-loan calculus predate 2022; gold/crypto corrections (crypto 1.9% in 2022 vs 0.7% by 2026). Reuse its table; re-run only for NEW windows.
- **Archive coverage for 2022 (verified Dec 2026):** arctic-shift has Nov–Dec 2022 for IndiaInvestments (from ~Nov 7), IndianStreetBets (from ~Dec 5), FIREIndia (full window), but only a thin scattered slice for personalfinanceindia (~48 posts) and CreditCardsIndia (~94), and NOTHING for IndiaFinance. pullpush has ZERO 2022 coverage for all of these. Any 2022 money comparison must state the slice caveat.
- **Debt consolidation docket (Dec 2026):** at `~/research/debt-consolidation-india/` — does anyone suggest consolidation in 2026 IF/pfi threads + internet POV. Findings: consolidation suggested only 9/935 EMI-solution comments (0.96%); pfi homeowners endorse HL top-up/BT ("always cheaper than unsecured"), IF app-loan borrowers told it's impossible (>5-7 app loans = auto-reject; "you cannot consolidate payday loans"; alternatives = gold loan/family bailout). POV: consolidation is class-gated — a wealth-defense tool for homeowners (win-win at ≤5-7y tenure: EMI −41%, total interest BELOW status quo; 10-15y tenure = 2-3× total interest), structurally unavailable to the trapped cohort; RBI risk weights (125% unsecured, 20-40% home April 2027) widen the gap; no fair subprime consolidation product exists — thesis nugget. Reuse; re-run only for new windows.
- **Relationships & marriage docket (Dec 2026):** at `~/research/india-relationships/` — 1,000-post corpus (250/window: 2022-early Jun slice, 2022-late Dec, 2024-late Nov-Dec, 2026-late Oct-Dec) across 15 relationship subs; `corpora/` (final_*.json + buckets_fixed.json + am_within.json), `comments/` (102 threads). Headline deltas: loneliness language 0.4%→4.8% (2022→2024/26), money/dowry 5.6%→10.0%, gender-war discourse ~0→4% (Atul Subhash anchor, Dec 2024), kundli/horoscope ~0 by 2024, within-r/arrangedmarriage salary talk 9%→20%, career talk 10%→34%, looks 3.5%→23%, personal-ad posts 5.6%→16%. Relationship taxonomy lives in `references/analysis-taxonomies.md`. Reuse tables; re-run only for NEW windows.
- **Archive coverage for relationship subs (verified Dec 2026):** arctic-shift has mid-2022 (June slices) AND Dec 2022 for most relationship subs — richer than the money subs. Full 4-window coverage: arrangedmarriage, Indiangirlsontinder, IndianBoysOnTinder, IndiaTalksSex, TwoXIndia, IndianTeenagers, indiasocial, childfreeindia, LegalAdviceIndia, AskIndia. 2022 gaps: AskIndianMen + InsideIndianMarriage have NO 2022 archive (subs created later); onexindia 2022 = 1-2 posts; RelationshipIndia has no early-2022 slice; IndianDating dead after early 2022; r/indianmarriage does not exist. pullpush: zero everywhere.
- **Deliverable convention:** full research dockets go to `~/research/<topic>/` (durable), NOT cache/scratch (24h prune). Copy corpora + comment JSONs there too so deep-dives can be re-mined. When Greg asks for a "formatted" version, ship a self-contained single-file `report.html` beside the docket (inline CSS, system fonts, no external assets) built with the elegant-web-design skill, then browser-QA it at 1440/390/360 (that skill's Browser QA recipe) before delivering.
- `scripts/corpus_fetch.py` — reusable fetcher (arctic pagination, pullpush probe, comments API) + the hard-won pitfalls (no q param, dense-subs cover only last days, verbosity check).

## TUI execution notes

Run multi-line Python as a FILE, never inline: write the script with write_file, then `terminal(venv/bin/python path/script.py)`. Inline `python - <<'EOF'` heredocs in the Johnny TUI hit a consent prompt that times out silently, blocking the whole command; script-file runs execute directly and are the pattern every pipeline in this skill uses. On a consent block, stop and report status — do not retry the same command shape. Long arctic walks in this TUI time out at ~420s even when 600 is requested — write map/fetch scripts RESUMABLE (skip combos whose JSON exists, write a `[]` marker file on a walked-EMPTY verdict) and split runs into ≤4-5 min batches.

## Standing deliverable

A weekly "India Youth Pulse" digest (top threads + comment themes from ~10 of these subs) fits Greg's goals. Offer it, or set it up as a server cron job, when this topic comes up.
