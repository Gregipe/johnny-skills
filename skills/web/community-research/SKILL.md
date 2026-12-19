---
name: community-research
description: "Use when mining Reddit/forums or researching brand dossiers."
version: 1.0.1
author: Johnny
license: MIT
metadata:
  hermes:
    tags: [research, reddit, forums, market-research, sentiment, community]
    category: web
    related_skills: [blocked-page-recovery]
---

# Community / Forum Research

## When to Use

Greg asks for consumer/market insight from online communities: recurring
problem statements ranked by frequency, deep dives into a cluster's threads
and comment solutions, or emotional need-state audits. Also covers brand /
vendor reputation checks ("what are people saying about company X") — same
mining method, but for Indian companies the evidence base expands to
consumer-complaint forums and court records:
see `references/india-reputation-sources.md`.

Mining Reddit and similar communities for market insight: what problems recur,
what solutions people propose, and what emotional states drive them. Greg uses
this for startup-thesis questions (e.g. MoneyMettle) — he wants ranked problem
statements with real evidence, not summaries of summaries.

## Workflow

1. **Fetch the listing via RSS, not .json.** Reddit's .json endpoints (www and
   old.reddit) commonly return an HTML shell or a Blocked page from server IPs.
   The Atom feed works without auth:
   ```bash
   curl -s -m 30 -A "Mozilla/5.0 research" "https://www.reddit.com/r/<sub>/hot.rss?limit=100" -o /tmp/sub.rss
   ```
   `hot` works; `new`/`top` variants can return 0 bytes — fall back to `hot`.
   Parse with regex over `<entry>...</entry>` blocks (title + category term).
   Reddit's own search surfaces (`search.rss`, old.reddit search `.json`)
   return an empty file or an HTML shell from server IPs — don't burn calls
   on them; discover threads via web_search `site:reddit.com` + a distinctive
   phrase instead.
2. **Get comment/body text through search snippets.** Thread pages are usually
   blocked for direct fetch, but web_search with `site:reddit.com` plus an
   exact title fragment (or a distinctive phrase from the post) often returns
   snippets that include the post body AND top-comment text. Run one search
   per target thread, batch them.
3. **Count frequencies with code, never by feel.** Load the titles into
   execute_code, run a keyword classifier over theme buckets, print the
   frequency table, THEN hand-verify every bucket against the actual titles.
   Generic words ("bank", "salary", "income") inflate buckets — merge and
   adjust with judgment, and report the sample size plus the method in one
   line when delivering.
4. **Rank and quote.** Deliver problem statements in frequency order, each with
   2-4 verbatim example titles as evidence. A title is evidence; a vague
   paraphrase is not.
5. **Deep-dive a cluster when asked.** Pull thread bodies and comments via the
   snippet route for that cluster only. State the exact problem as a mechanism
   (why it happens), then the gist of community solutions as bullets. Name
   which solutions the data shows failing (e.g. everything requiring daily
   manual discipline) — that gap is the product insight.
6. **Save deep analyses to `~/research/<topic>-<YYYY-MM>.md`** — they are
thesis research artifacts other sessions must be able to reopen. Formatted
deliverables follow the docket convention: `~/research/<topic>/report.html`
(self-contained single file, inline CSS, system fonts) + raw evidence JSON
beside it.
   - **India SMB/MSME docket:** `~/research/smb-lending-india/` —
   `report.html` (lending dossier: market, distribution, disbursement pain,
   tech, forums) and `opportunity-spaces.html` (aggregated MSME problems → 3
   ranked opportunity spaces: Get Paid receivables/cash-flow OS, Stay Formal
   compliance & benefits office via re-armed agents, Get Customers ₹799 local
   growth kit; size ranking 1>2>3 but build order 3→1→2). Raw evidence in
   `raw/*.json`; the Sept 2026 "Local Growth Kit" wedge rationale lives in
   session 20260916_061915_72e38a (msg 188663). Reuse before re-researching.
   - **AEO course:** `~/research/aeo-ground-up.html` — ground-up answer-engine
   optimization playbook (engine pipeline, GEO research evidence, four-layer
   system, tactics checklist, local AEO, measurement, worked agent-search
   case study). Reuse before re-researching AEO questions.
7. **QA the HTML in a real browser before delivering** (browser_exec): overflow
gate `scrollWidth === clientWidth` at 1440/390/360; then capture the full
page with CDP `Page.captureScreenshot captureBeyondViewport` + explicit clip
and vision-review section crops. Two traps: scroll-reveal animations leave
below-fold content invisible in a full-page capture — scroll the page
end-to-end FIRST (drive it from Python with per-step CDP Runtime.evaluate,
not one awaited JS loop, which times out), and device-metric overrides
persist across browser_exec calls, so re-set width before measuring.

## Company due-diligence dossiers (a company's own data)

When Greg wants a dossier built from the company's own site ("list their
properties / ratings / locations"), mine the site's API, not its HTML:

