# GapSense: Engine 3 (renewals), guardrails and cash-adjusted ranking, SLA routing, and reason text — implementation rules for Creative Newtech (India)

Research date: 2026-12-08. About 17 tool calls: web search, fetches of primary pages, and a local text extraction of the Karlinsky-Shichor & Netzer working paper PDF. This builds on `CNL wallet share research/routing_and_recurring_revenue.md` without repeating it. That file already covers the speed-to-lead studies, the basic SLA ladder, Alexander Group/WorldatWork double credit, and the Dell 90-day protection. Everything here is implementation detail. Items marked **[design]** are my own proposals. Items marked **[unverified]** could not be confirmed from a primary source.

## (a) Renewal detection: windows, reseller-of-record rules, grace periods, warranty-to-AMC trigger, LinkedIn evidence

### Takeaway
Vendor programmes support a renewal clock that starts 90–180 days before expiry and keeps about 30 days of post-expiry grace. Cisco shows contracts from T-180 to T+30, recommends starting at T-90 to T-120, and credits renewals made within 30 days of expiry. Microsoft CSP keeps an expired subscription for 30 days, then holds it disabled for 90. Kaspersky renewals made early do not lose the remaining days, so starting early costs the customer nothing. The LinkedIn +8.08% is a randomized lift in a bookings-to-target ratio (RIG), not "8% more renewals". Cite it with that definition.

