# Identity resolution for GapSense: "one account per company" (party PAN → registration GSTIN → site)

Research date: 2026-12-08. About 22 tool calls. This builds on `research_notes/CNL wallet share research/pilot_and_data_unification.md` §5, which already established the layered key (PAN → GSTIN → fuzzy), the Splink/Fellegi-Sunter choice, and a draft data model. These notes add what that file lacked: the exact validators, the code tables, the Business Central (BC) field mapping, match-scoring numbers, the steward band, and failure modes.

I ran the GSTIN checksum myself in Python against two published sample GSTINs, and both passed. Anything marked "inference" or "unverified" is my own reasoning or not confirmed by a primary source.

## 1. GSTIN structure, check-digit algorithm and state codes

### Takeaway
A GSTIN has 15 characters:

| Positions | Content |
| --- | --- |
| 1–2 | State code |
| 3–12 | PAN (or TAN, for TDS registrations) |
| 13 | Registration count for that PAN in that state (1–9, then A–Z) |
| 14 | 'Z' for regular taxpayers |
| 15 | Luhn mod-36 check character |

The checksum is a de facto standard used by every implementation, but it is not written into the CGST Act or Rules. Validate in this order: format, then state code, then the embedded PAN, then the checksum. A GSTIN that passes all of these can still be cancelled. Being active is a separate check against the GST portal or an API.

