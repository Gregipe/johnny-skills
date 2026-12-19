# Local service-provider shortlists (top N in/around a locality)

Use when Greg asks "find the top N <providers> in <locality> for <task>"
(CAs, clinics, agencies, contractors). Deliverable he wants: a ranked
shortlist with contacts, rating sources, explicit reasons, and an "also
considered" list — a markdown file under ~/research/ plus a chat summary
(short lines, contacts, one recommendation, one next step). Do not contact
the providers; outreach to leads needs Greg's confirmation (comms rule).

## Workflow

1. **Broad discovery, three searches in parallel.** (a) "<category> <locality>
   <task>" — surfaces SEO landing pages; treat those as candidates to verify,
   not winners. (b) "<category> <locality> <directory> top rated" with
   Justdial/Sulekha named — surfaces directory category pages whose snippets
   carry star ratings. (c) One community search (Reddit/Quora) — often empty
   for local niches; don't retry.

2. **Expect directory bot-walls; pivot in ≤2 attempts.** Justdial blocks
   datacenter IPs (ERR_HTTP2_PROTOCOL_ERROR even in a real browser); Sulekha
   refuses direct fetches. Do not fight the wall — the search engine's index
   holds snapshots of these listing pages, and those snapshots become your
   dataset.

3. **Snippet-mine per firm.** For every named candidate run
   `"<firm name>" + locality + rating` (and + address / + phone). Snippets
   carry the directory data the live pages hide: star ratings, review counts,
   street addresses, phone numbers. Harvest rating snippets for every firm
   before ranking — a firm with no recoverable rating gets flagged "rating
   data thin", never a guessed number.

4. **Verify against official registries.** For Indian firms, MCA-derived
   sites (Tracxn, TheCompanyCheck, ZaubaCorp) give entity type, incorporation
   dates, partners, and registered addresses — ground truth to check website
   claims against. Contradictions are red flags, not tie-breakers.

5. **Check the people.** LinkedIn profiles of principals carry what
   directories don't: FCA vs ACA, company-secretary credentials, corporate
   background (ex-big-firm roles), tenure, and how recently the practice
   started. Credentials beat adjectives; a founder who opened last month is
   a finding.

6. **Triangulate geographically.** Search the locality name itself with the
   category ("CA in <locality> / <adjacent road> / <nearby colony>") — this
   surfaces the hyperlocal cluster that category searches miss.

7. **Rank by weighted criteria, in this order:** proximity to the locality
   (hard constraint) → fit for the specific task (e.g. incorporation → CS
   credential + MCA practice volume) → verified third-party rating volume
   (never self-claims) → seniority/pedigree → working contacts. Present the
   top N ranked plus "also considered" with the reason each was excluded or
   down-weighted.

## Rules

- **Self-claims are discounted by default.** "15,000+ clients" on a firm's
  own site carries near-zero weight without independent corroboration.
  Directory ratings and registry records are evidence; marketing pages are
  not.
- **Locality landing pages are leads, not proof of presence.** A firm with a
  "<locality>" SEO page for every suburb is a digital-first shop; verify a
  physical office near the locality before ranking on proximity.
- **State the access gaps in the deliverable.** Which directories bot-walled,
  what was verified via registry vs claimed — method transparency is part of
  the result, and Greg re-asks for it.
