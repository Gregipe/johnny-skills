# Germany migration research — official source map (verified Dec 2026)

For any Germany-migration/immigration-routes research, harvest in this order.

## Accessible official sources (no bot walls)

**india.diplo.de — German missions in India. The primary source.** Per-visa-type pages carry current checklists and India-specific numbers. Stable URL pattern: `india.diplo.de/in-en/service/<article-id>-<article-id>`. Known articles (re-verify figures against live pages before publishing — fees/thresholds change):

| Article | Carries |
|---|---|
| 2755482 National Visa overview | Full CSP visa-type taxonomy (Opportunity Card; Blue Card EU with 3 sub-types incl. IT specialist; academic employment; skilled worker w/ professional training; work-experience; qualification analysis; placement agreements; vocational training + training-place search; study + university search; family reunion). Visa fee ₹8,300 / €75 (18+). Rejection remedy: remonstration abolished 2024 → reapply or sue in Berlin admin court. |
| 2756350 Studies (incl. Studienkolleg + language courses) | APS certificate + its exemptions; blocked account €11,904/yr (€992/mo); Studienkolleg needs B1 German (B2 English), direct degree entry C1; certs: Goethe/ÖSD/telc or IELTS/ALTE — Duolingo/PTE/TOEFL-home NOT accepted in India; private-uni fee proof; motivation letter + table-form CV required. |
| 2755806 Vocational training + search for training place | Ausbildung visa: A2 German minimum, B1 for medical professions; training-place-search subtype: ≤35 yrs, B1, university-entitling school certificate, funds for max 9 months; Vorabzustimmung §81a pre-approval shortens processing. |
| 2756118 Opportunity Card | Proof of €1,091/month; two options (recognized qualification = skilled professional, else 6-point system); degree must be Anabin "entspricht/gleichwertig" + university H+ (else ZAB Statement of Comparability); English proof ALTE/TOEFL only; "regular mode" (non-distance) confirmation needed for Indian degrees. |
| 2546328 National Visa FAQs | Blue Card salary thresholds as applied by missions (MINT €43,992 / over-45 €46,530 / all other €56,400); VFS Global appointments (RK-Termin for Bangalore/Chennai); APS holders route to VFS; no status queries in first 3 months; name-mismatch → newspaper/Gazette proof. |

**BAMF EN** (`www.bamf.de/EN/...`) — accessible, authoritative on residence law: Blue Card validity 4 years (or contract + 3 months), settlement at 27 months (21 with B1), spouse reunification without German + immediate unlimited work, first-year job-change rule (30-day suspension possible), legal bases §18/§18c/§18g AufenthG.

## Bot-walled source and its recovery

**make-it-in-germany.com** is behind a Radware bot manager (CAPTCHA), even via headless browser — don't burn attempts fighting it. Recover specific pages with the blocked-page-recovery ladder instead: `recover_page.py <url> --out file.html --json` — Wayback held the opportunity-card page (2026-08 snapshot), archive.today held eu-blue-card. Parse the saved HTML locally (html-strip regex). Note the recovered copy is a snapshot: cite with its date, and cross-check numbers against india.diplo.de.

## Corpus route-prevalence scan

For route popularity in our own data: `~/research/germany-india-migration/corpora/corpus_A26.json` (Germany-side 2026, n=1000) and `corpus_B26.json` (India-side 2026, n=1000). Keyword buckets on title+selftext (regex, order specific-first). Known baselines: A26 — ausbildung 4.6%, nursing 2.5%, blue_card 3.0%, opportunity_card 2.7%, study_ug 3.7%, study_pg 13.3%, aps 1.0%, blocked_account 0.9%, spouse 2.6%; B26 — study_pg 28.3%, study_ug 10.0%, aps 5.7%, pr_citizenship 1.4%, ausbildung 0.7%, nursing 0.9%. India-side = masters-obsessed; employment routes live in Germany-side discourse.
