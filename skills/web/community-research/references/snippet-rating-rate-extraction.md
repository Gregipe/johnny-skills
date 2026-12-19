# Bulk rating & rate extraction from search snippets

Use when the ask is "rate + room price for EVERY listing" (dozens–hundreds of
properties/hotels) and live OTA scraping is the only exact source.

## Try live OTAs first, abandon fast

- Booking.com: curl gets an HTTP 202 challenge; the automation browser gets a
  *soft* block — the page shell renders but query/date params are silently
  dropped, so results show "0 properties" with today's dates. Form-driving
  can set dates (click the `aria-label="27 February 2027"` calendar cell) but
  synthetic input events do NOT resolve the destination autocomplete, so the
  search degrades to city level.
- Agoda renders a blank page; Trip.com returns 502; Hotels.com returns 429.
- Detection rule: shell loads but your search terms/dates are missing from the
  rendered text = soft block, not a genuine zero result. Don't retry — switch
  to the snippet fallback.

## Snippet extraction (the fallback that works)

web_search snippets carry both signals needed:

- TripAdvisor: "rated X of 5 at Tripadvisor", "average rating of around X out
  of 5", or on TA pages "X,Y (N reviews / recensioni)".
- Aggregator listings (Kayak, Agoda, MakeMyTrip, Goibibo, Hotels.com,
  Trivago, ZenHotels): "From ₹X" / "from $X" prices.

Query: `"<name> <city> tripadvisor"` limit 5; one fallback pass with
`"<name> <city> reviews price per night"` for gaps. Include the city —
same-name properties elsewhere in the world will otherwise dominate.

Regexes that work (order matters, first match wins):

```python
# TripAdvisor
r'rated\s+([0-5](?:\.\d)?)\s+of\s+5\s+at\s+Tripadvisor'
r'average rating of around\s+([0-5](?:\.\d)?)\s+out of 5'
# TA page style (comma decimal + review count)
r'\b([0-5])[.,]([0-9])\b[^a-z]{0,50}(?:\(([\d,.]+)\)|([\d,.]+))?\s*(?:reviews?|recensioni|bewertungen|avis)'
# Booking score (10-scale, convert ÷2)
r'\b([0-9](?:[.,]\d)?)\b\s*(?:Good|Very good|Excellent|Superb|VeryGood)?\s*[·|,]\s*([\d,.]+)\s*reviews?'

# Rate — 2+ digits allowed ONLY with the From/currency prefix (bare 2-digit
# numbers are noise)
r'(?:From|from)\s*(₹|Rs\.?\s?|INR\s?|US\$|\$|€)\s*([\d,]{2,})'
r'(₹|Rs\.?\s?|INR\s?|US\$|\$|€)\s*([\d,]{2,})\s*(?:per night|/night)'
```

## Normalize and label honestly

- Unify to /5: Booking scores > 5.5 are /10 — divide by 2.
- Convert rates to one currency and state the FX assumption in the report
  (recompute per session; don't hardcode).
- The column header must say "indicative" — snippet prices are "from" rates,
  NOT date-specific availability quotes. Never present them as a quote for
  the requested dates.
- Report coverage: expect roughly 50% of ratings and 60% of rates on a mixed
  400-listing inventory. The remainder is genuinely unindexed (small
  guesthouses, seasonally closed properties).

## execute_code chunking (hard limit)

web_search inside execute_code silently returns empty results beyond 50 calls
in one block — no exception, just empty data. Chunk at ≤45 properties per
call, save JSON to /tmp after every chunk, and re-run rows that show the
silent-empty signature (missing data on a property that should exist) in one
final small chunk.

Stop after one fallback pass: the marginal gain of further queries drops to
single digits per 45 searches — that's the signal the rest is unindexed.

## Deliverable

Sortable single-file HTML + CSV sidecar. Two generation pitfalls:

- A Python-side `esc()` referenced by the generated inline JS throws
  ReferenceError — the table renders empty while the count label updates.
  Define `esc` INSIDE the JS, not just in the Python builder.
- Python f-string + JS template literal: escape JS braces as `${{...}}` in
  the f-string.

Verify by loading the file in a browser: row count == inventory size,
region filters, header-click sort, and the count label. After re-verifying a
patched file, bypass the browser cache first (`Network.setCacheDisabled` +
`?v=Date.now()` query) — a cached copy makes the fix look unapplied.