### Cited Findings
- **Structure (python-stdnum `stdnum.in_.gstin`):**
  - "2 digit state code, the next 10 characters are the holder's PAN, the 13th character … represents the number of GSTIN registrations made in a state or union territory for the same PAN, the 14th character is 'Z' and the last character is an alphanumeric check digit calculated using Luhn mod 36 algorithm."
  - Regex: `^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z][0-9A-Z]{3}$`.
  - Validation rejects a 13th character of '0' and a 14th character other than 'Z', then validates the embedded PAN, then runs `luhn.validate(number, '0-9A-Z alphabet')`.
  - `info()` decodes `registration_count = ALPHABET.index(number[12])`.
  - Doctest: `27AAPFU0939F1ZV` is valid (Maharashtra, PAN `AAPFU0939F`).
  - Source: [python-stdnum gstin.py (Debian sources)](https://sources.debian.org/data/main/p/python-stdnum/2.2-1/stdnum/in_/gstin.py)
- **Stricter regex from a GitHub gist:** `[0-9]{2}[a-zA-Z]{5}[0-9]{4}[a-zA-Z]{1}[1-9A-Za-z]{1}[Z]{1}[0-9a-zA-Z]{1}`. — [karthikeyan5 GSTIN gist](https://gist.github.com/karthikeyan5/f7b28e66ac9617603622491950bda77a)
- **Check-digit algorithm, per the same gist:**
  1. Map 0–9 to 0–9 and A–Z to 10–35.
  2. For the first 14 characters, left to right, multiply by weights alternating 1, 2, 1, 2, …
  3. For each product p, add `p // 36 + p % 36`.
  4. The check character is `ALPHABET[(36 − total % 36) % 36]`.
  - The gist's Python version uses `/` (float division in Python 3) and needs `//`.
  - Source: [gist](https://gist.github.com/karthikeyan5/f7b28e66ac9617603622491950bda77a)
- **Worked example, `09AAAUP8175A1ZG`:**

  | Pos | Char | Value | Weight | Product | `p//36 + p%36` |
  | --- | --- | --- | --- | --- | --- |
  | 1 | 0 | 0 | 1 | 0 | 0 |
  | 2 | 9 | 9 | 2 | 18 | 18 |
  | 3 | A | 10 | 1 | 10 | 10 |
  | 4 | A | 10 | 2 | 20 | 20 |
  | 5 | A | 10 | 1 | 10 | 10 |
  | 6 | U | 30 | 2 | 60 | 1 + 24 = 25 |
  | 7 | P | 25 | 1 | 25 | 25 |
  | 8 | 8 | 8 | 2 | 16 | 16 |
  | 9 | 1 | 1 | 1 | 1 | 1 |
  | 10 | 7 | 7 | 2 | 14 | 14 |
  | 11 | 5 | 5 | 1 | 5 | 5 |
  | 12 | A | 10 | 2 | 20 | 20 |
  | 13 | 1 | 1 | 1 | 1 | 1 |
  | 14 | Z | 35 | 2 | 70 | 1 + 34 = 35 |

  - Total = 200. 200 mod 36 = 20. (36 − 20) mod 36 = 16, which is **'G'** and matches.
  - Source: [gist](https://gist.github.com/karthikeyan5/f7b28e66ac9617603622491950bda77a)
  - I re-ran this locally. It also reproduces 'V' for `27AAPFU0939F1ZV`. On that sample, all 490 single-character substitutions and all 12 adjacent transpositions changed the check character. That is my own test of one sample, not a general proof.
- **Statutory status:** a validator site notes that the Luhn mod-36 method "isn't published inside the CGST Act or Rules". A checksum pass does not confirm the GSTIN is active. — [Toolisky GSTIN validator](https://toolisky.com/tools/gst/gstin-validator)
- **Position 14 is not always 'Z'** (secondary sources only):
  - Rule 10(1) of the CGST Rules allows a PAN *or a TAN* in positions 3–12. TAN-based TDS registrations need not follow the regular pattern.
  - Several sources say 14 = 'Z' for regular taxpayers, 'D' for a tax deductor and 'C' for a tax collector. One source says it is always 'Z'.
  - Non-resident OIDAR GSTINs use a different pattern, for example `9923USA29044OSE`.
  - Sources: [GSTZen GSTIN format](https://gstzen.in/general-faqs/format-of-a-gst-number-gstin.html); [LookupTax India tax ID guide](https://lookuptax.com/docs/tax-identification-number/india-tax-id-guide); [Taxadda GSTIN structure](https://taxadda.com/gst-number-format-structure-of-gstin/)
- **State codes (GSTIN prefix):**
  - Commercial references, consistent with one another, list 01 J&K, 02 HP, 03 Punjab, 04 Chandigarh, 05 Uttarakhand, 06 Haryana, 07 Delhi, 08 Rajasthan, 09 UP, 10 Bihar, 11 Sikkim, 12 Arunachal, 13 Nagaland, 14 Manipur, 15 Mizoram, 16 Tripura, 17 Meghalaya, 18 Assam, 19 West Bengal, 20 Jharkhand, 21 Odisha, 22 Chhattisgarh, 23 MP, 24 Gujarat, 26 Dadra & Nagar Haveli and Daman & Diu, 27 Maharashtra, 29 Karnataka, 30 Goa, 31 Lakshadweep, 32 Kerala, 33 Tamil Nadu, 34 Puducherry, 35 Andaman & Nicobar, 36 Telangana, 37 Andhra Pradesh, 38 Ladakh, **97 Other Territory**, **99 Centre Jurisdiction**.
  - Code 25 (Daman & Diu) is no longer used after the 2020 merger into 26.
  - Code 28 (old undivided Andhra Pradesh) appears in older lists.
  - Sources: [Tally GST state code list (2026)](https://tallysolutions.com/gst/gst-state-code-list/); [Zoho Books valid state codes](https://www.zoho.com/in/books/kb/gst/valid-state-codes-list.html); [ClearTax](https://cleartax.in/s/gst-state-code-jurisdiction)
- **Meaning of 97 and 99 is inconsistent across secondary sources:**
  - 97 is variously described as "Other Territory", the code exporters use when the buyer is outside India, or (wrongly) as covering DNH/DD.
  - 99 is variously described as "Centre Jurisdiction", central-government transactions, or "Other Country" for OIDAR registrants.
  - No official GSTN or CBIC page was retrieved.
  - Sources: [Bajaj Finserv](https://www.bajajfinserv.in/gst-state-code); [Razorpay](https://razorpay.com/learn/gst-state-code-list-and-jurisdiction-under-gst/); [Tally](https://tallysolutions.com/gst/gst-state-code-list/)
- **python-stdnum's state table is incomplete for production.** It stops at 37, has no 38, 97 or 99, and still lists 25 and 28. Using it as-is would wrongly reject Ladakh and other-territory GSTINs. — [python-stdnum gstin.py](https://sources.debian.org/data/main/p/python-stdnum/2.2-1/stdnum/in_/gstin.py)

### Inferences
- **Prototype validator (spec):**
  1. Normalise with `upper()`, then strip spaces, hyphens and dots.
  2. Require `len == 15` and the regex `^\d{2}[A-Z]{5}\d{4}[A-Z][1-9A-Z][A-Z][0-9A-Z]$`. Position 14 is deliberately *not* hard-coded to Z.
  3. Require the state code to be in your own table, which includes 38, 97 and 99.
  4. Validate positions 3–12 with the PAN rules in §2. If they fail but match a TAN shape `[A-Z]{4}\d{5}[A-Z]`, tag the record `tan_based` (a TDS registration, not a customer legal entity).
  5. Run the Luhn mod-36 check.
  6. Emit a status: `valid` / `bad_format` / `bad_state` / `bad_pan` / `bad_checksum`, plus `z_flag = (pos14 == 'Z')`.
- **Never auto-correct a bad-checksum GSTIN.** Instead, generate candidates (one substitution or one adjacent transposition that yields a valid checksum *and* whose PAN already exists in the party table), and send them to the steward queue as "probable typo".
- Store `gstin_state = gstin[:2]` and compare it with BC's `State Code` on the same record. A mismatch is a data-quality flag. BC itself enforces this on its own registrations (§5).

### Gaps
- I found no official GSTN or CBIC specification of the checksum, or of position-14 values other than 'Z'.
- I found no authoritative definition of 97 vs 99.
- I did not verify live-status APIs (GSTN public search, GSP APIs) or their terms for a prototype.

## 2. PAN format and the 4th character

### Takeaway
A PAN has 10 characters, matching `^[A-Z]{3}[ABCFGHJLPT][A-Z]\d{4}[A-Z]$`:
- positions 1–3 are an alphabetic series
- position 4 is the holder type
- position 5 is the first letter of the surname (for individuals) or of the entity name
- positions 6–9 are a sequence number
- position 10 is an alphabetic check letter

The 4th character is the cheapest, most reliable flag for a natural person ('P'). Use it to drive DPDP handling.

### Cited Findings
- **Holder type** (Income Tax Department tutorial and Protean):
  - **P** individual
  - **C** company
  - **H** HUF
  - **F** firm (including LLP, per common practice)
  - **A** association of persons (AOP)
  - **T** AOP (trust)
  - **B** body of individuals (BOI)
  - **L** local authority
  - **J** artificial juridical person
  - **G** government
  - Sources: [Income Tax Dept PAN tutorial (PDF)](https://incometaxindia.gov.in/tutorials/1.permanent%20account%20number%20(pan).pdf); [Income Tax Dept, how PAN is formed](https://www.incometaxindia.gov.in/w/how-pan-is-formed-and-how-it-gets-its-unique-identity-); [Protean, PAN 10 characters meaning](https://www.proteantech.in/articles/pan-card-number-10-characters-meaning); [Taxguru PAN structure](https://taxguru.in/income-tax/pan-structure.html)
- **5th character:** the first letter of the surname when the 4th character is P, otherwise the first letter of the entity's name. — [CDQ IN_PAN data model](https://meta.cdq.com/DataModel:CDQ/Business_Partner/Identifier/IN_PAN)
- **BC India validates the PAN pattern** "five-alphabetic, four-numeric, one-alphabetic". — [MS Learn, TDS for customer](https://learn.microsoft.com/fr-fr/dynamics365/business-central/localfunctionality/india/tds-for-customer-overview)
- **The algorithm behind the 10th (check) letter is not public.** None of the sources retrieved describe it, and python-stdnum's PAN module validates format and holder type only (it is imported by the GSTIN module above). — [python-stdnum gstin.py](https://sources.debian.org/data/main/p/python-stdnum/2.2-1/stdnum/in_/gstin.py)

### Inferences
- **"LLP is F" is common practice,** but I did not confirm it on the Income Tax Department page. Treat it as unverified.
- **DPDP rule (inference, not legal advice):**
  - `pan[3] == 'P'` means the party is a natural person: a sole proprietor, or a "M/s X Traders" that is really one person. Its PAN, name, phone and address are personal data under the DPDP Act, 2023.
  - In GapSense:
    - set `party.is_natural_person = True`
    - store PAN and GSTIN as keyed HMAC tokens (for example HMAC-SHA256 with a vault-held key) in the analytics layer
    - mask display names to the trade name
    - exclude the record from any export or LLM prompt
  - 'H' (HUF) also maps to identifiable individuals, so treat it the same way.
- **A proprietor's GSTIN embeds the personal PAN**, so tokenising the GSTIN alone is not enough. Tokenise both.
- **The 5th character gives a cheap consistency check:** `pan[4]` should equal the first letter of the normalised legal name (entities) or the surname (individuals). A mismatch is a weak signal of a wrong PAN against that name. Use it as a feature, not a hard rule, because trade names often differ from legal names.

### Gaps
- PAN check-letter algorithm: not public, not found.
- I did not fetch the DPDP Act or Rules text for this note.

## 3. Probabilistic record linkage when no tax ID exists (Fellegi-Sunter, Splink, lightweight alternative, thresholds, steward band)

### Takeaway
Fellegi-Sunter scores a pair as a prior plus Σ log₂(m/u) across fields, then turns the total into a probability. Splink implements this with blocking rules, comparison levels, EM-estimated m values and sampled u values, and labelled-data threshold charts. For a prototype with at most tens of thousands of records, a hand-rolled version (PIN-code and name-token blocking, Jaro-Winkler or token-set name similarity, fixed m/u guesses) is enough. Set two thresholds: auto-merge above the upper one, steward queue in between, and no-link below the lower one.

### Cited Findings
- **Splink theory:**
  - m = Pr(observation | match) and u = Pr(observation | non-match). The Bayes factor is K = m/u.
  - Match weight M = log₂(λ/(1−λ)) + Σ log₂(mᵢ/uᵢ), assuming the fields are independent.
  - Pr(match) = 2^M / (1 + 2^M).
  - Reference points: M = 0 → 0.5, M = 3 → 0.9, M = 4 → 0.95, M = 7 → 0.99.
  - λ is the prior that two random records match.
  - Source: [Splink, Fellegi-Sunter topic guide](https://moj-analytical-services.github.io/splink/topic_guides/theory/fellegi_sunter.html)
- **Splink blocking:**
  - Only pairs satisfying at least one rule are scored. Multiple rules are OR'd. Splink prefers "a longer list of strict rules" to loose ones.
  - Example: `block_on("first_name","surname","substr(postcode,1,3)")`.
  - Count pairs before predicting with `count_comparisons_from_blocking_rules`.
  - Fuzzy conditions inside a rule (for example `levenshtein(...) < 3`) work but run slower.
  - Source: [Splink blocking rules](https://moj-analytical-services.github.io/splink/topic_guides/blocking/blocking_rules.html)
- **Splink evaluation:**
  - `predict(threshold_match_probability=…)` drops low-scoring pairs.
  - `accuracy_analysis_from_labels_table(output_type="threshold_selection" | "precision_recall" | "table")` produces precision, recall and F1 by threshold from labels carrying a `clerical_match_score`. The labels should be representative.
  - `unlinkables_chart()` shows records that cannot reach a match threshold, an indicator of poor data.
  - `waterfall_chart()` explains individual false positives and false negatives.
  - The 0.01 threshold in the tutorial is example-specific. There is no general default.
  - Source: [Splink evaluation tutorial](https://moj-analytical-services.github.io/splink/demos/tutorials/07_Evaluation.html)
- **Comparison levels:**
  - Jaro-Winkler levels are passed explicitly, for example `cl.JaroWinklerAtThresholds("first_name", [0.9, 0.7])`. An arXiv study used 0.94 and 0.88. There is no universal default.
  - Term-frequency adjustments (`.configure(term_frequency_adjustments=True)`) down-weight agreement on common values. They act mainly on exact-match levels.
  - Sources: [Splink comparison_library](https://moj-analytical-services.github.io/splink/api_docs/comparison_library.html); [Splink term-frequency guide](https://moj-analytical-services.github.io/splink/topic_guides/comparisons/term-frequency.html)
- **Caveats from the earlier notes:**
  - A competitor's author reported Splink F1 at 0.728 on non-person data without tuning.
  - A Commonwealth Bank paper judged Splink unsuitable for high-precision enterprise ER.
  - Source: pilot_and_data_unification.md §5, citing [DEV comparison](https://dev.to/benzsevern/goldenmatch-vs-splink-vs-dedupe-vs-recordlinkage-a-practical-comparison-1akf) and [arXiv 2508.03767](https://arxiv.org/html/2508.03767v1)
- **Two-threshold steward band in commercial MDM (Informatica):**
  - Auto-match rules merge automatically. Suspect-match rules go to manual review.
  - A pair scoring above the manual-merge threshold and below the auto-merge threshold creates a data-steward task.
  - Source: [Informatica C360 SaaS, Automate Match Strategy and Survivorship (PDF)](https://success.informatica.com/content/dam/informatica-cxp/techtuesdays-slides-pdf/C360%20SaaS%20-%20Automate%20Match%20Strategy%20and%20Survivorship.pdf)

### Inferences (prototype spec)
- **Tiered resolver.** Stop at the first tier that fires.
  1. **T0, same valid GSTIN:** same registration. Auto-link.
  2. **T1, same PAN** (taken from a valid GSTIN or the BC PAN field), and `pan[3]` is not P/H, or the names also agree: same party. Auto-link.
  3. **T2, no or invalid tax ID:** probabilistic score against candidates in the blocks below.
  4. **T3:** everything else becomes a new singleton party, flagged `unverified_identity`.
- **Blocking for T2,** OR'd:
  - (a) same 6-digit PIN code
  - (b) same first normalised name token plus same state code
  - (c) same phone (last 10 digits) or same email domain, when the domain is not generic (gmail, yahoo, rediffmail and similar)
  - Every candidate pair from these blocks is then scored on the fields below.
- **Fields and levels, with starting m/u guesses** to replace via EM or labels once about 300–500 pairs are labelled:

  | Field | Level | m | u |
  | --- | --- | --- | --- |
  | Normalised name | exact | 0.60 | 0.001 |
  | Normalised name | token-set ≥ 95 or JW ≥ 0.94 | 0.25 | 0.01 |
  | Normalised name | JW ≥ 0.88 | 0.10 | 0.05 |
  | Normalised name | else | 0.05 | 0.94 |
  | PIN | equal | 0.85 | 0.02 |
  | PIN | first 3 digits equal | 0.10 | 0.10 |
  | PIN | else | 0.05 | 0.88 |
  | Phone | equal | 0.6 | 0.0005 |
  | Phone | else or null | — | — |
  | Email domain | equal and non-generic | 0.5 | 0.001 |
  | City | equal | 0.9 | 0.15 |

  - A null field contributes 0 weight. Prior λ is about 1/number of candidate pairs per block.
  - These m/u values are my assumptions, not sourced numbers.
- **Library choice:** use `rapidfuzz` (`fuzz.token_set_ratio`, `distance.JaroWinkler`), a single pure-Python dependency. Switch to Splink plus DuckDB when records exceed about 50–100k or EM estimation is wanted.
- **Thresholds:**
  - Initial bands: match weight ≥ 7 (p ≥ 0.99) auto-link; 2 ≤ M < 7 (0.8 ≤ p < 0.99) steward queue; M < 2 no link.
  - Then tune on a labelled sample, about 500 pairs stratified across score deciles.
  - Choose the upper threshold where precision ≥ 0.98–0.99, because a false merge silently pollutes cross-sell "white space". Choose the lower threshold where recall of true matches above it is ≥ 0.95.
  - Cap queue size at what a steward can review weekly, for example ≤ 200 pairs. If the queue overflows, raise the lower bound and report the recall cost.
- **Steward queue fields:**
  - pair IDs
  - both source records side by side
  - per-field level and weight (a waterfall)
  - tier
  - suggested action
  - decision: `same_party` / `same_party_diff_site` / `different` / `group_company`
  - reviewer and timestamp
  - Decisions are stored as labels and re-used, so the same pair is never re-asked. They also feed m/u re-estimation.

### Gaps
- No published precision/recall benchmark for Indian B2B company-name matching was found.
- The m/u and threshold numbers above are starting assumptions, to be replaced from CNL's labelled data.
- The arXiv paper on stratified clerical-review sampling (2608.01401) could not be fetched (connection reset), so its guidance is not included.

## 4. Indian company-name and address/PIN normalisation

### Takeaway
Most false non-matches come from legal-form suffixes, the "M/s" prefix, punctuation, '&' vs 'and', and appended branch or city names. Normalise into two fields: `name_core`, for matching, and `legal_form`, a separate feature that does not decide a match. Never let the city suffix drive a match.

### Cited Findings
- Practitioner dedup guidance runs an exact-GSTIN match first, then fuzzy name match to collapse variants such as "Infosys Limited" vs "Infosys Ltd". — [AI Accountant, vendor master cleanup](https://www.aiaccountant.com/blog/vendor-master-data-management-clean) (via the earlier notes)
- BC stores state on the customer and ship-to records and enforces that the GSTIN prefix equals `State Code (GST Reg. No.)` for the company's own registrations. — [MS Learn, GST basic setup](https://learn.microsoft.com/en-us/dynamics365/business-central/localfunctionality/india/gst-001-basic-setup)

### Inferences (spec; my own rules, no single authoritative source found)
- **`name_core` pipeline:**
  1. Unicode NFKC, upper-case.
  2. Drop leading `M/S`, `M/S.`, `MESSRS`, `MS.`.
  3. `&` becomes `AND`.
  4. Remove `.,()'"-/` and collapse whitespace.
  5. Map legal forms to a token, then strip them into `legal_form`:
     - `PRIVATE LIMITED|PVT LTD|PVT. LTD.|P LTD|(P) LTD|PVT LIMITED` → `PVT_LTD`
     - `LIMITED|LTD` → `LTD`
     - `LLP|L.L.P.` → `LLP`
     - `OPC PRIVATE LIMITED|(OPC)` → `OPC`
     - `CO.|COMPANY` → `CO`
     - `CORPN|CORPORATION` → `CORP`
     - `ENTERPRISES|ENTP`, `INDUSTRIES|INDS`, `TECHNOLOGIES|TECHNOLOGY|TECH`, `SOLUTIONS|SOLN`, `SYSTEMS|SYS`, `INFOTECH|INFO TECH`, `INTERNATIONAL|INTL`, `(INDIA)|INDIA` are mapped to canonical abbreviations and kept, but weighted low.
  6. Strip trailing location qualifiers when they equal the record's own city or state, for example `ABC INFOTECH - PUNE BRANCH` or `ABC INFOTECH (BANGALORE)`. Put the removed text into `site_label`.
  7. Strip `BRANCH`, `UNIT`, `DIVISION`, `DEPOT`, `WAREHOUSE`.
- **Pitfalls:**
  - **Common-word names.** "SHREE", "SRI", "BALAJI", "GANESH" and "SAI" are frequent. Enable term-frequency-style down-weighting, or a stop-list for the token-set comparison.
  - **Transliteration variants:** SHREE/SHRI/SRI, LAKSHMI/LAXMI.
  - **Group companies** share a `name_core`, for example "XYZ Infra Pvt Ltd" and "XYZ Infra LLP". `legal_form` disagreeing with a different PAN is a strong *non*-match signal. Never auto-merge on name when both sides have different valid PANs.
  - **Trade name vs legal name.** BC's customer `Name` is often the trade name, so for proprietors the PAN 5th character will not match it.
- **Address and PIN:**
  - The PIN must match `^[1-9]\d{5}$`. Extract it from free-text address lines if the `Post Code` field is empty.
  - Treat the first 3 digits (the sorting district) as a partial-agreement level.
  - Normalise address tokens: `ROAD|RD`, `STREET|ST`, `NAGAR`, `SECTOR|SEC`, `PLOT NO|PLOT`, `FLOOR|FLR`, `BUILDING|BLDG`. Remove `NEAR|OPP|BEHIND` landmark phrases before comparing.
  - Use the address only for **site** resolution, not party resolution.
- **City:** map aliases (BANGALORE/BENGALURU, BOMBAY/MUMBAI, GURGAON/GURUGRAM, CALCUTTA/KOLKATA, MADRAS/CHENNAI, TRIVANDRUM/THIRUVANANTHAPURAM) to one canonical value before comparing.

### Gaps
- I found no authoritative list of Indian legal-form abbreviations, or an India Post PIN-structure page, in this pass. The rules above are practitioner synthesis and should be validated on CNL data.

## 5. What Business Central (India localisation) holds

### Takeaway
BC India keeps GST identity **per address**:
- the Customer card has `GST Customer Type`, `GST Registration Type`, `GST Registration No.`, `ARN No.` and `State Code`
- each Ship-to Address has its own `State`, `GST Registration No.` and `ARN No.`
- PAN sits on the Customer (`P.A.N. No.`, `P.A.N. Status`, `P.A.N. Reference No.`, plus `Assessee Code` for TCS/TDS)
- since version 25 (2024 wave 2), a customer can also carry alternative GST registrations

This maps cleanly onto party (PAN) → registration (GSTIN) → site (ship-to). The catch: each CNL division probably has its own customer number for the same company. That duplication is the problem GapSense resolves.

### Cited Findings
- **Customer:**
  - `GST Customer Type` values: Registered, Unregistered, Export, Deemed Export, SEZ Unit, SEZ Development, Exempted.
  - `GST Registration Type` values: GSTIN, UID, GID.
  - `GST Registration No.` holds 15 characters and is required, or `ARN No.`, for Registered, Deemed Export, Exempted and SEZ types.
  - `ARN No.` is filled "only when GST registration number isn't available".
  - `E-Commerce Operator`.
  - Source: [MS Learn, Set up GST (updated 2026-10-26)](https://learn.microsoft.com/en-us/dynamics365/business-central/localfunctionality/india/gst-001-basic-setup)
- **Ship-to Address:** `State`, `GST Registration No.` (mandatory if the customer type is Registered) and `ARN No.` A ship-to can therefore carry a different GSTIN from the customer card. — [MS Learn, Set up GST](https://learn.microsoft.com/en-us/dynamics365/business-central/localfunctionality/india/gst-001-basic-setup)
- **Company-side checks:**
  - Company Information and Location hold `State Code`, `GST Registration No.` and `ARN No.`
  - The `GST Registration Nos.` table holds `State Code`, `Code` and `Input Service Distributor`.
  - BC "checks the registration number's length, state prefix, and PAN" against the company PAN, but only for the company's own registrations.
  - The States table maps `State Code (GST Reg. No.)`.
  - Source: [MS Learn, Set up GST](https://learn.microsoft.com/en-us/dynamics365/business-central/localfunctionality/india/gst-001-basic-setup)
- **Customer PAN:**
  - "Fill in the customer's **P.A.N. No.** If PAN isn't available, select the applicable **P.A.N. Status** and fill in **P.A.N. Reference No.**"
  - `Assessee Code` (for example IND or COM, typed Company or Others) is required on the customer for TCS.
  - Source: [MS Learn, Set up TCS](https://learn.microsoft.com/en-us/dynamics365/business-central/localfunctionality/india/tcs-overview)
  - The TDS-by-customer docs list PAN status options (Not available / Received / Applied / Invalid) and the PAN format check. — [MS Learn, TDS for customer](https://learn.microsoft.com/fr-fr/dynamics365/business-central/localfunctionality/india/tds-for-customer-overview)
- **Multiple GST numbers per customer** are available only from 2024 release wave 2 (version 25), through the "Alternative Customer GST Registration" page. When the document's ship-to or country matches, the GST fields on the Invoice Details FastTab are updated after a confirm dialog. — [MS Learn release plan, multiple VAT numbers per customer](https://learn.microsoft.com/en-us/dynamics365/release-plan/2024wave2/smb/dynamics365-business-central/multiple-vat-numbers-per-customers). The India-specific detail came from search-result summaries of MS India docs; I did not fetch that exact page.

### Inferences
- **Prototype source schema,** mirroring BC field names so a real extract maps 1:1. Pull through BC API or OData pages.
  - `bc_customer`: `company` (BC company = division?), `no`, `name`, `name_2`, `address`, `address_2`, `city`, `post_code`, `state_code`, `country_region_code`, `phone_no`, `e_mail`, `gst_customer_type`, `gst_registration_type`, `gst_registration_no`, `arn_no`, `pan_no`, `pan_status`, `pan_reference_no`, `assessee_code`, `blocked`
  - `bc_ship_to_address`: `customer_no`, `code`, `name`, the address fields, `state`, `gst_registration_no`, `arn_no`
  - `bc_sales_invoice_header` / `bc_sales_invoice_line`: sell-to and ship-to customer and code, the GST registration numbers stamped on the document, location state, posting date, lines with item, HSN/SAC and amounts
- **Resolution keys per invoice:** the invoice's own stamped GSTIN takes precedence over the current master value. Masters are edited over time; posted documents are immutable. This gives correct historical attribution when a customer's GSTIN changes.
- **CNL topology:** if CNL runs divisions as separate BC companies, or a separate CRM, the same PAN will appear under several customer numbers. That is the expected input. Within one BC company, duplicates also arise when a new customer card is created per state instead of using ship-to addresses.

### Gaps
- **Exact AL field names on posted Sales Invoice Header are unverified.** Likely `Customer GST Reg. No.`, `Ship-to GST Reg. No.`, `Location GST Reg. No.`, `GST Customer Type`, `Location State Code` and `State`. Confirm from the BC India app symbols or an actual OData `$metadata` before building the extractor.
- I did not confirm whether CNL runs one BC company or several, or what CRM it uses.

## 6. Failure modes and how MDM tools handle them (survivorship, golden record)

### Takeaway
The data model must allow many registrations per party, many sites per registration and many source accounts per site. It must also handle GSTINs being amended or cancelled over time. Hard keys (PAN, GSTIN) decide identity; fuzzy evidence only fills gaps. Survivorship is attribute-level, with source-trust ranking and a manual-override log, and every merge must be reversible.

### Cited Findings
- **Informatica MDM:**
  - Auto-match vs suspect-match rules, with steward tasks between the manual-merge and auto-merge thresholds.
  - Field-level survivorship ("compete by each entry") vs block-level ("compete the whole underlying group").
  - Source ranking sets source reliability. A steward trust override can replace the chosen value.
  - Sources: [Informatica C360 survivorship (PDF)](https://success.informatica.com/content/dam/informatica-cxp/techtuesdays-slides-pdf/C360%20SaaS%20-%20Automate%20Match%20Strategy%20and%20Survivorship.pdf); [Informatica match and merge use cases (PDF)](https://success.informatica.com/content/dam/informatica-cxp/techtuesdays-slides-pdf/Match%20and%20Merge%20Use-cases.pdf)
- **Generic MDM flow:**
  - Match groups between the auto-merge and non-match thresholds go to stewards, who mark them ready to merge (triggering survivorship) or discard them.
  - Queued records can change during review, so lock or re-validate them.
  - Source: [Search-result summary of MDM practice, including NM HSD MDM spec (PDF)](https://webapp.hsd.state.nm.us/Procurement/docs/Other/Master%20Data%20Management%20(MDM)-v1-20200602_144544.pdf)
  - See also [Salesforce Trailhead, merge and unmerge](https://trailhead.salesforce.com/content/learn/modules/match-merge-and-survivorship/resolve-data-conflicts-with-merge-and-unmerge) and [Talend data stewardship merging tasks](https://help.qlik.com/talend/en-US/data-stewardship-examples/Cloud/handling-merging-tasks-created-by-integrated-matching)
- **Reltio:**
  - The merge engine applies survivorship per attribute.
  - It supports automatic **unmerge** when match rules stop being satisfied as data changes.
  - ML survivorship that learns from steward overrides is described only in a non-official draft.
  - Source: [Reltio](https://www.reltio.com/?p=16520)
- **GST registration facts that drive the failure modes:**
  - The 13th GSTIN character counts registrations per PAN per state, so one PAN can hold several GSTINs in the same state.
  - ISD registrations exist.
  - TAN-based TDS GSTINs exist.
  - Sources: [python-stdnum](https://sources.debian.org/data/main/p/python-stdnum/2.2-1/stdnum/in_/gstin.py); [MS Learn GST setup (Input Service Distributor)](https://learn.microsoft.com/en-us/dynamics365/business-central/localfunctionality/india/gst-001-basic-setup); [GSTZen](https://gstzen.in/general-faqs/format-of-a-gst-number-gstin.html)

### Inferences: failure-mode handling table

| Failure mode | Detection | Handling |
| --- | --- | --- |
| Same GSTIN on many branches or ship-tos (one registration covering several sites in a state) | Several `site`s with the same GSTIN and different PIN or address | Expected. One registration, many sites. Resolve sites by PIN plus normalised address, not by GSTIN. |
| Several GSTINs for one PAN in one state (13th char 2, 3 …; separate business verticals or ISD) | Same PAN and state, different 13th char | Same party, separate registrations. Do not merge registrations. |
| Group companies with similar names but different PANs | Name match, different valid PANs | **Never merge.** Link through a `party_group` (parent) edge set by a steward or from a known group list. Cross-sell is reported at the party level and rolled up to the group level. |
| "PAN reused by group companies" (really a wrong PAN keyed onto a sister company) | Same PAN, names disagree strongly, `legal_form` differs, or the PAN 5th char ≠ the name initial | Route to the steward as `pan_conflict`. Do not auto-link on PAN when name similarity is below a floor (for example JW < 0.6 and no shared token). |
| GSTIN typo | Checksum fail | Candidate-correction search (one edit, valid checksum, PAN present) → steward. Never auto-fix. |
| Blank GSTIN with an `ARN No.` (registration pending) | ARN present, GSTIN null | Tier T2 fuzzy. Re-check next sync. When the GSTIN arrives, re-key. |
| Unregistered or proprietor customers (no GSTIN, PAN type P) | `gst_customer_type = Unregistered` or `pan[3] = 'P'` | Personal-data handling (§2). Fuzzy on phone plus PIN plus name. |
| GSTIN cancelled or amended, PAN-level change on constitution change (proprietor → Pvt Ltd gets a new PAN and new GSTIN) | Activity stops on the old GSTIN and starts on a new one at the same address and phone | Steward "successor" link (`party_succeeded_by`). Keep history. Do not overwrite. |
| Export, SEZ, deemed-export customers | `gst_customer_type` | Export has no GSTIN; country is the key. SEZ has a GSTIN as usual. |
| TAN-based or TDS GSTIN mistakenly stored as a customer GSTIN | Positions 3–12 fail PAN and match the TAN shape | Flag. Exclude from party keying. |
| Staleness during review | Source record version changed after the pair was queued | Re-score on decision. Reject the decision if the inputs changed (version check). |

- **Survivorship for the golden party record:**
  - **Legal name:** from the record with a valid PAN, preferring the source ranked highest (for example Enterprise division BC > Brand > Market Entry > CRM; CNL to confirm). Fall back to the most recently updated, then the most frequent value.
  - **PAN:** the value agreed by ≥ 2 sources, or embedded in a valid GSTIN. Conflicts go to the steward.
  - **Registrations:** the union of all valid GSTINs, never "survived" down to one.
  - **Sites:** the union, deduplicated by PIN plus address similarity.
  - **Contact fields:** most recent non-null from the highest-trust source.
  - **Overrides:** steward overrides always win and are logged.
- **Reversibility:**
  - Store `source_account → party_id` as a crosswalk row carrying `method` (T0/T1/T2/steward), `score`, `rule_version`, `decided_by` and `decided_at`.
  - Unmerge is deleting or replacing crosswalk rows and recomputing the golden record. Never destructively merge source rows.

### Gaps
- I found no India-specific MDM case study for distributors (for example Redington, Ingram India, Savex) describing their customer-master dedup.
- I found no official GSTN statement on how often one PAN holds several GSTINs in one state.
- Reltio's official survivorship docs were not retrieved.
