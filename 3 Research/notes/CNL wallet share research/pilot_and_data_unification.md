# Pilot design, measurement and de-risking for AI cross-sell / next-best-action (NBA), plus multi-division data unification

Research date: 2026-12-03. About 16 tool calls. Most published "results" for sales AI are vendor or consultant claims, or self-reported surveys. The only randomized B2B salesforce field experiment I found and read is about pricing, not cross-sell. Weight the evidence accordingly.

## 1. Experimental designs for sales-AI pilots (randomization unit, stepped-wedge, DiD, matched controls, contamination, power/MDE)

### Takeaway
The closest rigorous precedent randomized at the **salesperson** level inside one B2B firm, and it found an 11% profit lift on treated quotes. With a small account base, a cluster design (randomize sellers or territories, with accounts nested inside) is needed to limit spillover. A stepped-wedge rollout is a credible way to give every seller the tool by month 6 and still keep a causal comparison. Expect power to be fragile with few clusters.

### Cited Findings
- **Karlinsky-Shichor & Netzer, "Automating the B2B Salesperson Pricing Decisions"** (B2B aluminum retailer):
  - They built a model of each salesperson's own pricing policy and showed its price in real time inside the CRM. Sellers could adjust their price.
  - Salespeople were randomly assigned to treatment or control.
  - Showing the model price raised profits on treated quotes by **11%** versus control.
  - Humans beat the model on "special quotes with unique or complex characteristics." A hybrid that sends each quote to either the model or the human did better than either alone.
  - Source: [Columbia Business School working paper / SSRN 3368402](https://business.columbia.edu/sites/default/files-efs/citation_file_upload/Automating_the_B2B_Salesperson1_0.pdf)
- **Telemarketing field experiment (Jia et al. 2024, as summarized in a review):** 3,144 customers were randomly assigned to 40 human sales agents, with or without an AI assistant. Productivity rose **15%**, and by up to **30%** for less-experienced agents. — [arXiv review "AI and jobs"](https://arxiv.org/pdf/2509.15265)
- **AI sales coaching:** Three randomized field experiments found that agents in the AI-plus-human condition outperformed those who learned from humans alone or AI alone, for both bottom- and top-ranked agents. — [Texas A&M Mays summary](https://news.mays.tamu.edu/sales-leadership-institute/2021/08/artificial-intelligence-coaches-for-sales-agents-caveats-and-solutions)
- **GenAI in online retail (Management Science, 2026):** Effects ranged from no detectable impact to **16.3%**, depending on how much GenAI added relative to the firm's existing practice. This is a reminder that lift depends on the baseline. — [Fang et al., Management Science](https://pubsonline.informs.org/doi/10.1287/mnsc.2026.00623)
- **Peer effects on cross-selling (contamination risk):** A study of 231 industrial salespeople in 55 teams found team differences explain **37%** of the variance in cross-selling behavior, and that team norms shape individual effort. Randomizing individuals within a team therefore risks spillover. The same paper says up to **75%** of cross-selling initiatives fail, mostly for salesforce-related reasons. — [Journal of the Academy of Marketing Science, s11747-012-0304-7](https://link.springer.com/article/10.1007/s11747-012-0304-7)
- **Stepped-wedge design (power):**
  - Stepped-wedge can need fewer clusters than a parallel cluster trial, especially when the ICC (intraclass correlation) is high or clusters are large. A parallel design stays more efficient when the ICC or cluster size is small. — [PMC4687983](https://pmc.ncbi.nlm.nih.gov/articles/PMC4687983); [PMC4659309, design effect for stepped wedge](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4659309/)
  - Analytical power matched simulation with as few as **8 clusters** when bias-corrected estimating equations were used. — [PMC search result set: PMC6461045 / PMC9074087](https://pmc.ncbi.nlm.nih.gov/articles/PMC6461045)
  - Realized power "might be substantially higher or lower than that estimated" when clusters are few or vary in size. — [arXiv 2009.05171](https://arxiv.org/pdf/2009.05171)
  - Design overview: [NIH Research Methods Resources, SW-GRT](https://researchmethodsresources.nih.gov/methods/SWGRT)
- **Variance reduction:** CUPED uses pre-period data on the same units to cut variance caused by random imbalance. Its gain depends on how strongly the pre-period metric correlates with the outcome. — [Datadog CUPED docs citing Deng et al. 2013](https://docs.datadoghq.com/experiments/statistics/cuped/); [Lin & Crespo 2024, arXiv 2410.09027](https://www.arxiv.org/pdf/2410.09027); [Deng et al. 2023, arXiv 2312.02935](https://arxiv.org/pdf/2312.02935)
- **A cautionary non-design:** Microsoft's internal Copilot-for-Sales analysis compared usage cohorts (high, medium, low, inactive) with no control group, no matching and no DiD.
  - It reported a **9.4%** rise in revenue per seller and **20%** more won deals for a cohort, plus about **5%** more pipeline.
  - It describes these as correlations with usage.
  - It recommends at least **50**, ideally more than **100**, people per reporting function.
  - Source: [Microsoft Tech Community](https://techcommunity.microsoft.com/blog/microsoft365copilotblog/how-we-measured-the-business-impact-of-copilot-on-sales-at-microsoft/4402144)

### Inferences
- **Recommended randomization unit:** the seller, or a seller team or territory where teams share accounts, with every account owned by that seller following the seller's arm.
  - Randomizing individual accounts within one seller's book is cheaper in sample size, but sellers will carry learned behavior to control accounts. That pushes the measured effect toward zero.
  - Randomizing territories is the cleanest guard against spillover, but it leaves very few clusters.
- **Practical design for 6 months:** a stratified cluster RCT in months 1–3, then a stepped-wedge rollout of the remaining clusters in months 4–6.
  - Stratify on division, region, prior-year revenue and seller tenure.
  - Pre-register DiD as the backup analysis, with matched controls built from 12–24 months of pre-period history.
- **Standard cluster design effect:** DE = 1 + (m − 1) × ICC, where m is accounts per seller. This textbook formula is not taken from the sources above. With 40 accounts per seller and an ICC of 0.05, DE is about 3, so an account-level sample-size estimate must roughly triple.
- **Power with a few hundred to a few thousand accounts:** revenue lift is underpowered. Primary power should rest on a binary, high-frequency outcome, such as "account bought a new product category in the window" or "opportunity created on the recommended product". Revenue becomes a secondary or confirmatory metric.
  - The planning MDE should be stated as a relative lift. The 10–30% range in the benchmarks below is a plausible ceiling, not something to plan on.
  - CUPED on prior-year spend per account should cut the required sample materially for revenue metrics.
- **Contamination checks:**
  - Log when control sellers view recommendations (access control).
  - Watch shared accounts and key-account teams.
  - Watch manager-level spillover: one manager coaching both arms.

### Gaps
- I found no published randomized field experiment of a **cross-sell / NBA** tool for B2B sellers with reported revenue effects. Evidence comes from pricing, telemarketing and coaching analogues.
- I found no published ICC values for B2B account-level purchase outcomes. The pilot should estimate them from historical data before choosing the design.

## 2. Attribution: recommendation → action → opportunity → revenue; incrementality; leading vs lagging metrics

### Takeaway
Measure incrementality by comparing treated and control groups (arms), not by matching recommendations to closed deals. Usage-cohort comparisons, like Microsoft's, are confounded by self-selection. The funnel log (recommendation ID → seller action → opportunity ID → order line) is for diagnostics and adoption, not for causal claims.

### Cited Findings
- **Microsoft's usage-cohort method:**
  - The article itself flags that heavy users may have been more motivated or higher-performing beforehand. It does not state baselines or cohort sizes.
  - Metrics used: revenue per seller (primary), % of deals won, pipeline size and generation, deal velocity, pipeline hygiene, and feature-level usage.
  - The "high usage" bar was set to rise from at least 50% daily use toward about 60% by year two.
  - Source: [Microsoft Tech Community](https://techcommunity.microsoft.com/blog/microsoft365copilotblog/how-we-measured-the-business-impact-of-copilot-on-sales-at-microsoft/4402144)
- **Forrester TEI studies model a composite organization from interviews, not a controlled group.** Forrester tells readers to substitute their own estimates.
  - The projected TEI for Microsoft 365 Copilot for Sales estimates **3.5%–8.2%** total revenue uplift from more deals worked, better win rates and larger deal sizes. — [Forrester projected TEI, Oct 2024](https://tei.forrester.com/go/Microsoft/CopilotforSales/docs/Microsoft_365_Copilot_for_Sales.pdf)
- **Cross-selling profit is U-shaped:** "low or mediocre levels of cross-selling performance may actually result in lower firm EBITDA than conducting no cross-selling at all." So the pilot should track margin, not only revenue. — [IJRM 2020 (Hom et al.)](https://apps.unive.it/avvisi/download/326434/allegato_1/Cross-selling%20structure%20organization%20Hom%20IJRM_2020%20examole%20research%20gap%20survey%20design.pdf)
- **McKinsey practice description:** sellers get prioritized lead lists embedded in the CRM, tagged as upsell or cross-sell with an estimated deal value. One propensity-model example cites **10%** higher conversion and **5%** sales uplift. — [McKinsey, Unlocking profitable B2B growth through gen AI](https://www.mckinsey.com/capabilities/growth-marketing-and-sales/our-insights/unlocking-profitable-b2b-growth-through-gen-ai); [McKinsey, Insights to impact](https://www.mckinsey.com/capabilities/tech-and-ai/our-insights/insights-to-impact-creating-and-sustaining-data-driven-commercial-growth)

### Inferences
- **Metric hierarchy** (my synthesis, not from one source):
  - **Adoption and leading indicators (weeks 2–8):**
    - recommendation view rate
    - acceptance or dismissal rate, with a reason code
    - share of actions taken within SLA (for example, 5 working days)
    - recommended-product opportunities created per seller
  - **Mid-funnel indicators (months 2–5):**
    - pipeline value on recommended products
    - stage conversion
    - win rate on recommended versus seller-originated opportunities
    - cycle time
  - **Lagging indicators (months 4–6+), compared between arms:**
    - products or categories per account
    - attach rate of solutions or bundles
    - revenue and gross margin per account
    - share of wallet, where a wallet estimate exists
    - recurring-revenue share
    - NRR, which will only be indicative within 6 months
- **Primary endpoint:** pick one in advance, for example "% of accounts with a new-category purchase or a qualified cross-sell opportunity". Treat revenue per account (CUPED-adjusted, DiD) as the key secondary endpoint, so the pilot does not hunt for significance across many metrics.
- **Attribution keys:** stamp each opportunity with the recommendation ID. A recommended-product order line within N days of acceptance counts as "influenced". Report influenced revenue separately from the incremental revenue estimated by the arm comparison.
- **Cannibalisation check:** compare total account revenue, not only recommended-SKU revenue, between arms.

### Gaps
- I found no published benchmark for NBA "acceptance rate" or "action within SLA" in B2B. Baselines must come from the pilot itself or a pre-pilot shadow mode.

## 3. Benchmarks: published uplift, adoption and drop-off

### Takeaway
Published uplift claims cluster around **5–20%** for sales or cross-sell, with outliers at 30–40%. Almost all come from vendors or consultants, or are correlational. The randomized evidence (11% profit, 15% productivity) sits at the low end. Use 5–10% as a planning case and 20%+ as a stretch case.

### Cited Findings
- **AWS × BCG pilot (Feb–Apr 2024), global software provider, North America:**
  - Propensity models used more than 3,000 features across 3 AWS services and 6 Marketplace ISV products.
  - Reported as "exceeding 20–30 percent uplift target" and producing 65% of regional pipeline.
  - The exact uplift achieved is not stated in the snippet.
  - Source: [AWS Partner success: BCG](https://aws.amazon.com/partners/success/bcg)
- **BCG claims:**
  - A telco client got a **40% conversion uplift** from AI-driven cross-sell at scale.
  - Clients using BCG's solution report up to **20%** more upsell and cross-sell, up to **50%** more customer acquisition, and up to **40%** higher lifetime value.
  - These are company-reported results without control details.
  - Sources: [BCG Gamma, AI-powered customer management](https://www.bcg.com/en-br/beyond-consulting/bcg-gamma/ai-powered-customer-management); [BCG 2025, How AI agents will transform B2B sales](https://www.bcg.com/publications/2025/how-ai-agents-will-transform-b2b-sales)
  - The "75% better cross-sell" figure in a BCG deck is a projection resting on an assumption, not a result. — [BCG Executive Perspectives, Aug 2024](https://media-publications.bcg.com/BCG-Executive-Perspectives-Future-of-Sales-with-AI-EP2-5Aug2024.pdf)
- **McKinsey:**
  - CustomerOne marketing claims a **10–20%** revenue uplift. — [McKinsey CustomerOne](https://www.mckinsey.com/capabilities/growth-marketing-and-sales/solutions/customerone/sales-growth-pricing)
  - A B2B packaging case reports a **10×** cross-sell revenue increase in 8 weeks versus the prior 10 months. This is an anecdote with no control. — [McKinsey, Growth amid uncertainty](https://www.mckinsey.com/capabilities/growth-marketing-and-sales/our-insights/growth-amid-uncertainty-jump-starting-b2b-sales-performance)
- **Salesforce State of Sales, 6th edition (2024):** 5,500 sales professionals in 27 countries, vendor survey.
  - **83%** of AI-using teams grew revenue, versus **66%** of teams without AI.
  - **81%** of teams are experimenting with or have adopted AI.
  - Only **35%** fully trust their organization's data accuracy.
  - Source: [Salesforce news, sales AI statistics 2024](https://salesforce.com/news/stories/sales-ai-statistics-2024)
- **Gartner (survey of 1,026 B2B sellers, Jan–Mar 2024):**
  - Sellers who partner effectively with AI are **3.7×** more likely to meet quota. This is correlational.
  - **72%** feel overwhelmed by the skills the job requires, and **50%** by the amount of technology.
  - Source: [Gartner press release, 2024-09-16](https://www.gartner.com/en/newsroom/press-releases/2024-09-16-gartner-sales-survey-reveals-sellers-who-partner-with-ai-re-three-point-seven-times-more-likely-to-meet-quota)
- **Gartner (May 2026):** sales organizations that provide AI-enabled next-best actions are **2.6×** more likely to achieve commercial growth. That is the headline. The release page returned HTTP 403, so I could not verify sample or method. — [Gartner press release, 2026-05-20](https://www.gartner.com/en/newsroom/press-releases/2026-05-20-gartner-survey-finds-sales-organizations-that-provide-ai-enabled-next-best-actions-are-two-point-six-times-more-likely-to-achieve-commercial-growth)
- **Gartner article on trust:**
  - When AI launches to the whole salesforce without targeted proof of value, "sellers remain skeptical, adoption lags and usage is superficial."
  - Sellers ignore AI advice that is too generic or factually wrong for their deals.
  - Source: [Gartner, Why sellers don't trust AI](https://www.gartner.com/en/articles/ai-for-sellers)
- **Forrester TEI (Salesloft, vendor-commissioned):** **12%** higher closed/won rate. — [Forrester TEI of Salesloft](https://tei.forrester.com/go/salesloft/salesloft/docs/TheTEIOfSalesloft.pdf)
- **Salesforce Industry Clouds TEI:** describes shorter cycles, higher win rates and surfaced cross-sell from unified data, but the excerpt gives no figure. — [Forrester TEI, Salesforce Industry Clouds](https://tei.forrester.com/go/salesforce/industryclouds/)

### Inferences
- Survey "N× more likely" statistics are association, not effect size. Don't use them for an MDE.
- Credible prior for an MDE: a **5–15%** relative lift in cross-sell conversion or new-category purchase. That spans the randomized analogues (11–15%) and the conservative consultant figures.

### Gaps
- I found no published numbers on seller usage drop-off curves for NBA tools (week-over-week active-use decay). Gartner's statements are qualitative.

## 4. Failure modes and mitigations

### Takeaway
The dominant risks are adoption and trust: generic or wrong recommendations, too much tech, and poor data accuracy. Organizational dynamics come next: team norms, and cross-selling that lowers margin. Mitigate with a targeted proof of value, in-workflow delivery, a reason code on dismissal, a cap on recommendations, a human-override path, and margin-aware metrics.

### Cited Findings
- **Low adoption and superficial use** after broad launches without proof of value, and sellers ignoring advice that is generic or factually wrong. — [Gartner, Why sellers don't trust AI](https://www.gartner.com/en/articles/ai-for-sellers)
- **Tech overload, an alert-fatigue proxy:** 50% of sellers are overwhelmed by the amount of technology. — [Gartner 2024](https://www.gartner.com/en/newsroom/press-releases/2024-09-16-gartner-sales-survey-reveals-sellers-who-partner-with-ai-re-three-point-seven-times-more-likely-to-meet-quota)
- **Data trust:** only 35% of sales professionals fully trust their data's accuracy. — [Salesforce 2024](https://salesforce.com/news/stories/sales-ai-statistics-2024)
- **Model blind spots:** the model loses information that can't be coded. Humans win on complex or special cases, so a hybrid that routes those cases to humans did best. — [Karlinsky-Shichor & Netzer](https://business.columbia.edu/sites/default/files-efs/citation_file_upload/Automating_the_B2B_Salesperson1_0.pdf)
- **Team norms and reputation drive cross-selling effort.** Up to 75% of cross-selling initiatives fail, mostly for salesforce-related reasons. — [JAMS, s11747-012-0304-7](https://link.springer.com/article/10.1007/s11747-012-0304-7)
- **Margin risk:** mediocre cross-selling can lower EBITDA below the no-cross-sell level. — [IJRM 2020](https://apps.unive.it/avvisi/download/326434/allegato_1/Cross-selling%20structure%20organization%20Hom%20IJRM_2020%20examole%20research%20gap%20survey%20design.pdf)
- **Investment disappointment:** a 2025 Gartner CSO survey found AI and tech investments not meeting expectations. Organizations that prioritize upskilling sellers on AI are 2.4× more likely to achieve strong revenue growth. These figures were reported in search snippets and not fetched. — [Gartner newsroom, via search](https://www.gartner.com/en/newsroom/press-releases/2026-05-20-gartner-survey-finds-sales-organizations-that-provide-ai-enabled-next-best-actions-are-two-point-six-times-more-likely-to-achieve-commercial-growth)

### Inferences
- **Mitigation checklist for the pilot plan:**
  1. Deliver 3–5 recommendations per seller per week inside the CRM, each with a "why" (evidence) and an estimated value.
  2. Make dismissal one click with a reason code, and feed it back into the model.
  3. Run 2–4 weeks of shadow mode to calibrate precision before sellers see output.
  4. Pick champion sellers per division and have managers review recommendations weekly.
  5. Credit cross-division sales to both divisions (compensation and credit rules) to defuse channel conflict.
  6. Monitor drift monthly: acceptance rate and precision@k by segment.
  7. Guard against gaming: count only qualified opportunities with an order line, and audit opportunities created and then closed-lost within days.
  8. Report margin and total-account revenue alongside recommended-SKU revenue.
- **Scale and stop criteria** (proposed, not sourced):
  - **Scale** if, at the pre-registered month-4/5 readout, the primary endpoint lifts at least the MDE (for example, ≥10% relative) with a CI excluding zero, margin is not worse, and weekly active use is ≥50–60% of treated sellers. The 50–60% mirrors Microsoft's "high usage" threshold.
  - **Iterate** if adoption is fine but there is no lift.
  - **Stop or rework** if weekly active use stays below about 30% after month 2 despite enablement, or data-quality KPIs miss their targets.

### Gaps
- I found no quantified drift or alert-fatigue rates specific to sales NBA tools.

## 5. Data unification across divisions: entity resolution, MDM, data quality, architecture, tools

### Takeaway
For India-based B2B accounts, use a layered match key: **PAN** (characters 3–12 of the GSTIN) for the legal entity, **GSTIN** for the state registration, and fuzzy name plus address only when no tax IDs exist. Then run probabilistic linkage (Splink: Fellegi–Sunter with EM, scales on DuckDB or Spark) to produce a golden account record and an account hierarchy for a customer-360 table in the warehouse or lakehouse.

### Cited Findings
- **GSTIN structure:**
  - Characters 3–12 of a GSTIN are the holder's PAN. One PAN can hold several GSTINs, one per state.
  - A mismatch between the PAN embedded in a GSTIN and the PAN on file signals different legal entities.
  - PAN-to-GSTIN lookup APIs exist.
  - Sources: [Cashfree, PAN to GSTIN](https://www.cashfree.com/docs/secure-id/know-your-business/pan-to-gstin); [HyperVerge, GST verification](https://hyperverge.co/blog/gst-verification-overview-benefits-verification-steps/); [Tally, supplier GSTIN checklist](https://tallysolutions.com/gst/supplier-gstin-verification-checklist-before-booking-purchases/)
- **Practitioner dedup sequence:** exact GSTIN match on different names first, then fuzzy name matching ("Infosys Limited" vs "Infosys Ltd"). — [AI Accountant, vendor master data](https://www.aiaccountant.com/blog/vendor-master-data-management-clean)
- **ERP support:** Microsoft Dynamics 365 Finance supports a GSTIN master per legal entity, which shows the one-to-many entity-to-registration model. — [Microsoft Learn, GSTIN master](https://learn.microsoft.com/en-us/dynamics365/finance/localizations/apac-ind-gst-define-gstin-numbers-number-sequences)
- **Splink:**
  - Implements the Fellegi–Sunter model and estimates parameters with Expectation-Maximisation.
  - Splink 4 runs on several SQL backends, including DuckDB and Spark.
  - Built by the UK Ministry of Justice and used in UK government.
  - Sources: [Splink Fellegi–Sunter guide](https://moj-analytical-services.github.io/splink/topic_guides/theory/fellegi_sunter.html); [GOV.UK, Splink](https://www.gov.uk/government/publications/joined-up-data-in-government-the-future-of-data-linking-methods/splink-mojs-open-source-library-for-probabilistic-record-linkage-at-scale); [PyPI splink](https://pypi.org/pypi/splink/)
- **Tool comparisons** (biased sources, flagged):
  - A competing-library author reports dedupe failing beyond about 2M records from memory limits. In the same author's 10K test, Splink was fastest, but its F1 fell to 0.728 on non-PII-like data and it needed explicit configuration. — [DEV Community comparison (author builds a competitor)](https://dev.to/benzsevern/goldenmatch-vs-splink-vs-dedupe-vs-recordlinkage-a-practical-comparison-1akf)
  - A Commonwealth Bank team's enterprise ER pipeline paper calls Splink unsuitable for high-precision enterprise use. That team built its own pipeline. — [arXiv 2508.03767](https://arxiv.org/html/2508.03767v1)
  - Zingg is ML-based ER on Spark. AWS documents running it in Glue. I found no independent benchmark. — [AWS Big Data Blog, Zingg in Glue](https://aws.amazon.com/blogs/big-data/entity-resolution-and-fuzzy-matches-in-aws-glue-using-the-zingg-open-source-library)
  - Reference architecture for scalable ER: [Resolvi, arXiv 2503.08087](https://arxiv.org/html/2503.08087v2)
- **Value of unified data, vendor framing:** unified customer, product and engagement data shortens cycles, raises win rates and surfaces cross-sell opportunities. — [Forrester TEI, Salesforce Industry Clouds](https://tei.forrester.com/go/salesforce/industryclouds/)
- **Data trust problem:** 35% fully trust their data. — [Salesforce 2024](https://salesforce.com/news/stories/sales-ai-statistics-2024)

### Inferences
- **Proposed data model:**
  - `party` (PAN, the legal entity) → `registration` (GSTIN per state) → `site` (address) → `source_account` (one row per ERP or CRM record per division, with a crosswalk to `party_id`)
  - `product` (division SKU → normalized category, solution or bundle membership)
  - `transaction_line` (party, site, division, product, date, net value, margin, recurring flag)
  - `recommendation_log` (recommendation ID, party, product, seller, shown, accepted or dismissed with reason, action timestamp, linked opportunity ID)
- **Matching rules:**
  - Same PAN → same legal entity, deterministic.
  - Same GSTIN → same registration.
  - Without tax IDs, Splink comparisons on normalized name (strip "Pvt Ltd/Limited/LLP"), PIN code, city, phone and email domain, blocked on PIN code or a name prefix.
  - Pairs in the uncertain match-weight band go to data stewards.
- **Data-quality KPIs to report** (standard DAMA-style dimensions, not sourced here):
  - % of accounts with a valid GSTIN or PAN (checksum and format)
  - duplicate rate before and after
  - match precision and recall on a hand-labelled sample of about 500 pairs
  - % of transaction lines mapped to a normalized category
  - freshness (lag from the source systems)
  - % of opportunities carrying a recommendation ID
- **SKU taxonomy:** map each division's SKUs to one internal category tree. Optionally crosswalk to UNSPSC or GS1 GPC for external comparability. I did not research the specific UNSPSC or GS1 documentation in this pass.
- **Architecture:** ingest raw source extracts into a warehouse or lakehouse (bronze), run standardization and ER (silver), and publish the golden party record plus the customer-360 and wallet features mart (gold), which feeds the NBA model and the BI layer.

### Gaps
- I found no authoritative standard (GSTN, CBDT or academic) for India-specific B2B customer dedup scoring. GSTIN cancellations and amendments over time were not covered.
- I did not retrieve UNSPSC or GS1 sources, or a formal data-quality-dimension reference, in this pass.
- No independent, neutral benchmark of Splink vs Zingg vs dedupe on company (non-person) records was found.

## 6. Synthetic B2B transaction data for prototypes (SDV, planted patterns, stating assumptions)

### Takeaway
SDV's multi-table synthesizers, such as HMA, can generate linked account, product and transaction tables, and SDV's QualityReport scores column shapes, cardinality and inter-table trends. Synthetic data smooths and adds noise, and the report ignores 3+-column relationships. So planted cross-sell patterns must be injected explicitly and documented as assumptions, not presented as findings.

### Cited Findings
- **SDV multi-table `evaluate_quality`:**
  - Returns an SDMetrics QualityReport covering column shapes and pair trends, parent→child **cardinality**, and **inter-table trends**.
  - It does **not** cover distributions of 3 or more columns.
  - Metrics are deterministic, but datasets over 50K rows may be subsampled for some metrics.
  - Sources: [SDV docs, multi-table data quality](https://docs.sdv.dev/sdv/multi-table-data/evaluation/data-quality); [SDMetrics multi-table quality report API](https://docs.sdv.dev/sdmetrics/data-metrics/quality/quality-report/multi-table-api)
- **SDV on its own synthesizers:** they "estimate patterns, so they may smooth, extrapolate, or add noise." — [SDV single-table data quality](https://docs.sdv.dev/sdv/single-table-data/evaluation/data-quality)
- **Multi-table synthesizers (HMA etc.) and performance estimates:** [SDV multi-table synthesizers](https://docs.sdv.dev/sdv/modeling/multi-table-synthesizers); [SDV performance estimates](https://docs.sdv.dev/sdv/modeling/multi-table-synthesizers/performance-estimates)
- **Precedent for evaluating sales AI on synthetic data:** Microsoft evaluated its Dynamics 365 Sales agent on a full environment "populated with synthetically generated, but realistic CRM data." — [Microsoft Tech Community, Sales agent evaluation](https://techcommunity.microsoft.com/t5/microsoft-365-copilot-blog/sales-agent-in-microsoft-365-copilot-evaluation-results/ba-p/4476867)

### Inferences
- **For a prototype with no real data,** a seeded rule-based generator with planted patterns is more transparent than SDV. SDV needs real data to learn from, so it fits only once a real sample exists. Planted patterns could include:
  - accounts buying product A from division 1 have a k× propensity for bundle B from division 2
  - a share of accounts duplicated across divisions with name or GSTIN variants
  - recurring-contract SKUs
- **State assumptions credibly:**
  - Publish a one-page assumptions table: number of accounts, divisions, SKUs per division, purchase frequency distribution, planted lift sizes, duplicate rate and noise levels.
  - Show that the model recovers the planted effects (recall of planted cross-sell pairs, ER precision and recall against known duplicates).
  - Say plainly that results demonstrate the pipeline, not the business value.
- When real data arrives, fit SDV HMA on it to make a shareable synthetic copy, and attach the QualityReport score.

### Gaps
- I found no published guidance specific to B2B transaction synthesis or to standards for planted-pattern validation. The recommendations above are my own synthesis.