### Cited Findings
**Cisco (services and AMC-style contracts)**
- Cisco's renewals dashboard shows contracts from 180 days before expiration to 30 days overdue. If a contract does not appear, it may be owned by another partner, the data may be stale, or the contract may have been terminated. This is effectively a reseller-of-record visibility rule. — [Cisco Renewals and Installed-Base Dashboard](https://www.cisco.com/c/en/us/buy/renew.html)
- Cisco's Canada renewals sales guide tells partners to start work at least 90–120 days before service contracts expire. — [Cisco selling renewals sales guide](https://www.cisco.com/web/CA/go/arm/resources/pdf/final_pdf_can_selling_renewals_sales_guide.pdf)
- A Cisco CX renewals partner FAQ, hosted on a reseller site and so not a cisco.com original, says renewals within 30 days of expiration count as renewed in the quarter under the Services Partner Program. It also says partners are not required to work with a Cisco Renewals Manager. — [CX Renewals Partner FAQ (marvel.kz copy)](https://www.marvel.kz/images/img/cx-renewals-partners-faq.pdf)

**Microsoft CSP (M365 and other seat subscriptions)**
- New-commerce lifecycle: an expired subscription stays in the expired state for 30 days, then moves to a 90-day disabled state. Partner Center says expired subscriptions cannot be reactivated. Third parties say data can be recovered by buying again within the window. These two positions conflict. — [Microsoft Learn, Subscription lifecycle states](https://learn.microsoft.com/en-us/partner-center/customers/subscription-lifecycle); [Microsoft Learn, What if my subscription expires](https://learn.microsoft.com/microsoft-365/commerce/subscriptions/what-if-my-subscription-expires); [tminus365](https://tminus365.com/?p=7816)
- Seat-based new-commerce terms have a 7-day (168-hour) window after an order or renewal in which seats can be cancelled or reduced. After that, the partner is billed for the full term. — [Microsoft Americas Partner Blog, Feb 2023](https://microsoft.com/en-us/americas-partner-blog/2023/02/24/whats-new-for-seat-based-offers-in-the-new-commerce-experience)
- From February 6, 2026, subscriptions with auto-renew off move to Extended Service Terms (EST) by default rather than lapsing. Ending service needs an explicit cancellation. — [SoftwareOne, New CSP end-of-term changes explained (Mar 2026)](https://www.softwareone.com/en-ch/blog/articles/2026/03/17/new-csp-end-of-term-changes-explained); [CloudBlue glossary, EST](https://www.cloudblue.com/glossary/microsoft-extended-service-terms-est/)

**Kaspersky (security software licences)**
- Kaspersky Endpoint Security Cloud: online renewal is open only when fewer than 30 days remain, and only for licences bought on the Kaspersky website. All other licences must be renewed through a Kaspersky partner. Renewing early adds the remaining days to the new term. — [Kaspersky support, Renewing the software license (KES Cloud)](https://support.kaspersky.com/kes-cloud/1.0/159899)
- A Kaspersky forum staff answer works an example: 24 days remaining plus a 366-day renewal gives 390 days. Early renewal does not forfeit days. — [Kaspersky forum](https://forum.kaspersky.com/topic/24-days-remaining-before-renewal-renewed-the-license-now-i-have-390-days-i-want-414-days-18130/)
- Kaspersky Next (Expert View): when the last licence key expires, the workspace is deleted automatically after 90 days. — [Kaspersky Next help](https://support.kaspersky.com/help/NextPro/1.0/en-US/159899.htm)
- Consumer and SMB products may offer a grace period whose length depends on the plan. After it, the product drops to limited functionality with no updates and no Kaspersky Security Network. — [Kaspersky for Windows, How subscription works](https://support.kaspersky.com/kaspersky-for-windows/21.18/228632)

**LinkedIn Account Prioritizer (the +8.08%)**
- The +8.08% is the treatment-minus-control lift in average **Renewal Incremental Growth (RIG)**, the ratio of actual renewal bookings to renewal target, averaged over accounts. — [Jena, Yang, Tan, arXiv 2306.07464](https://arxiv.org/html/2306.07464v1)
- Design: randomized at the rep level. Each rep saw scores and reasons for a random 50% of their accounts, stratified by size, segment and region. About 4.5K treatment and about 4.5K control accounts, over 6 months. The paper reports no p-value or confidence interval. The authors note that 3–6-month sales cycles mean effects arrive with a lag, and that placebo effects may not be fully eliminated. — [arXiv 2306.07464](https://arxiv.org/html/2306.07464v1)
- Models: XGBoost regressors for change in account spend and change in each product's quantity, trained on 2 years of data and retrained monthly. Scores are normalized by log(base spend) and range from -100 to 100. — [arXiv 2306.07464](https://arxiv.org/html/2306.07464v1)
- Adoption: 85% of reps viewed the scores at least once. An observational (coarsened exact matching) comparison found +20.4% RIG for reps who became consistent monthly users. That result is weaker evidence than the A/B test. — [arXiv 2306.07464](https://arxiv.org/html/2306.07464v1)
- A secondary analysis warns against restating the result as "8.08% more renewals". — [cience.com, Rank the book not the territory](https://www.cience.com/programmable-revenue/issue-04/rank-the-book-not-the-territory/)

### Inferences
**Renewal detection rule (per asset or subscription line)** **[design]**
```
days_to_expiry = expiry_date - today      # computed in business days for SLAs, calendar days for windows
open_window(product_class):
  AMC / OEM service contract / warranty->AMC : T-120 (detect) , T-90 (offer to RoR), T-60 (quote due), T-30 (escalate), T+30 (grace end; Cisco crediting analogue)
  Security licence (Kaspersky, other AV/EDR) : T-90 detect, T-60 offer, T-30 quote/PO, T-7 urgent, T+grace (product-specific; default T+0 for business, Next workspace hard stop T+90)
  CSP seat subscription (M365 etc.)          : T-60 detect, T-30 right-size conversation, T-7 confirm; post-renewal T+7 = last seat-reduce point (168 h)
  Monitoring / SaaS annual                    : T-90 detect, T-45 offer, T-15 escalate
```
- Starting early costs the customer nothing on Kaspersky, because remaining days carry over, and Cisco shows renewals from T-180. A T-90 or T-120 detect point is therefore cheap. The binding constraint is staff capacity, so ranking (section b) decides what gets worked.
- Since February 2026, a CSP renewal does not lapse when auto-renew is off: it moves to EST. Engine 3 should treat "auto-renew off" as a churn or downgrade signal, not as an expiry.
- **Warranty-expiry to AMC trigger.** For every serial number shipped, keep `warranty_end`. Create an AMC or extended-warranty opportunity at `warranty_end - 90 days` when the device is younger than the refresh threshold (about 36 months, from the background file). When the device is older, create a refresh opportunity instead, so both are not offered.
- **Reseller-of-record (RoR) first.** The RoR is the partner on the last invoice for that serial or subscription. RoR gets an exclusive window from the offer date until T-30, or 10 business days after the offer, whichever is later. They must accept within 48–72 business hours (Dell-style), and acceptance protects the renewal through T+30. On a decline or timeout, the renewal is offered to an authorised partner in the same territory and brand (section c). Cisco hides contracts owned by other partners, and Dell protects incumbency, so this mirrors vendor practice.
- **Evaluation design copied from LinkedIn.** Randomize at the rep or partner-manager level, with 50% of each person's renewals shown with a score and reason and 50% without. Measure renewal-bookings-to-expected ratio over at least 6 months. Report confidence intervals, which the LinkedIn paper did not.

### Gaps
- Kaspersky partner programme (United / Kaspersky Partner Program) renewal-protection, reseller-of-record, and renewal-discount terms are not public. Nothing found. **[unverified]**
- Dell ProSupport and HP Care Pack renewal windows for India were not retrieved.
- I found no India-specific AMC renewal benchmark (renewal rate, lead time).
- The Cisco CX FAQ came from a third-party host. Confirm it in Cisco Partner Help.

## (b) Guardrails and cash-adjusted priority score (with exploration share)

### Takeaway
I found no academic paper that ranks sales opportunities by GMROI or ROCE. Distribution practice, from MDM and Industrial Distribution, ranks customers on gross margin minus cost-to-serve, with days-to-pay as an explicit input. The proposed formula fits that practice, but it double-counts time as written, so restate it as an annualised return on capital tied up. For the 10% exploration share, epsilon-greedy with logged propensities is the simplest design that supports later IPS or doubly-robust uplift evaluation. Thompson sampling also works, but its propensities have to be estimated by Monte Carlo. Clip importance weights in either case.

### Cited Findings
- Distributors stratify customers on profitability (margin ₹ and %), alignment, and cost-to-serve, with days to pay, lines per order and order size as inputs. Firms using this reported 200–600 bps gross-margin gains. Vendor and practitioner source. — [Industrial Distribution, Avoid a Price War](https://www.inddist.com/sales/article/21117985/avoid-a-price-war-dont-be-everything-to-everyone)
- MDM: rank customers by net profit, meaning gross margin minus cost-to-serve. Its example customer who pays 12 days late costs more to serve at a similar margin. — [MDM, 7 critical factors in calculating cost to serve](https://www.mdm.com/blog/operations/7-critical-factors-in-calculating-cost-to-serve-in-distribution/)
- One practitioner source claims no correlation between gross margin and operating margin, and recommends measuring with cash flow and fulfilment cost. The study behind the claim is not named, so treat it as unverified. — [Distribution Strategy Group](https://distributionstrategy.com/how-and-why-to-use-analytics-to-segment-customers-for-maximum-profit)
- Customer stratification book excerpt (Lawrence et al.): example per-transaction costs of $23 per invoice and $17 per sales order. — [CleanLink excerpt](https://www.cleanlink.com/sm/article/Book-Excerpt-Customer-Stratification--13522)
- Epsilon-greedy logs explicit propensities: 1 − ε (plus ε/K) for the greedy arm and ε/K for each other arm, which supports inverse propensity scoring later. — [contextual R package paper, arXiv 1811.01926](https://arxiv.org/pdf/1811.01926)
- Bietti & Agarwal evaluate contextual bandits including ε-greedy and Thompson-style methods. They note that estimated propensities can reduce OPE variance even when true propensities are known. — [arXiv 1809.03084](https://arxiv.org/html/1809.03084)
- When logging is deterministic, naive IPS fails. The fix is to estimate and clip propensities with 1/max{π̂, τ}. — [Microsoft Research paper](https://www.microsoft.com/en-us/research/wp-content/uploads/2016/02/camera-ready-2.pdf); [arXiv 2202.01721](https://arxiv.org/pdf/2202.01721v1.pdf)
- OPE variance grows with the importance weights. A minimum propensity caps the weight. — [UW CSE599m off-policy notes](https://courses.cs.washington.edu/courses/cse599m/19sp/notes/off_policy.pdf)
- Karlinsky-Shichor & Netzer randomized at the quote level with probability 0.6 treatment and 0.4 control, and analysed by intention-to-treat because compliance is endogenous. — [Working paper PDF (Columbia)](https://business.columbia.edu/sites/default/files-efs/citation_file_upload/Automating_the_B2B_Salesperson1_0.pdf)

### Inferences
**Priority score** **[design]**
```
GP_exp      = p_win × (gross_margin_₹ + OEM_scheme_₹ + backend_rebate_₹ × p_rebate_qualifies)
funding_₹   = value_₹ × credit_days / 365 × cost_of_funds          # e.g. ₹10,00,000 × 45/365 × 10% = ₹12,329
cts_₹       = cost_to_serve (per-order + per-line + logistics; start with flat ₹ per order)   # MDM/Lawrence
net_₹       = GP_exp − p_win × (funding_₹ + cts_₹)
capital_₹   = value_₹ × max(wc_days, 7) / 365                         # avg capital tied up; floor avoids ÷0 for prepaid/CSP
priority    = net_₹ / capital_₹                                       # annualised return on capital (GMROI/ROCE-like)
```
- The formula as specified, `(p × GP − funding) / wc_days`, penalises days twice: once in `funding` and again in the divisor. It also explodes when `wc_days` is 0 or near 0. Dividing by capital tied up (value × days / 365) gives a GMROI- or ROCE-style ratio that is comparable across deal sizes. Keep `net_₹` as a tie-breaker so large, good deals are not buried under small high-ratio ones.
- Multiply funding by `p_win`, since funding cost only arises if the deal is won. Inventory-backed deals need `wc_days = DIO + DSO − DPO`. Back-to-back orders need only DSO minus DPO.
- `wc_days` should use the partner's observed DSO (trailing 90-day weighted average), not nominal credit terms. That is the MDM "pays 12 days late" point.

**Guardrails, applied before ranking and never bypassed by exploration** **[design]**
1. Credit hold: block if any invoice from the partner is overdue more than 30 days. Soft-warn at more than 15 days.
2. Exposure cap: `value_₹ ≤ credit_limit − outstanding − open_orders`. If not, the opportunity can only be shown as "advance payment / LC / channel-finance required".
3. Discount floor: `offer_price ≥ max(landed_cost × (1 + min_margin_by_category), OEM_floor/deal_price)`, with the floor set per category by finance.
4. Authorisation: the partner must be authorised for the brand and the territory (OEM authorised-partner list). Renewal routing uses the same list.
5. Competing-brand rule: honour a partner's declared brand preference or contractual exclusivity by suppressing alternative-brand suggestions. Never make credit, schemes or allocation conditional on buying another brand (see the Competition Act note below).
6. Every block is logged with a reason code (`CREDIT_OVERDUE_30`, `EXPOSURE_CAP`, ...) so suppressed volume can be reported.

**Exploration share (10%)** **[design]**
- Use epsilon-greedy with ε = 0.10, drawing only from the guardrail-passing candidate set and only from the top-M by priority (M ≈ 20). This bounds the maximum importance weight at about M/ε = 200. Log `context`, `candidate_set`, `chosen`, `propensity`, `policy_version`, `rank_position`, and the outcome for every shown item.
- For slates (top-5 per rep per day), log per-position propensities, or randomize the whole slate with probability ε and log that.
- Thompson sampling is preferable when the arms are a small number of product categories and learning speed matters. Its propensity must be estimated by re-sampling the posterior (for example 1,000 draws) and logged at decision time. Clip at τ ≈ 0.01–0.05.
- Keep a persistent 5–10% holdout of reps or partners with no recommendations, as in the LinkedIn and Karlinsky-Shichor designs. Without it, total uplift cannot be measured, as opposed to the uplift of one ranker over another.

### Gaps
- I found no peer-reviewed paper that validates GMROI- or ROCE-weighted ranking of sales opportunities. The formula above is a reasoned design, not evidence-based.
- I found no source giving a standard distributor credit-hold threshold. "Overdue more than 30 days" and "exposure ≤ unused limit" are common practice but **[unverified]**. Use CNL's own credit policy.
- I found no source recommending a specific ε for business-to-business recommendation settings.
- Competition Act cautions, from search excerpts only: the 2023 amendment added a proviso to s.3(3) that expressly covers hub-and-spoke arrangements and facilitators, including cartels run through suppliers or distributors. Sources disagree on the intent and participation test. — [Business Standard op-ed](https://www.business-standard.com/opinion/specials/removing-legal-ambiguity-on-hub-and-spoke-provisions-empowers-cci-123071700379_1.html); [AMS Shardul note](https://amsshardul.com/wp-content/uploads/2023/05/Competition-Amendment-Act-–-Certain-Provisions-Notified.pdf); [law.asia](https://law.asia/hub-spoke-cartel-liability/)
  - Implication **[design]**: GapSense must never show one reseller another reseller's prices, margins, bids or win/loss details. Reason text must not cite them. Price recommendations must be computed per deal, not as "the market price competing resellers are quoting".
  - The s.3(4) vertical-restraints list (tie-in, exclusive supply or distribution, refusal to deal, resale price maintenance) and the commencement date of the s.3(3) proviso were not verified against the Gazette text. **[unverified]**

## (c) Opportunity state machine, routing and escalation (deal registration, overlay, seller acceptance)

### Takeaway
Use explicit states with business-day timers, a partner accept window of 48–72 hours, and 90-day protection that can be extended once for up to 90 more days on evidence of activity. Dell aims to decide on registrations within about 2 business days and grants exactly this kind of extension. Karlinsky-Shichor & Netzer show that recommendations shown to sellers raise profit about 11% even when only about 19% of quotes follow them. Sellers do better on unusual or complex deals, so the design should hand off to humans on complexity rather than force compliance.

### Cited Findings
- Dell: a registration is valid for 90 days from approval unless a regional addendum differs. Dell may extend it by up to 90 more days based on partner sales activity. Dell "will strive" to decide within 2 business days, though enterprise deals may take longer. — [Dell Deal Registration Terms](https://www.delltechnologies.com/asset/en-pa/solutions/business-solutions/legal-pricing/Deal-Registration-Terms.pdf); [Dell Deal Registration Terms (global/GC)](https://www.delltechnologies.com/asset/zh-cn/solutions/business-solutions/legal-pricing/deal-registration-terms-gc-en.pdf)
- Dell India: a partner can register before a public tender is published, and Dell may approve multiple partners on a public tender. The 48-hour first-come window is in the LATAM terms, not the India terms. — [Dell Deal Registration Terms](https://www.delltechnologies.com/asset/en-pr/solutions/business-solutions/legal-pricing/Deal-Registration-Terms.pdf)
- Dell historically reported approving about 80% of deal registrations (older figure). — [Channel Insider](https://www.channelinsider.com/news-and-trends/dell-80-of-deal-registrations-approved/)
- Karlinsky-Shichor & Netzer (Marketing Science 2024, 43(1):138–157). Field experiment over 8 business days at a B2B metals retailer: 2,075 quotes from 1,045 clients, 4,142 line pricing decisions. Quotes were randomized 60/40 into treatment (the salesperson received the model-of-herself price through CRM and email, with Accept suggested / Accept original / Edit) and control. — [Working paper PDF](https://business.columbia.edu/sites/default/files-efs/citation_file_upload/Automating_the_B2B_Salesperson1_0.pdf); [Marketing Science / RePEc](https://econpapers.repec.org/RePEc:inm:ormksc:v:43:y:2024:i:1:p:138-157)
  - Result: mean gross profit per line was $105.11 in treatment against $94.16 in control, a difference of $10.95 (+11%) with p = 0.033, by Wilcoxon test with quote-clustered errors. That came to more than $26K over 8 days, or more than $1.4M a year extrapolated. — same PDF
  - Compliance (full accept, or an edit toward the recommendation) was only **19.48%**. Effects were estimated by intention to treat. Sellers said "my clients are different" and voiced strong confidence in their own judgment. The mechanism was higher client acceptance from prices anchored toward the model, which recommended lower prices. — same PDF
  - Counterfactual: the model wins in most cases by removing inter-temporal bias, but salespeople earn more on special quotes with unique or complex characteristics. A random-forest router decides model versus human, and the hybrid beats both. — same PDF
- Overlay credit: covered in the background file (Alexander Group, WorldatWork, Oracle). Not repeated here.

### Inferences
**State machine** **[design]** (timers in business days on a CNL holiday calendar; T counts from entering the state)
```
DETECTED ──guardrails fail──> SUPPRESSED(reason_code)            [no notification; reported weekly]
DETECTED ──pass──> RANKED ──selected in daily slate──> OFFERED_INTERNAL(owner = account RM)
OFFERED_INTERNAL: owner must ACCEPT / REJECT(reason) by T+1
   timeout T+1  -> reminder to owner (WhatsApp utility + CRM)
   timeout T+2  -> ESCALATED_L1 (copy division head), still owner's
   timeout T+3  -> REASSIGNED to overlay/specialist pool; owner flagged
ACCEPTED -> OFFERED_PARTNER (RoR/incumbent first)   accept window 48–72 business hours
   partner ACCEPT -> PROTECTED (90 calendar days; one extension ≤90 days if activity logged in last 30)
   partner DECLINE/timeout -> OFFERED_PARTNER_NEXT (authorised for brand+territory, ranked) ; max 2 hops, then DIRECT_DESK or CLOSED_NO_TAKER
PROTECTED -> QUOTED (must occur by T+7 else nudge; T+14 escalate L1)
QUOTED -> WON | LOST(reason) | STALE (no stage change T+30 -> pipeline review; T+45 auto-close LOST_STALE)
Renewal lines additionally: at expiry T+0 not WON -> GRACE (until T+30 / product grace) -> LAPSED -> win-back queue at T+60
```
- The thresholds T+1/T+3/T+7/T+30 come from the background ladder. They tighten for renewals inside T-30 (halve every timer) and loosen for opportunities in the bottom priority decile.
- Run timers in a scheduler (cron, or CRM workflow rules), not in the WhatsApp layer. Every transition writes an event row (`opp_id, from, to, actor, reason_code, ts, policy_version`). That event log is the training data for later models.
- Model or human routing, from Karlinsky-Shichor: mark an opportunity `HUMAN_LED` (price shown as a range, not a point) when it has more than N lines, a non-standard SKU, a tender, a first-time end customer, or the model's out-of-distribution score is high. Otherwise show a point recommendation with one-tap Accept / Edit / Reject.
- Do not tie seller incentives to compliance. The profit gain came even at 19% compliance, and forcing compliance risks losing the cases where sellers do better.
- Registration caps and verification **[design]**: at most K open PROTECTED opportunities per partner per end customer. Require an end-customer name and GSTIN, or a PO or BOQ evidence, to enter PROTECTED. Dedupe on (end-customer GSTIN, brand, product family). Carry the vendor deal-reg ID when one exists.

### Gaps
- Cisco 360 (2026) deal-registration approval SLA and protection days were not retrieved. **[unverified]**
- The Dell India regional addendum (it may override 90 days) was not retrieved.
- I found no rigorous study of SLA escalation timer values in CRMs. The ladder is a design.

## (d) Explainable reason text, LLM rephrase with "every number checked", and WhatsApp utility-template constraints

### Takeaway
Production sales recommenders such as LinkedIn's use **template narratives built on feature importances**, not free generation. The safe pattern is template-first, with the LLM allowed only to rephrase. Accept the rephrase only if the set of normalised numeric tokens (and named entities) in the output is a subset of the facts given to it. Otherwise fall back to the template, which is the Proof-Carrying Numbers idea. For WhatsApp, a renewal message that urges renewal or offers a discount is Marketing, not Utility. In-window utility messages have been charged since October 1, 2026. Utility messages cost about ₹0.115–0.145 per message by vendor quotes. The official INR rate card was not read.

### Cited Findings
- LinkedIn CrystalCandle: a model interpreter (SHAP, LIME, K-LIME, FastTreeSHAP) produces per-account feature importances. A Narrative Generator maps features through a 4-level hierarchy into narrative templates, scores each narrative by its top feature importance, deduplicates within each feature group, and concatenates the top narratives. These appear in a "Justification" column in Dynamics, with a hover pop-up. — [arXiv 2306.07464](https://arxiv.org/html/2306.07464v1)
- Proof-Carrying Numbers (PCN), 2025: numbers count as verified only after a display-layer check against claims, under a declared policy (exact, rounding, alias, tolerance). Unverified is the default. — [arXiv 2509.06902](https://arxiv.org/abs/2509.06902)
- Financial-report summarisation study: hallucination was annotated by finding every number in the summary and matching it to source values with alternate formats (1,000,000 = 1M). Numeric hallucination rates were 6.48% for Claude 2.0, 3.97% for Claude 2.1 and 5.74% for GPT-4. — [arXiv 2404.06162](https://arxiv.org/pdf/2404.06162)
- Generic LLM-judge, embedding and entailment detectors reportedly perform near chance on wrong-number errors, which argues for exact numeric matching. This is a single informal blog source. — [Towards Data Science, Ten is not a hundred](https://towardsdatascience.com/ten-is-not-a-hundred/)
- WhatsApp pricing: per-message pricing by category and recipient country since July 1, 2025, charged only when delivered. **From October 1, 2026**, utility templates sent inside the 24-hour customer-service window are charged (previously free), and each business number gets 1,000 free service messages a month. Volume tiers apply to utility and authentication, aggregated per portfolio and reset monthly. India: INR billing launched January 1, 2026. On January 1, 2027, INR rates for India stay unchanged, and non-INR accounts of eligible India customers must migrate by December 31, 2026 or delivery stops. — [Meta, Pricing on the WhatsApp Business Platform](https://developers.facebook.com/docs/whatsapp/pricing)
- India utility rate by vendor quotes, which may include markup and so is **[unverified]** against Meta's rate card: ₹0.145 (AiSensy), about ₹0.115 list at the October 2026 card with volume reductions (Useinvent), about ₹0.11 (WATI), ₹0.13 for July 2025 (MyOperator). Marketing is about ₹1.09 (AiSensy). — [AiSensy Oct 2026 update](https://m.aisensy.com/blog/whatsapp-pricing-update-october-2026/); [Useinvent India](https://www.useinvent.com/whatsapp-pricing/india); [WATI guide](https://www.wati.io/blog/whatsapp-api-pricing-guide); [MyOperator 2026](https://myoperator.com/blog/whatsapp-business-api-pricing-india-2026)
- Utility category rules: utility templates are non-promotional and tied to the user's "order, account, services, or transactions". A billing reminder is utility. "Your subscription will expire on {{date}}! Renew today to save {{discount}}" is Marketing. Utility account alerts must not try to secure renewals. Mixed content counts as Marketing. — [Meta, Template categorization](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-categorization)
- Meta recategorises approved templates on a recurring basis. Utility-to-marketing changes take effect on the first of the next month with about 1 day's notice, or instantly for businesses that have a misuse warning (since April 16, 2025). Since April 9, 2025, utility submissions that should be marketing are approved as marketing. The appeal window is 60 days. Some vendors cite 45 days. — [Meta, Template categorization](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-categorization); [Wati reclassification guide](https://support.wati.io/en/articles/15932488-best-practices-to-reduce-whatsapp-utility-to-marketing-template-reclassification)

### Inferences
**Reason-text pipeline** **[design]**
1. `facts` is a JSON object built only from the warehouse, for example `{partner:"Acme IT", brand:"Kaspersky", seats:120, expiry:"2027-01-15", days_left:38, last_value_₹:"1,84,000", gp_₹:"22,080", dso:41}`.
2. Template layer: choose the top 2–3 reason templates by feature importance, in the CrystalCandle style. Example: "{seats} {brand} seats for {partner} expire on {expiry} ({days_left} days). Last renewal ₹{last_value}." The template output is always valid.
3. LLM rephrase, optional, for tone or Hindi/English. The prompt passes only `facts` and the template text, with the instruction "use only these numbers".
4. Verifier:
   - Regex-extract numeric tokens from the output: digits with Indian grouping (`1,84,000`), decimals, %, ₹, lakh/crore/L/Cr/K suffixes, dates in several formats, and number words up to twenty.
   - Normalise each to a canonical value: 1.84 L → 184000; "38 days"; ISO dates.
   - Pass only if every output token matches a fact value exactly, or by a declared rounding (₹1.84 L from 1,84,000; 38 → "about 5 weeks" is disallowed).
   - Also require named entities (partner, brand, SKU) to be a subset of the facts, no competitor-partner names, length within the channel limit, and none of the forbidden marketing phrases ("save", "offer", "discount", "renew today") when the message goes out as a WhatsApp utility template.
   - On any failure, send the template text and log `rephrase_rejected` with the diff. Track the rejection rate per model version.
5. WhatsApp: keep the LLM out of the template body entirely. Meta approves fixed bodies, so only `{{n}}` variable values change, and those come from `facts`, verified. The LLM rephrase belongs in the CRM or app card only.
- **Message category plan.** Messages to CNL staff (owner assignment, SLA due, escalation) and neutral partner account alerts ("Licence for {{1}} seats expires on {{2}}. Ref {{3}}.") are Utility. Anything containing renewal persuasion, pricing offers or OEM schemes is Marketing at about ₹1.09. Batch low-priority partner nudges into a daily digest.
- **Cost check.** 202 staff × about 5 utility messages per day × 22 days ≈ 22,220 messages a month, which at about ₹0.115–0.145 comes to about ₹2,600–3,200 a month. If 10,000 partners each get about 4 utility alerts a month (40K messages), that is about ₹4,600–5,800. Marketing at that volume would be about ₹43,600. These are vendor-rate estimates.

### Gaps
- Meta's official India INR rate card (CSV/PDF) was not opened. All ₹ per-message figures are vendor-reported. **[unverified]**
- Template body length limit (commonly cited as 1,024 characters), variable-count and format rules, and the current opt-in policy wording were not retrieved from Meta's docs in this pass. **[unverified]**
- TRAI DLT rules apply to SMS and voice under TCCCPR, not to WhatsApp. DLT only matters if SMS is used as a fallback channel, and it was not researched here. **[unverified]**
- I found no standard open-source tool or benchmark for numeric-faithfulness checks. PCN is a protocol proposal, not a library standard.
