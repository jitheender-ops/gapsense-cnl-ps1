# Indian regulatory and data-governance fit: AI cross-sell recommender for Creative Newtech Limited (status as of 3 Dec 2026)

Scope: an AI system that analyses B2B customer (reseller/SI/corporate) purchase data and nudges CNL's own salespeople with cross-sell and solution opportunities. Every regulatory status below carries its date. Where sources conflict or the official gazette text was not checked directly, that is stated.

## 1. DPDP Act 2023 + DPDP Rules 2025: status, applicability to B2B data, and obligations

### Takeaway
The DPDP Rules were notified on 13 Nov 2025 and phase in over 18 months. The core obligations (notice, consent, security, breach notification, rights, cross-border) apply from about **13 May 2027**. A January 2026 MeitY proposal to cut this to 12 months had **not** been notified as of late Nov 2026. Company-level purchase history is not personal data. Named contact persons at customers (name, email, mobile) are, so the recommender has to minimise them or keep them separate. Because the Act has no "contract" or "legitimate interest" basis, consent is the default lawful basis for any outreach to those people.

### Cited Findings
**Status and timeline**
- Phase I (13 Nov 2025): institutional provisions (Data Protection Board, definitions, procedural rules). Phase II (13 Nov 2026): consent-manager registration. Phase III (13 May 2027): substantive obligations, namely notice and consent, fiduciary duties, children's data, data principal rights and cross-border rules, plus the Board's inquiry and penalty powers. — [AZB & Partners, 19 Nov 2025](https://www.azbpartners.com/bank/update-indias-digital-personal-data-protection-framework-comes-into-effect/)
- Rules 1, 2 and 17–21 apply at once. Rule 4 (consent managers) applies after 1 year. Rules 3, 5–16, 22 and 23 apply after 18 months. — [YourStory summary of notification](https://yourstory.com/2025/11/digital-personal-data-protection-dpdp-rules-2025-rollout-over-18-months); [PIB explainer PDF](https://static.pib.gov.in/WriteReadData/specificdocs/documents/2025/nov/doc20251117695301.pdf)
- At a stakeholder meeting on 22 Jan 2026, MeitY discussed shortening the window from 18 to 12 months, mainly for Significant Data Fiduciaries (SDFs). Industry pushed back. — [Mondaq/S.S. Rana](https://www.mondaq.com/india/data-protection/1773554/meity-plans-to-cut-short-dpdp-compliance-timeline-and-notify-cross-border-restrictions-for-sdfs); [Takshashila, 26 Jan 2026](https://takshashila.org.in/content/blogs/20260126-meity-considers-reducing-dpdpa-compliance-timelines.html)
- A Lakshmikumaran & Sridharan piece dated 19 May 2026 still treats the 18-month timeline (about May 2027) as operative. — [Mondaq/L&S](https://www.mondaq.com/india/privacy-protection/1789320/dpdp-act-and-rules-a-ticking-compliance-timeline)
- Late-Nov 2026 commentary reports that no Gazette amendment to Rule 1 has shortened the runway, so substantive provisions still start on 13 May 2027. — [The Privacy Labs, "DPDP 13 November 2026: what starts"](https://theprivacylabs.com/blogs/dpdp-13-november-2026-what-starts)
- One confirmed 2026 change: a DPDP (Removal of Difficulties) Order under s.43(1), issued around 5 Oct 2026 (gazette date reported as 6 or 7 Oct 2026). It clarifies consent for children and persons with disabilities, and replaces "audit" with "data audit" in the SDF audit duty under s.10(2)(c)(ii). — [India Briefing](https://www.india-briefing.com/news/dpdp-removal-of-difficulties-order-2026-consent-data-audit-47274.html/)
- Conflict: one outlet claims "DPDP Rules, 2026" were notified, with 6-hour breach reports. Nothing else corroborates this, and it should be disregarded. — [CyberSecure Today](https://cybersecuretoday.com/article/india-dpdp-rules-2026-sdf-algorithmic-audit-biometric-tokenization-mandate) vs. [The Privacy Labs](https://theprivacylabs.com/blogs/dpdp-13-november-2026-what-starts)

**Lawful basis**
- Section 7 lets a fiduciary process without consent only for a closed list of "legitimate uses". — [Taxmann](https://www.taxmann.com/post/blog/legitimate-uses-section-7-dpdp-act); [Act text, India Code](https://www.indiacode.nic.in/bitstream/123456789/22037/2/a2023-22.pdf)
- s.7(a) covers data the principal provides voluntarily, but only for the purpose it was given for. Sales outreach using contact details collected for another purpose would likely not qualify. — [LiveLaw](https://www.livelaw.in/articles/interpreting-voluntarily-provided-section7a-dpdp-act-524783); [Bar & Bench/Poovayya](https://www.barandbench.com/amp/story/law-firms/view-point/voluntary-provision-of-data-under-the-dpdp-act)
- s.7(i) (employment) covers an employer's processing of its own employees' data. — [Bar & Bench/NovoJuris](https://www.barandbench.com/amp/story/law-firms/view-point/navigating-legitimate-use-exemption-employee-data-digital-personal-data-protection-act-2023)
- The DPDP Act deliberately leaves out contractual necessity as a ground, so a B2B contract alone does not justify processing a counterparty's employee contact data. — [ELP, Mar 2026](https://elplaw.in/wp-content/uploads/2026/03/Your-contract-is-not-a-consent-form-DPDP-Act-and-the-deliberate-rejection-of-contractual-necessity.pdf)

**Notice, security, breach, retention, SDF, cross-border**
- Notice must stand alone and be clear. It must itemise the personal data, state the specified purpose, and link to where the person can withdraw consent, exercise rights and complain to the Board. — [AZB](https://www.azbpartners.com/bank/update-indias-digital-personal-data-protection-framework-comes-into-effect/)
- Minimum security measures: encryption, masking or tokenisation; access controls; logging and monitoring; backups and continuity; keeping logs for 1 year; security clauses in processor contracts. The final rules list these as "such as", so they are illustrative. — [AZB](https://www.azbpartners.com/bank/update-indias-digital-personal-data-protection-framework-comes-into-effect/)
- Breaches: tell the Board without delay, then send a detailed report within 72 hours. Tell affected individuals without delay. Separately, CERT-In reporting is due within 6 hours. — [AZB](https://www.azbpartners.com/bank/update-indias-digital-personal-data-protection-framework-comes-into-effect/); [Taxmann on Rule 7](https://www.taxmann.com/post/blog/personal-data-breach-intimation-rule-7-dpdp)
- Retention: every fiduciary must keep personal data, traffic data and processing logs for at least 1 year for specified state purposes, then erase them unless another law requires longer. The 3-year inactivity erasure rule (with 48-hour prior notice) covers only large e-commerce, gaming and social media classes. — [AZB](https://www.azbpartners.com/bank/update-indias-digital-personal-data-protection-framework-comes-into-effect/)
- SDFs must run annual DPIAs and audits, check that their technical measures, including algorithmic software, do not put data principal rights at risk, and may face localisation. — [AZB](https://www.azbpartners.com/bank/update-indias-digital-personal-data-protection-framework-comes-into-effect/)
- As of late Nov 2026, no entity or class has been notified as an SDF. — [India Briefing](https://www.india-briefing.com/news/dpdp-removal-of-difficulties-order-2026-consent-data-audit-47274.html/); [The Privacy Labs](https://theprivacylabs.com/blogs/dpdp-13-november-2026-what-starts)
- Cross-border transfers are allowed except to countries the government restricts by notification (a negative list). — [AZB](https://www.azbpartners.com/bank/update-indias-digital-personal-data-protection-framework-comes-into-effect/)

**Penalties (Schedule to the Act)**
- Up to ₹250 crore for failing to take reasonable security safeguards (s.8(5)). Up to ₹200 crore for failing to notify a breach (s.8(6)) or breaching children's obligations. Up to ₹50 crore for other breaches. — [dpdpa.com Schedule text](https://dpdpa.com/theschedule.html); [Bar & Bench](https://www.barandbench.com/law-firms/view-point/companies-can-save-up-to-250-crore-navigating-the-dpdp-act-2023)
- EY puts SDF additional obligations at up to ₹150 crore. Other sources do not list this band. — [EY India PoV, Nov 2025](https://www.ey.com/content/dam/ey-unified-site/ey-com/en-in/pdf/2025/11/ey-india-dpdp-act-2023-and-rules-2025-pov.pdf)
- These are per-obligation ceilings. Quoting "₹250 crore" as the general exposure overstates most duties. — [Konfirmity](https://www.konfirmity.com/blog/dpdp-penalties)

### Inferences
- **What is in scope.** Invoice lines keyed to GSTIN or company (SKU, value, date, category) are not personal data under the Act, which covers data about an identifiable individual. The exception is proprietorship resellers, where the business is the individual: their name, mobile and purchase pattern arguably are personal data. Many small IT resellers are proprietorships, so this is material for CNL.
- **Design implication.** Keep contact persons in a separate CRM table. Let the model train and score on company-level features. Show salespeople a contact only at the point of action. Pseudonymise proprietor identities in model features.
- **CNL is unlikely to be an SDF** (none notified; criteria centre on volume and sensitivity at a national scale). Even so, AZB's note that SDFs must assess "algorithmic software" is a useful marker of where the regulator is heading.
- **Before 13 May 2027**, adopt the Rule 6 controls (encryption, RBAC, 1-year logs, processor clauses with the AI or cloud vendor), a 72-hour breach runbook, and notices or consent at customer onboarding. Building to the 12-month proposal is prudent, but it is not law.
- **Hosting.** Using an offshore LLM or cloud for scoring is allowed unless the destination is later blacklisted. Sending company-level, de-identified features avoids the issue entirely.

### Gaps
- I did not read the official Gazette text of the Rules (G.S.R. number) directly. Dates come from AZB, PIB and press summaries.
- I found no authoritative guidance (MeitY FAQ or Board order) specifically on B2B business-contact data or on proprietorship purchase data.
- I could not confirm whether a cross-border negative list has been notified as of Dec 2026. None was reported in the sources reviewed.

## 2. Messaging: internal sales nudges vs. customer marketing (TRAI TCCCPR, WhatsApp policy)

### Takeaway
Nudges sent to CNL's own salespeople are internal employee communications. They are not "commercial communication" to customers, so TCCCPR/DLT headers do not bite. If the system ever messages customers directly, TRAI's 140/1600 series and DLT rules apply to SMS and voice, and WhatsApp needs prior opt-in and approved templates.

### Cited Findings
- The TCCCPR Second Amendment (12 Feb 2025) limits commercial communication to designated headers or number series and bars plain 10-digit numbers for telemarketing. 140-series numbers are for promotional calls and 1600-series numbers for transactional and service calls. Penalties on senders and telemarketers went up. — [TRAI PR 11/2025](https://cms.trai.gov.in/sites/default/files/2025-02/PR_No.11of2025.pdf); [JSA Prism, Feb 2025](https://www.jsalaw.com/wp-content/uploads/2025/02/JSA-Prism-Telecommunications_February-2025_TCCCPR-amendments.Final_.pdf)
- Sector directions made 1600-series numbers mandatory for BFSI entities (19 Nov 2025) and IRDAI entities (17 Dec 2025). TRAI's clarification of 10 Jul 2026 says calls from 1600 numbers may not be tagged or blocked, and that 140 calls can be blocked through DND sector preferences. A draft Third Amendment was released in March 2026. Its final status is unconfirmed. — [TRAI PR 91/2026](https://trai.gov.in/sites/default/files/2026-07/PR_No91of2026.pdf); [Telangana Today, Nov 2026](https://telanganatoday.com/trai-clarifies-rules-for-1600-and-140-number-series-to-prevent-misinformation)
- WhatsApp Business Platform: a business needs opt-in before sending business-initiated messages outside the 24-hour customer-service window. The business decides the opt-in method and must make sure it complies with applicable law. — [Meta developer docs](https://developers.facebook.com/documentation/business-messaging/whatsapp/getting-opt-in)
- Business-initiated messages must use pre-approved templates in a category (marketing, utility or authentication). Meta can pause or reject templates. — [Infobip](https://www.infobip.com/en/blog/how-to-collect-whatsapp-business-opt-ins); [WhatsApp Business Messaging Policy](https://business.whatsapp.com/policy)
- Conflict: a Meta best-practice PDF says "WhatsApp-specific" opt-in is no longer required, while vendors still describe consent as required. — [Meta best-practice PDF, 2026](https://whatsappbusiness.com/wp-content/uploads/2026/04/Best-Practices-for-Marketing-Messages-on-WhatsApp-.pdf) vs. [Infobip](https://www.infobip.com/en/blog/how-to-collect-whatsapp-business-opt-ins)
- Per-user frequency caps on marketing messages apply in India, and messages over the cap may go undelivered. — [CleverTap](https://clevertap.com/blog/navigating-whatsapps-new-marketing-message-limits-a-comprehensive-guide/)

### Inferences
- **Internal nudges.** WhatsApp, email or in-CRM alerts to salespeople fall under employment processing (DPDP s.7(i)) for the salesperson's own number. Sending them through the WhatsApp Business API to employees probably uses "utility"-type templates. Email or in-app alerts avoid template and cost friction entirely.
- **Customer data in nudges.** Keep it to the company name plus the recommendation. Avoid pasting customer contact PII into third-party chat threads, since WhatsApp is a processor-like channel with its own retention.
- **If extended to customer marketing** (for example, auto-sending offers to resellers), you need DPDP consent (from May 2027), WhatsApp opt-in and templates, DLT registration for SMS, and 140 or 1600 numbering for calls.

### Gaps
- I found no TRAI statement on whether B2B messages to business numbers are exempt from TCCCPR. The regulations are generally read as covering all subscribers.
- The final text of the TCCCPR Third Amendment (2026) was not located.

## 3. AI governance in India: MeitY India AI Governance Guidelines (Nov 2025)

### Takeaway
The Guidelines (5 Nov 2025) are non-binding and principles-based, with no AI-specific statute. They recommend transparency, explainability frameworks, bias detection, human-in-the-loop at critical decision points, and grievance redressal. For a low-risk internal B2B recommender, these are good-practice expectations rather than legal duties. Building them in (reason codes, a human salesperson decides, feedback and override logs) is cheap insurance.

### Cited Findings
- MeitY released the India AI Governance Guidelines on 5 Nov 2025 under the IndiaAI Mission. — [PIB PRID 2186639](https://pib.gov.in/PressReleasePage.aspx?PRID=2186639); [All India Radio](https://www.newsonair.gov.in/meity-unveils-india-ai-governance-guidelines-to-promote-safe-and-responsible-ai-adoption)
- There are seven sutras: Trust; People First; Innovation over Restraint; Fairness & Equity; Accountability; Understandable by Design; Safety, Resilience & Sustainability. The document has four parts (principles, recommendations across six pillars, an action plan, practical guidance). — [Mondaq](https://www.mondaq.com/india/new-technology/1704828/meity-releases-india-ai-governance-guidelines-with-deliberate-focus-on-enabling-innovation-over-restraint); [SCC Online](https://www.scconline.com/blog/post/2025/11/06/meity-launches-india-ai-governance-guidelines-under-indiaai-mission-2025/)
- The Guidelines favour voluntary, risk-proportionate measures over compliance-heavy regulation, and amending existing laws (IT Act, DPDPA) over a new AI law. — [Khaitan & Co ERGO, 11 Nov 2025](https://www.khaitanco.com/sites/default/files/2025-11/ERGO%20-%20India%20AI%20Governance%20Guidelines%20-%2011%20November%202025.pdf)
- They recommend that organisations deploying AI set up accessible grievance redressal mechanisms. — [Khaitan ERGO](https://www.khaitanco.com/sites/default/files/2025-11/ERGO%20-%20India%20AI%20Governance%20Guidelines%20-%2011%20November%202025.pdf)
- They recommend human-in-the-loop safeguards at critical decision points, and circuit breakers where oversight is ineffective. — [Khaitan ERGO](https://www.khaitanco.com/sites/default/files/2025-11/ERGO%20-%20India%20AI%20Governance%20Guidelines%20-%2011%20November%202025.pdf)
- Recommended techno-legal tools: privacy-enhancing technologies, bias detection and mitigation, explainability frameworks, content provenance, and DEPA-style consent architecture. — [Khaitan ERGO](https://www.khaitanco.com/sites/default/files/2025-11/ERGO%20-%20India%20AI%20Governance%20Guidelines%20-%2011%20November%202025.pdf)
- They flag tension with the DPDPA: rights such as access, correction and deletion are hard to honour once data is embedded in models, and so is purpose limitation. They recommend clarifying this, with legislative amendment if needed. — [Khaitan ERGO](https://www.khaitanco.com/sites/default/files/2025-11/ERGO%20-%20India%20AI%20Governance%20Guidelines%20-%2011%20November%202025.pdf)
- They propose a national AI incident database with confidential, non-punitive reporting. — [Khaitan ERGO](https://www.khaitanco.com/sites/default/files/2025-11/ERGO%20-%20India%20AI%20Governance%20Guidelines%20-%2011%20November%202025.pdf)
- They draw on the RBI FREE-AI framework (Aug 2025). Sector regulators keep enforcement and MeitY coordinates. — [Mondaq](https://www.mondaq.com/india/new-technology/1704828/meity-releases-india-ai-governance-guidelines-with-deliberate-focus-on-enabling-innovation-over-restraint)

### Inferences
- **Mapping for the recommender.**
  - "Understandable by Design": show 2–3 reason codes per recommendation, for example "bought 40 laptops in Q2, no docking or warranty attach; peers with a similar profile attach 30%".
  - "Accountability" and human oversight: the salesperson accepts or rejects. No auto-pricing or auto-credit decisions.
  - "Fairness": monitor that recommendations and credit-linked offers do not systematically exclude small or regional resellers.
  - Grievance: an internal channel for sales staff to flag bad recommendations, with logs kept.
- **Avoid the DPDP–AI friction.** Do not train on contact-person PII. If personal data feeds features, keep it out of model weights (feature-store lookups) so erasure requests can be honoured.
- **Credit terms are higher-risk.** If CNL later uses the model to set credit limits or terms, risk rises (fairness, explainability to the customer). Keep that out of scope or behind a separate review.

### Gaps
- I could not read the primary Guidelines PDF (the PIB page returned 403). Details come from Khaitan, Mondaq and SCC summaries.
- I found no 2026 MeitY advisory specific to recommendation systems or B2B sales AI.

## 4. Competition law angle (distributor ↔ OEMs/principals)

### Takeaway
This matters only if CNL shares one OEM's or one reseller's competitively sensitive data (prices, margins, sell-out volumes) with competing principals or resellers. The 2023 amendment's hub-and-spoke proviso to s.3(3) can reach a distributor acting as the "hub". An internal recommender that uses CNL's own sales data for its own selling is low-risk.

### Cited Findings
- The Competition (Amendment) Act 2023 codified hub-and-spoke cartels through a proviso to s.3(3). It can reach an enterprise that is not in the same line of business but intends to participate in furthering a cartel. — [SCC Online](https://www.scconline.com/blog/post/2023/10/05/navigating-hub-and-spoke-cartel-in-india-an-analytical-overview-of-new-provision/); [Wolters Kluwer Competition Blog](https://legalblogs.wolterskluwer.com/competition-blog/2023-amendments-to-indian-competition-law-bringing-down-the-hammer-on-anti-competitive-conduct-part-2/)
- Commentators say distributors and manufacturers acting as hubs may need compliance steps. Read broadly, the provision may catch passive information exchange. Others say ordinary-course bilateral exchange is unlikely to attract liability. — [Mondaq "hub and spoke cartels: an introduction"](https://www.mondaq.com/india/antitrust-eu-competition/1751224/hub-and-spoke-cartels-an-introduction); [Mondaq "intent dilemma"](https://www.mondaq.com/india/antitrust-eu-competition/1652238/the-intent-dilemma-in-hub-and-spoke-offences)
- Sources give the effective date as 18 May 2023 or 18 July 2023. — [Business Standard](https://www.business-standard.com/opinion/specials/removing-legal-ambiguity-on-hub-and-spoke-provisions-empowers-cci-123071700379_1.html); [Legal500](https://www.legal500.com/developments/?p=35920)

### Inferences
- **Guardrails.**
  - Outputs to salespeople must not show one OEM's net pricing, rebates or sell-out data next to a competing OEM's.
  - Do not feed OEM-confidential programme data (special bid prices, back-end rebates) into cross-OEM "solution bundle" scoring unless the OEM agreement permits it.
  - Aggregate any market-intelligence outputs shared back to principals.
- **Exclusive dealing and tying (s.3(4)).** Bundle nudges that push a customer to buy brand X only if they take brand Y could raise tie-in issues if CNL had market power. As a mid-sized distributor that is unlikely, but avoid making bundles conditional.

### Gaps
- I found no CCI case applying the new proviso to IT distributors, nor any CCI guidance on algorithmic recommendation in distribution.

## 5. Legitimate external / business data signals

### Takeaway
The safest, richest signal is CNL's own transaction data: sales invoices, its own e-invoice (IRN) data, and GSTR-1 outward supplies, which it generates itself. Public GSTIN lookup (status, filing regularity, and annual aggregate turnover band once logged in) is fine for verification and segmentation. GST-via-Account Aggregator and credit-bureau data are lending-oriented, consent-gated channels. They are not designed for sales targeting, so treat them as out of scope unless the customer consents for a credit purpose. Public tender data (GeM, CPPP) is useful as demand signals for government-facing resellers. No official bulk reuse licence was found, and award data is partly captcha-gated.

### Cited Findings
**GSTIN public lookup**
- The GST portal's "Search Taxpayer" by GSTIN shows registration details. After login it shows more: names of proprietor, directors or promoters, e-way bill history, **Annual Aggregate Turnover**, and % of tax paid in cash. — [GST tutorial – Search Taxpayer manual](https://tutorial.gst.gov.in/userguide/taxpayersdashboard/Search_Taxpayer_manual.htm); [GST FAQ](https://tutorial.gst.gov.in/userguide/taxpayersdashboard/Search_Taxpayer.htm)
- AATO is shown in Search Taxpayer to post-login users. Sources conflict on whether it is visible before login. — [West Bengal CT dept, functionality note](https://comtax.wb.gov.in/GST/functionalities_FO.html)

**GST through Account Aggregator**
- The RBI added GSTN as a Financial Information Provider in the AA framework (Nov 2022). The shared financial information is GSTR-1 and GSTR-3B, with the Department of Revenue as regulator for this purpose. — [RBI notification](https://rbi.org.in/Scripts/BS_NBFCNotificationView.aspx?Id=12412)
- Consent comes from the taxpayer's primary authorised signatory. One-time and recurring fetches are both possible, and data goes back up to 18 months. Financial Information Users are regulated entities, typically lenders. — [Sahamati deck](https://sahamati.org.in/wp-content/uploads/2022/12/GST-as-FIP-on-AA_Deep-Dive_Session.pdf); [FinBox](https://www.finbox.in/blog/how-gstn-on-account-aggregator-can-help-msme-lenders)

**Credit bureaus**
- TransUnion CIBIL's CMR (rank 1–10) predicts 12-month default for MSMEs with credit exposure up to ₹50 crore. It is derived from the Company Credit Report built on lender data. — [CIBIL](https://www.cibil.com/cibilrank1m); [CIBIL CMR collateral](https://www.transunioncibil.com/content/dam/transunion-cibil/business/collateral/report/cibil-creditvision-cmr.pdf)
- CIBIL says suppliers and procurement teams often review business credit information before extending trade credit. — [CIBIL blog](https://www.cibil.com/blog/what-is-a-company-credit-report-why-does-every-business-need-one)

**Public tenders**
- GeM integrates with CPPP as a single access point for government tender information. GeM's CPPP pages disclaim accuracy. — [PIB, Aug 2026](https://static.pib.gov.in/WriteReadData/specificdocs/documents/2026/aug/doc202688948401.pdf); [GeM CPPP page](https://gem.gov.in/cppp/2883)
- Third-party scrapers claim GeM bid results (L1–L8 and prices), but say CPPP/GePNIC award notices are captcha-protected. — [Apify GeM/CPPP actor](https://apify.com/foxlabs/india-government-tenders)

### Inferences
- **Own e-invoice and GSTR-1 data.** This is CNL's own statutory record of its outward supplies. Using it for internal analytics is the same as using its ERP sales data. No third-party consent is needed, since it is company-level and CNL's own record. Buyers' GSTR-2B shows CNL's invoices to them, which is no new information to CNL.
- **Customer GSTIN verification and turnover band.** Use this for segmentation (wallet-size estimate) through the official portal or a GSP API. The ToS for any GSP-based bulk lookups need checking. Do not scrape behind login at scale.
- **AA and credit bureau data.** Under CICRA 2005, bureau reports are generally available to member credit institutions. This is my inference, as I found no source confirming whether a non-lender distributor can pull reports without the business's consent. Practical route: use bureau or GST-AA data only in credit-limit workflows with the customer's explicit consent, never as a covert sales-targeting feature.
- **Tender signals.** Monitor GeM/CPPP bids for categories CNL distributes (printers, AV, networking, surveillance) and map them to reseller customers who sell to government. Respect portal terms and do not bypass captchas.
- **MCA data** (company master data, directors, filed financials via MCA21 V3) is public or for a fee. It suits firmographics for private limited companies, but not proprietorships.

### Gaps
- No primary source was found on MCA21 data reuse terms or the cost of bulk access.
- No source was found on GSP or e-invoice API terms restricting analytics use of CNL's own e-invoice data. I assess this as low risk, but it is unverified.
- No source confirms whether CIBIL commercial reports are available to non-member suppliers. CICRA access rules were not checked in primary text.
- No official GeM or CPPP open-data licence was found.

## 6. Contractual constraints (OEM/principal agreements, sell-out reporting)

### Takeaway
I found no public source on CNL's specific OEM contracts. Distribution agreements typically require the distributor to report sell-out (reseller-level sales) to the OEM for rebates and programmes, and typically restrict how OEM-confidential pricing and programme data may be used. The recommender should honour these clauses through data tagging and access controls.

### Cited Findings
- Creative Newtech (formerly Creative Peripherals and Distribution) describes itself as a distribution and marketing partner for global IT, imaging and lifestyle brands. Brands cited include AOC, GoPro, Honeywell, Olympus, Philips, Samsung, Transcend, Zeiss and Panasonic. — [TradingView company profile](https://my.tradingview.com/chart/CREATIVE/ascGiyDZ-CREATIVE-has-become-Active-Can-it-become-Explosive)

### Inferences
- **Sell-out reporting is two-way.** CNL likely already shares reseller-level sell-out with OEMs, which means reseller identities and volumes leave CNL. If those resellers are proprietorships, that is personal-data sharing with a third party. From May 2027, CNL's reseller onboarding notice should disclose it.
- **Tag data by source.** Mark each record as CNL-owned, OEM-confidential or third-party, and restrict cross-OEM use of OEM-confidential fields. This ties back to the competition guardrails in section 4.
- **Contract review.** Check each principal agreement for (a) confidentiality of price lists and special bid data, (b) use-restriction clauses ("solely for distributing the Products"), and (c) audit rights over distributor systems. Some OEMs may also require approval before their data goes to third-party AI or cloud vendors.

### Gaps
- No access to CNL's distribution agreements, nor to standard India IT-distribution contract templates. This needs internal legal review.
- No public reporting found on Indian OEMs' policies on distributors using AI over programme data.
