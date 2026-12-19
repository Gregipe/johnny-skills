---
name: app-store-review-research
description: Use when scraping reviews on Google Play or Apple App Store.
version: 1.0.0
author: Johnny
license: MIT
metadata:
  hermes:
    tags: [research, market-research, app-reviews, scraping]
    related_skills: [web-browsing, community-research]
---

# App Store Review Research

## When to Use

Use when Greg asks to review consumer apps (reviews, ratings, download counts) on Google Play or the Apple App Store — e.g. competitive teardowns, market research, sentiment analysis of a category.

Proven recipes for collecting real, verbatim reviews

## Google Play (deep corpus, browser required)

1. Open `https://play.google.com/store/apps/details?id=<PACKAGE>&hl=en_IN` in the browser.
2. Metadata via `js("document.body.innerText")` regex: rating `([0-9.]+) star`, review count `([0-9.,]+[KM]?\+?) reviews`, downloads tier `([0-9.,]+(?:K|M|L|Cr|B)\+?)\s*Downloads` (values like `5Cr+`, `50L+`, `10L+`).
3. Scroll the main page ~8× (`window.scrollTo(0, document.body.scrollHeight)` + short Python sleep between calls).
4. Click "See all reviews" (find button whose innerText matches /see all reviews|all reviews/i); if not found, fall back to a button whose `aria-label` contains "reviews" (some listings only expose that). Retry after more scrolling if still not found.
5. Scroll the dialog's tallest inner div 12–15×, then extract `innerText`, split on `more_vert`, keep chunks >30 chars. Save every batch to disk immediately (JSON).
6. Yield varies: ~21–260 chunks per app depending on how the dialog paginates — 21 is common; a couple of extra scroll rounds sometimes unlocks more.

Pitfalls: never run multi-second loops or sleeps inside `js()` — the harness kills evals after ~5s; drive all timing with Python `time.sleep` between short `js()` calls. The review dialog only exposes a bounded window (most-relevant + recent), so counts are samples, not censuses.

Lightweight pass (rating + top reviews only, skip the dialog dance): append `&showAllReviews=true` to the details URL, then slice `document.body.innerText` from the first "Ratings and reviews" occurrence — the rating, review count, and the top 3-4 reviews with "X people found this review helpful" are right there. web_extract on a Play details URL returns the page WITHOUT the rating/review section (JS-loaded), so the browser is mandatory even for this quick pass.

## Apple App Store (no browser needed — use the URL parameter)

- `https://apps.apple.com/<CC>/app/id<ID>?see-all=reviews` SERVER-RENDERS reviews — scrape with web_extract directly. Use the numeric id (`/app/id6475403148`) — Apple redirects to the right slug. On 429/404, retry with a different storefront (in / us / ae).
- The Apple reviews RSS (itunesrss) is deprecated and returns empty — don't waste time on it. The amp-api JSON endpoint is token-gated (web app session token); calling it directly fails. Clicking "See All" in a real browser works because the page's own JS carries the token.
- Apple text reviews are systematically more specific and more negative than Play for the same app — use Apple for negative/authentic signal and treat Play ratings as possibly inflated by incentivized reviews (rating-gated coin rewards).
- Check Apple review volume before burning time: Android-first Bharat apps (VoiceClub, Dosti Pro) often have ~0–64 Apple ratings — skip Apple for them and lean on Play depth instead.
- Two analysis angles that repeatedly surface the real business model: (1) read EARner-side reviews too (listeners/creators complaining about payouts, KYC traps, per-minute rates) — they expose the unit economics the consumer reviews only feel; (2) search the founding team's LinkedIn/product-design portfolios — personal portfolio pages often document pay-per-minute mechanics and AI tooling that the store listing hides.

## Ops

- Don't run heavy browser scraping in parallel with subagents that also drive the browser — the shared daemon saturates and page navigations time out. Serialize.
- Corpus + metadata saved under `~/.hermes/profiles/johnny/cache/scratch/apps-research/` (`play_reviews_<App>.json`, `play_meta_<App>.json`, `apple_reviews_<App>.json`).