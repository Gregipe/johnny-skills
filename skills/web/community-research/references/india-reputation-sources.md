# India Brand / Vendor Reputation Sources

When Greg asks "what are people saying about company X" and X is an Indian
brand (hotels, holiday memberships, finance, services), the richest signal is
usually NOT Reddit — it is the Indian complaint ecosystem. Mid-size Indian
companies often have zero named Reddit threads but several complaints on
consumer forums plus court records.

## Source ladder — hit all of these in one batched pass

1. **ConsumerComplaints.in** — `https://www.consumercomplaints.in/bycompany/<slug>-a<id>.html`
   lists every complaint against the company. Each complaint page carries the
   full story plus follow-up updates ("still not refunded"). The updates are
   the gold: a [Resolved] flag with an angry update underneath means the
   resolution was fake or partial.
2. **MouthShut** — `/product-reviews/<company>-<city>-reviews-<id>` for the
   listing, `/review/...` for single reviews. Real consumer narratives; brand
   responses are form letters ("email us your complaint") — note when a
   review is flagged "may not be genuine".
3. **Voxya** — `voxya.com/company/<name>-complaints/<id>` and
   `/consumer-complaints/<slug>/<id>`. Times out often; retry once, then
   skip — ConsumerComplaints.in usually carries the same story.
4. **Vidhikarya / LawRato** free legal advice threads — complainants post the
   fullest evidence (agreement clauses, promised-vs-delivered, mail chains)
   and lawyers answer with the remedy. Search the company name + "refund"
   or "promised".
5. **JustDial** — ratings are frequently managed/inflated; a 4.5/5 there is
   noise, not signal. Worth one glance for the address and listing age only.
6. **Google Play app reviews** (if the company has an app) — see the
   `app-store-review-research` skill. The top "X people found this helpful"
   review is often the most honest summary; a 4.0 over <100 reviews says
   little.
7. **Consumer-court judgments** — web_search the company name + "consumer
   court" / "order" / "refund". Casemine and Indian Kanoon pages often 403
   on direct fetch, but the SEARCH SNIPPET usually contains the ORDER line
   (e.g. "ORDER: ... refund the balance amount of Rs.1,15,000/-"). One
   adverse order is strong evidence; quote the snippet and state the forum
   plus the agreement date it covers.
8. **Company registry** — find the CIN via web_search "<COMPANY> LIMITED
   CIN" (ZaubaCorp, Falconebiz). Incorporation date vs claimed history is a
   classic misrepresentation check ("20 years old" vs a 2-year-old CIN).
9. **Named warnings on LinkedIn/X** — web_search the company name + "scam"
   or "beware". A warning post by a real named person (e.g. a defence
   officer) is quotable evidence.

## Holiday-membership / timeshare pattern (recurring signature)

When the subject sells vacation memberships, check for these complaint
signatures. They repeat across companies, so a detailed Reddit thread about a
DIFFERENT company can still be cited as the known industry pattern — clearly
labelled as such:

- Booking denial loops: "too early", "not available on your dates", a
  property shown on the site but "not taking bookings" — availability is the
  #1 failure mode.
- Refund refusal within hours/days of signing; "non-refundable", later
  "admin charges" to cancel.
- Promised 4-5 star, delivered 2-3 star; promised exchange cards (e.g. RCI)
  never issued.
- Uncapped annual maintenance fee revisable at the developer's sole
  discretion; package cancelled without notice if AMC unpaid.
- High-pressure sale: lucky-draw cards at malls/petrol stations, home pitch,
  credit-card payment taken on the spot.

For the value math (e.g. "5L for 132 nights"), state the nominal per-night
price but flag that it holds only if every night is bookable — cross-check
against the availability complaints.