1. **Find the API.** These sites are JS SPAs — `sitemap.xml` serves the
   homepage and pages render empty. Pull the HTML, extract the JS bundles
   (`grep -oE 'src="[^"]*\.js[^"]*"'`), curl the one named `api.js`/
   `app.js`, and read `API_BASE` plus the endpoint strings. Probe endpoints
   with plain curl (`/location/tree`, `/place/list`, `/place/view?id=`).
2. **Paginate, then parse in execute_code.** `per_page=100` is usually the
   ceiling; the response's `pagination.max_page` gives the total. Save each
   page's JSON under /tmp with curl; merge/parse in execute_code (never
   heredoc python in terminal — approval gate).
3. **Verify displayed numbers against the API payloads, and read the JS
   that renders them.** Frontends fabricate when a field is empty — one
   property site rendered `rating_avg || (4.5 + Math.random() * 0.5)`, i.e.
   random 4.5–5.0 stars on every card while the API returned `rating_avg: 0`
   for all 400+ listings. Before reporting a site's ratings/prices as fact,
   find the render line and check its fallback branch.
4. **Bulk detail pulls:** ThreadPoolExecutor(max_workers=12) over urllib in
   execute_code pulls ~400 detail endpoints in ~2 min (fits the 5-min kernel
   limit). Write raw JSON to /tmp as you go so a timeout doesn't lose it.
5. **Deliverable shape Greg wants:** single-file HTML dossier saved under
   `~/Projects/johnny-dashboard/` — one accent colour, short factual bullets, big
   inventories as collapsible `<details>` tables grouped by location,
   company claims labelled with the as-of date, fabricated values excluded
   with the reason stated, and a Sources section with links.
6. **Don't assume the whole site is SPA** — policy/payment/packages pages are
   often server-rendered PHP that plain curl returns in full (strip tags and
   unescape entities in execute_code). Read the POLICY page against the
   PAYMENT page's consent language: a "cancelable, 90-day refund" policy can
   coexist with a payment form that makes you tick "non-refundable" — quote
   both.
7. **For membership/holiday-package companies**, decode inventory tags and
   advise the holder per `references/vacation-membership-due-diligence.md`
   (category meanings, "Complete Package Mandatory", outside-list booking
   test, written-quote protocol, where to spend nights).
8. **Bulk per-property rating/rate reports** (a rating + indicative market
   rate for every listing) come from search-snippet extraction, not live OTA
   scraping — the OTAs soft-block. Regex kit, execute_code chunking limits,
   coverage expectations and the sortable HTML+CSV deliverable:
   `references/snippet-rating-rate-extraction.md`.

## Local service-provider shortlists ("top N providers in/around a locality")

When Greg asks for a ranked shortlist of local professionals or services
(CAs, clinics, agencies — "find the top 5 X in/around Y for Z"), the
directories that hold the data bot-wall hard. The working method is in
`references/local-service-discovery.md`: broad parallel discovery, pivot to
snippet-mining the search index's snapshots of Justdial/Sulekha within two
blocked attempts, verify each firm through MCA-derived registries and
LinkedIn principals, triangulate by searching the locality name itself, then
rank by proximity → task fit → verified third-party rating volume → pedigree.
Self-claims without corroboration are discounted; deliver a markdown
shortlist file plus a chat summary with contacts and reasons.

## Emotion / need-state audit (when Greg asks "what are people feeling")

Two-layer method — see `references/emotion-audit.md` for the lexicon buckets:

- **Layer 1 (surface):** lexicon-tag every title in the corpus, count per
  emotion bucket. This gives frequency.
- **Layer 2 (intensity):** deep-read the thread bodies. Titles carry frequency,
  bodies carry intensity — a state that is rare on the surface (desperation)
  can dominate the emotional ceiling.
- Deliver a frequency x intensity map, with verbatim quotes, and one line per
  state on what it means for the product. Include ABSENT states — what nobody
  expresses (e.g. contentment on a personal-finance sub) is itself a finding,
  often the most valuable one.

## Rules

- **Deliver in English, WhatsApp-friendly** — bullets, short lines, real
  quotes, no emoji, no tool narration. End with the product implication and
  one next-step question.
- **Honest counting** — never say "most common" without a count; never invent
  comment content. If a thread can't be reached, use snippets or say so.
- **Parse in execute_code, not terminal heredoc python** — heredoc scripts in
  terminal can hit the approval gate and stall the turn. Keep terminal to
  plain curl fetches; do all parsing with execute_code (read_file + regex).
- **Unescape HTML entities** (`&amp;`, `&#x27;`) in RSS titles before analyzing.
- **Disambiguate generic brand names** — a name like "Star Inn" matches
  hundreds of unrelated hotels worldwide. Search the full legal name AND the
  short form ("starinn"), plus city/country and a category word
  ("membership", "refund", "scam"); without qualifiers the corpus is noise.
- **Bot-walled social pages (Instagram et al.) extract only image captions** —
  they are not a comment source; don't burn calls chasing them.
- **Method transparency** — when Greg asks how a result was produced, deliver
  the full honest teardown: every tool and source used, what was blocked or
  inaccessible (name the walls), the candidate funnel counts, and the ranking
  logic. "We could not access X" is part of the method, never hidden.
