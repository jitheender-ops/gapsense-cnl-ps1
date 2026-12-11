# Opportunity-Detection Techniques for B2B Cross-Sell, Whitespace and Next-Best-Action (Technology Distributors / Enterprise IT Sellers)

Scope: evidence to justify a layered design of (1) expert solution templates ("solution completeness"), (2) association rules / co-purchase mining, (3) gradient-boosted propensity/ranking model with SHAP explanations, (4) lifecycle triggers (warranty/license expiry, EoL), with an LLM used only to phrase explanations. Vendor-reported figures are marked **[vendor claim]**.

## Q1. Which techniques work for B2B cross-sell / next-product-to-buy, and how do they handle sparse B2B data, few accounts, many SKUs, long cycles and cold start?

### Takeaway
The best-documented B2B results come from hybrids: on a real industrial distributor, implicit ALS beat popularity by about 2.7x on precision@3, and adding association rules plus a product taxonomy made it better still. Separately, GBM propensity models with explanations are what large B2B sellers (Cisco, LinkedIn, IBM) actually deployed. Rolling SKUs up to a product family or taxonomy level is the single biggest lever against sparsity.

### Cited Findings
- **Distributor case study (Saraei, Ben Ali & Frayret, 2025, *Intelligent Systems with Applications* 25:200477).** Data: a Quebec fasteners and industrial-hardware distributor, 2007–2020. Over 5,000 customer companies, over 15,000 SKUs, about 10M transaction records. Matrix density is 0.43%, and the authors note customers interact with fewer than 3% of items. — [Saraei et al. 2025 (PDF)](https://publications.polymtl.ca/61966/1/2025_Saraei_Hybrid_Recommendation_System_Association_Rule.pdf)
  - P@3 for each method: proposed hybrid (association-rule-reinforced matrix + i-ALS + BLS-SVD++ initialization) **0.358**; BPR 0.316; NeuMF 0.314; Most Popular 0.134; Random 0.09. — [same](https://publications.polymtl.ca/61966/1/2025_Saraei_Hybrid_Recommendation_System_Association_Rule.pdf)
  - Aggregating SKUs to a text-derived "item family" taxonomy improved i-ALS precision by 23.25% over raw SKU IDs. A sub-category level improved it by 14.34%. The authors attribute this to lower sparsity. — [same](https://publications.polymtl.ca/61966/1/2025_Saraei_Hybrid_Recommendation_System_Association_Rule.pdf)
  - Reinforcing the matrix with association rules at a *low* confidence threshold gave +4.7% over plain MF. A stricter threshold of 0.65 gave only +1.88%. SVD++ initialization gave +7.54%, and the combination gave +12.57%. — [same](https://publications.polymtl.ca/61966/1/2025_Saraei_Hybrid_Recommendation_System_Association_Rule.pdf)
  - Methodology caveat: the evaluation used a random 70/30 split of the user–item matrix, not a temporal holdout. — [same](https://publications.polymtl.ca/61966/1/2025_Saraei_Hybrid_Recommendation_System_Association_Rule.pdf)
  - Runtime for the full pipeline (taxonomy + Apriori + i-ALS): 8.8 s (small), 57 s (medium) and 177 s (large dataset). Apriori complexity is O(m·2^k). — [same](https://publications.polymtl.ca/61966/1/2025_Saraei_Hybrid_Recommendation_System_Association_Rule.pdf)
- **Classic NPTB models.** Knott, Hayes & Neslin (2002), "Next-product-to-buy models for cross-selling applications," *Journal of Interactive Marketing* 16(3):59–75. It compares discriminant analysis, multinomial logit, logistic regression and neural nets for predicting the next product to buy. — [citing paper (typeset)](https://typeset.io/pdf/cross-selling-sequentially-ordered-products-an-application-16k48unc3z.pdf)
- **Cisco propensity-to-buy "model factory."** A roughly 20-person analytics team builds about 60,000 propensity-to-buy models each quarter, each estimating whether a given company will buy a given product in a time window. The scores are used for acquisition, cross-sell and up-sell. Cisco moved to GBM, ensembles and deep learning on H2O. — [H2O Cisco case study (PDF)](https://h2o.ai/content/dam/h2o/en/marketing/documents/2019/02/Case-Studies_Cisco-1.pdf); [BigDATAwire 2015](https://www.bigdatawire.com/2015/01/12/inside-ciscos-machine-learning-model-factory)
  - Model production time fell from more than a month to about two days. The work is linked to "$3B+" in revenue. **[vendor claim, H2O]** — [H2O predictive model factory](https://h2o.ai/case-studies/predictive-model-factory/)
- **LinkedIn Account Prioritizer.** Multiple XGBoost regressors predict account-level spend change and product-level quantity change. They are trained on two years of bookings and retrained monthly. — [LinkedIn, arXiv 2306.07464](https://ar5iv.labs.arxiv.org/html/2306.07464)
- **IBM OnTARGET / MAP.** Analytical models identify new sales opportunities at existing accounts and non-customers. OnTARGET was rolled out to 13,170 IBM sales professionals in 22 countries by Oct 2008. IBM reports leads from OnTARGET close "at a much higher rate than background." — [IBM Research, Interfaces 2010](https://research.ibm.com/publications/operations-research-improves-sales-force-productivity-at-ibm); [IBM Systems Journal 2007](https://research.ibm.com/publications/analytics-driven-solutions-for-customer-targeting-and-sales-force-allocation)
- **McKinsey on adoption.** McKinsey observes that many B2B companies are implementing next-product-to-buy algorithms "that draw on data about what similar customers have bought." — [McKinsey, Unlocking the power of data in sales](https://www.mckinsey.com/capabilities/growth-marketing-and-sales/our-insights/unlocking-the-power-of-data-in-sales)
  - Example: a logistics company mined historical ordering patterns to find cross-sell opportunities and built micro-campaigns around them. — [McKinsey, B2B commercial analytics: What outperformers do](https://www.mckinsey.com/capabilities/growth-marketing-and-sales/our-insights/b2b-commercial-analytics-what-outperformers-do?product=service)
- **Strong simple baselines.** A RecSys 2019 reproducibility study examined 18 recent neural top-N recommenders. Only 7 could be reproduced, and only 1 clearly beat simple baselines; even that one did not consistently beat a well-tuned linear method. A 2022 benchmark found no consistent winner across datasets and metrics. — [Dacrema, Cremonesi & Jannach 2019](https://arxiv.org/abs/1907.06902); [Top-N quest for SOTA 2022](https://ar5iv.labs.arxiv.org/html/2203.01155)

### Inferences
- **Association rules / co-purchase graph (layer 2).** These are cheap, transparent ("customers who bought X also bought Y") and run in seconds. On their own they are weak in very sparse B2B data, but they add measurable lift as an *input* to a hybrid (Saraei: low-confidence rules beat strict ones). For a small hackathon dataset, mine rules at the product-family level rather than the SKU level.
- **Collaborative filtering / ALS.** This beats popularity by a wide margin on a distributor dataset (0.358 or 0.316 vs 0.134 P@3). However, it needs many accounts, gives no natural "reason," and does not cold-start new SKUs. It is optional for a prototype with few accounts.
- **GBM propensity models (layer 3).** These are what large B2B tech sellers deploy (Cisco, LinkedIn). They take firmographic, install-base and recency features directly, which helps with few accounts and long cycles, and they pair natively with TreeSHAP. Cold start for a new SKU can be handled by modeling at the product-category level.
- **Expert templates (layer 1) and lifecycle triggers (layer 4).** Neither needs training data, so both cover cold start (new SKUs, new accounts) where the learned layers cannot. No published paper benchmarking "solution completeness" templates was found (see Gaps). The justification is by design logic: domain knowledge is encoded where the data is too sparse.
- The Dacrema result argues for always reporting a popularity baseline and keeping models simple and well tuned rather than reaching for neural recommenders.

### Gaps
- Could not retrieve the Knott et al. (2002) empirical results, including their reported field-test profit lift. Search returned only citations.
- No peer-reviewed study was found that evaluates expert-defined "solution bundles / solution completeness" scoring against ML. The closest evidence is the taxonomy/aggregation effect in Saraei.
- No sourced quantitative evaluation of sequential models (e.g., RNN/transformer next-basket) on B2B IT distributor data was found within budget.
- No published numbers were found for Ingram Micro, TD SYNNEX, Arrow, Avnet, Würth, Grainger, HPE, Dell, Schneider Electric or SAP cross-sell models within this search budget.

## Q2. Whitespace analysis methods (account × product matrix, peer benchmarking, share-of-wallet)

### Takeaway
The established academic method treats an account's "wallet" as a *high quantile* (e.g., the 90th percentile) of spend among similar firms, estimated with quantile regression or quantile kNN. Whitespace is then the gap between that wallet and actual spend. IBM operationalized this (MAP) to reallocate sales resources.

### Cited Findings
- IBM's MAP produced "a novel regression-based method to estimate the unobservable 'wallet'" of a potential customer in a product group. A subset of sales resources was redeployed to accounts with higher expected revenue, and MAP has been in IBM's annual sales planning cycle since 2006. — [IBM Research, Interfaces 2010](https://research.ibm.com/publications/operations-research-improves-sales-force-productivity-at-ibm)
- Perlich, Rosset et al. argue wallet is best captured by high-quantile modeling (e.g., the 90th percentile) rather than mean regression. They adapt kNN and regression trees to quantile loss. — [IBM Research Report RC24278 (2007)](https://dominoweb.draco.res.ibm.com/reports/rc24278.pdf); earlier [RC23860 (2006)](https://dominoweb.draco.res.ibm.com/reports/rc23860.pdf)
- Jhamtani, Mehta & Singh (2021, *IIMB Management Review* 33(3)) estimate size of wallet and "opportunity," defined as the gap between wallet and actual transaction value. They compare kNN and quantile regression. — [DOAJ record](https://doaj.org/article/ae368d0a6a2e427481f7127a132ed4a3)
- An industry pipeline clusters customers by firmographics, then estimates wallet with high-quantile regression at the segment and customer levels. **[vendor case, Infosys BPM]** — [Infosys BPM "Sizing up the wallets"](https://www.infosysbpm.com/offerings/functions/bpm-analytics/case-studies/documents/sizing-up-the-wallets.pdf)
- Distribution trade press describes IBM's wallet-share work as using nearest-neighbour and quantile models, with share-of-wallet proposed as a performance metric for distributors. — [Modern Distribution Management](https://www.mdm.com/?p=12167)
- Bain on wallet charts (definition and pitfalls). — [Bain, "Are you picking the right wallet chart"](https://bain.com/insights/are-you-picking-the-right-wallet-chart)

### Inferences
- A defensible prototype recipe:
  1. Build an account × product-category matrix.
  2. Group peers by firmographics (industry, size, region).
  3. Set the per-category benchmark at the peer 75th–90th percentile of spend.
  4. Compute whitespace = max(0, benchmark − actual).
- The "solution completeness" layer is a structured, expert-driven variant of the whitespace matrix. Instead of peer spend, the reference is a solution template (e.g., an account owns 3 of 5 components).

### Gaps
- Could not open the IBM RC24278 PDF (the server timed out), so its accuracy numbers are not captured. No published revenue figure for MAP was found in accessible sources.

## Q3. Evaluation methodology (temporal holdout, hit-rate/precision/recall@k, MAP/NDCG, AUC, lift over popularity, uplift vs propensity, calibration, offline vs online)

### Takeaway
Use a time-based backtest offline: features as of date T, labels from purchases in (T, T+horizon]. Report precision/hit-rate@k and NDCG against a popularity baseline. Online, the gold standard is a randomized test with a holdout control, and uplift-oriented models can beat propensity targeting because propensity models chase accounts that would buy anyway.

### Cited Findings
- The distributor hybrid paper used P@3, chosen to match the partner's need for a short list, against Random and Most Popular baselines. It used a random 70/30 split, which is weaker than a temporal backtest for long purchase cycles. — [Saraei et al. 2025](https://publications.polymtl.ca/61966/1/2025_Saraei_Hybrid_Recommendation_System_Association_Rule.pdf)
- **VALOR (arXiv 2604.02472, 2026), a B2B uplift model at a global cloud provider's enterprise sales program.**
  - Offline metrics: AUUC, Qini, Lift@30 and Kendall rank correlation (KRCC).
  - Production data, about 80K SMB billing accounts: Qini 1.398 vs 1.095 for the best baseline; Lift@30 51.2 vs 43.5.
  - 4-month RCT with a 20% random holdout control: opportunity rate 17.6% vs 9.3% (+8.3 pts, 95% CI 7.1–9.5). Incremental annual revenue per account $1,185 vs $445 (2.7x; +$740, CI $429–$1,051).
  - The incumbent was a T-learner uplift model, not a propensity model. — [VALOR, arXiv](https://arxiv.org/html/2604.02472v1)
  - Stated rationale: propensity models "fail to separate the effect of the treatment from the likelihood of purchase," leading sellers to target accounts that would buy anyway and inflating apparent ROI. — [same](https://arxiv.org/html/2604.02472v1)
- Sanisoglu, Burnaz & Kaya (2024, *Journal of Marketing Analytics*) applied three uplift techniques to a real B2B cross-sell campaign. They conclude campaign effectiveness rises significantly when targeting true responders (lift numbers not retrieved). — [IDEAS/RePEc](https://ideas.repec.org/a/pal/jmarka/v12y2024i4d10.1057_s41270-023-00254-2.html)
- LinkedIn's online evaluation:
  - Rep/account-level A/B test with each rep's accounts split 50/50 and stratified by size, segment and region; about 4.5K accounts per arm for 6 months.
  - Outcome metric: Renewal Incremental Growth (renewal bookings ÷ target), not an offline accuracy metric.
  - A follow-up observational study used coarsened exact matching. — [LinkedIn arXiv 2306.07464](https://ar5iv.labs.arxiv.org/html/2306.07464)
- Energy-retail cross-sell model (220,185 customers) reported AUC up to 0.86. — [Haag, Hopf et al., ECIS 2022](https://aisel.aisnet.org/ecis2022_rp/129)
- Weak or untuned baselines are a main reason published recommender gains fail to reproduce. — [Dacrema et al. 2019](https://arxiv.org/abs/1907.06902)

### Inferences
- Recommended protocol for the prototype:
  1. Rolling-origin temporal backtest, e.g., train on data up to 2024-06 and test on purchases in the next 6–12 months, repeated over several cut-offs.
  2. Metrics: hit-rate@5/@10, precision@k, recall@k, NDCG@k at the account level, plus AUC and a calibration plot (reliability curve / Brier score) for the GBM propensity scores.
  3. Always report lift over Most-Popular-in-segment and over "rules only."
  4. Report per-layer ablation: templates only → +rules → +GBM → +triggers.
- Propensity ≠ incrementality. Be honest that offline hit-rate measures "will buy," not "will buy because the seller called." The online design should be an A/B test or holdout, and an uplift model is a future step once campaign or treatment logs exist.

### Gaps
- No published offline B2B benchmark was found that compares temporal vs random splits on the same data. The claim that random splits overstate accuracy for long purchase cycles is an inference.
- Lift numbers from Sanisoglu et al. (2024) were not retrieved.

## Q4. Explainability (SHAP for GBM, rule reasons) and why it matters for seller adoption

### Takeaway
Explanations are repeatedly reported as a precondition for sellers acting on AI. LinkedIn paired XGBoost with SHAP-driven narrative explanations and measured +8.08% renewal growth in an A/B test, with 85% cumulative adoption. Experimental evidence shows AI recommendations need both accuracy *and* explanation to earn trust, unlike human recommendations.

### Cited Findings
- LinkedIn Account Prioritizer + CrystalCandle:
  - SHAP/LIME/FastTreeSHAP feature attributions are turned into ranked, de-duplicated narrative insights.
  - Focus group: scores alone were not enough; reps wanted reasons to check against their own knowledge.
  - Results: +8.08% average RIG lift (treatment vs control, about 4.5K accounts per arm, 6 months); +20.4% RIG for consistent users (280 vs 596 matched reps); 85% cumulative adoption. **[company-authored, but RCT-based]** — [LinkedIn arXiv 2306.07464](https://ar5iv.labs.arxiv.org/html/2306.07464); [CrystalCandle arXiv 2105.12941](https://arxiv.org/pdf/2105.12941); [LinkedIn Engineering blog](https://engineering.linkedin.com/blog/2022/the-journey-to-build-an-explainable-ai-driven-recommendation-sys)
- CBS conference paper (IMM Summit, Jan 2026), large-scale B2B lead experiment: salespeople give human recommendations more benefit of the doubt even when they are less accurate, while AI recommendations need both high accuracy and explanatory support to gain trust. Misalignment of signals partly explains low adoption of AI recommendations (abstract only). — [CBS Research Portal](https://research.cbs.dk/en/publications/doubting-the-machine-trusting-the-human-the-role-of-accuracy-and-/)
- ECIS 2022 energy-retail cross-sell: SHAP explanations of the cross-purchase model "hold for actual buyers," i.e., they matched observed buyer patterns. — [Haag et al., ECIS 2022](https://aisel.aisnet.org/ecis2022_rp/129)
- Bohanec, Robnik-Šikonja & Kljajić Borštnar (2017) built B2B sales-forecasting ML with model-agnostic explanations, evaluated in a company for several months. Users' forecasts improved with the explanations, and the explanations helped team discussion of opportunity context. — [Organizacija 2017](https://organizacija.fov.um.si/wp-content/uploads/2024/12/ojs3_Bohanec-SL.pdf); [IMDS 2017](https://unpaywall.org/10.1108%2FIMDS-09-2016-0409)

### Inferences
- This supports the design choice that every opportunity carries a deterministic, auditable reason. That reason is the template's missing components, the rule's support and confidence, the top SHAP features, or the expiry date. The LLM only rewrites these facts into prose, which mirrors LinkedIn's CrystalCandle pattern (attribution → narrative) and avoids hallucinated rationales.

### Gaps
- No controlled study was found that isolates *explanation vs no explanation* specifically for cross-sell recommendations with effect sizes. The LinkedIn test bundled scores and explanations together.

## Q5. Published case studies with numbers (vendors, distributors, consultancies)

### Takeaway
Hard, controlled numbers are rare and mostly come from company-authored research: LinkedIn +8% renewal growth (RCT), a cloud provider's uplift model at 2.7x incremental revenue (RCT), and a B2B pricing-aid field experiment at +11% profit. Most vendor figures (Microsoft 4x conversion, Cisco $3B, IBM +25% close rate) are before/after or marketing claims.

### Cited Findings
- **Microsoft Daily Recommender** (ML next-best-action for sellers): opportunity conversion rates "risen by more than four times, to 30 percent." About one in three recommendations qualifies as an opportunity, versus an industry average of 6–10%. **[vendor claim, before/after, no control]** — [Microsoft Inside Track](https://microsoft.com/insidetrack/blog/transforming-sales-at-microsoft-with-ai-infused-recommendations-and-customer-insights); [Microsoft IT Showcase](https://www.microsoft.com/en-us/itshowcase/microsoft-increases-sales-by-using-ai-for-lead-qualification)
- **Microsoft Copilot for Sales brochure:** cites a 2x lift in cross-sell/up-sell rate (consultancy estimate) and a 2.5–3.1% effective increase in upsell/cross-sell rate. **[vendor claim]** — [Microsoft PDF](https://news.microsoft.com/wp-content/uploads/prod/sites/658/2024/07/How-Microsoft-is-reinventing-Sales-with-Microsoft-Copilot.pdf)
- **Cisco:** 60,000 propensity models per quarter, production time cut from more than a month to about 2 days, linked to $3B+ revenue. **[vendor claim, H2O]** — [H2O case study](https://h2o.ai/content/dam/h2o/en/marketing/documents/2019/02/Case-Studies_Cisco-1.pdf)
- **IBM OnTARGET:** 13,170 sellers in 22 countries; leads close at a much higher rate than background. INFORMS Edelman finalist. — [IBM Research](https://research.ibm.com/publications/operations-research-improves-sales-force-productivity-at-ibm); [INFORMS fact sheet](https://www.informs.org/News-Room/INFORMS-Releases/Awards-Releases/Fact-Sheet-IBM-Competing-for-INFORMS-Edelman-Prize)
  - IBM Japan material cites about +35% opportunity discovery, +25% close rate and +10% sales productivity. **[vendor claim; reported via search snippet, not verified in full text]** — [IBM Interfaces record](https://pubsonline.informs.org/doi/fpi/10.1287/inte.1090.0468)
- **LinkedIn:** +8.08% renewal incremental growth (RCT) and +20.4% for consistent users. — [arXiv 2306.07464](https://ar5iv.labs.arxiv.org/html/2306.07464)
- **Global cloud provider (VALOR):** opportunity rate 17.6% vs 9.3%; $1,185 vs $445 incremental annual revenue per account (RCT); about $30M projected annualized ARR lift. — [arXiv 2604.02472](https://arxiv.org/html/2604.02472v1)
- **McKinsey:**
  - Several banks achieved a tenfold increase in the success rate of product recommendations. — [McKinsey, Unlocking the power of data in sales](https://www.mckinsey.com/capabilities/growth-marketing-and-sales/our-insights/unlocking-the-power-of-data-in-sales)
  - Firms engaging with B2B commercial analytics have return on sales up to 5 percentage points higher (correlational). — [McKinsey, B2B commercial analytics](https://www.mckinsey.com/capabilities/growth-marketing-and-sales/our-insights/b2b-commercial-analytics-what-outperformers-do?product=service)
- **Industrial distributor (academic):** hybrid recommender P@3 0.358 vs 0.134 for popularity (about 2.7x). — [Saraei et al. 2025](https://publications.polymtl.ca/61966/1/2025_Saraei_Hybrid_Recommendation_System_Association_Rule.pdf)

### Inferences
- For a pitch, the most defensible numbers are the RCT-based LinkedIn (+8%) and VALOR (2.7x incremental revenue) results and the distributor P@3 (2.7x over popularity). Vendor figures should be presented as claims.

### Gaps
- No public numeric case studies were found within budget for Ingram Micro, TD SYNNEX, Arrow, Avnet, Würth, Grainger, HP/HPE, Dell, Schneider Electric, SAP or Salesforce Einstein cross-sell. BCG/Bain quantitative cross-sell lift figures were not found.
- Gartner's seller-trust article (reported 66% of sales leaders with low trust in AI insights) returned HTTP 403. The figure is from a search snippet only and is unverified: [Gartner](https://www.gartner.com/en/articles/ai-for-sellers).

## Q6. How sellers respond to AI recommendations (adoption, trust, override)

### Takeaway
Sellers frequently override AI: about 80% of the time in one B2B field experiment. Yet the treated group still gained materially, and humans add value on unusual cases. Trust requires accuracy plus explanation, and sustained use correlates with much larger gains. This argues for "recommend + explain + let the seller decide."

### Cited Findings
- **Karlinsky-Shichor & Netzer, B2B aluminum retailer field experiment.**
  - Setup: 8 business days, 2,075 quotes, 1,045 clients, 4,142 pricing decisions. Salespeople saw a model's price recommendation in the CRM in real time.
  - Compliance (fully accepted, or edited toward the recommendation) was only **19.48%**.
  - Even so, intention-to-treat profit on treated quotes rose **11%** vs control.
  - Salespeople voiced strong confidence in their own judgment and said their clients were "different" (algorithm aversion).
  - Humans outperformed the model on special or complex quotes, motivating a hybrid that routes cases to model or human. — [Columbia working paper (PDF)](https://business.columbia.edu/sites/default/files-efs/citation_file_upload/Automating_the_B2B_Salesperson1_0.pdf)
- **LinkedIn:** 85% of reps viewed scores at least once. Consistent monthly users (active 4+ of 12 months) saw +20.4% RIG vs matched infrequent users, against +8.08% for the average treated account. Gains concentrate where adoption is sustained. — [arXiv 2306.07464](https://ar5iv.labs.arxiv.org/html/2306.07464)
- **CBS experiment:** AI recommendations get less benefit of the doubt than human ones and need both accuracy and explanations. — [CBS Research Portal](https://research.cbs.dk/en/publications/doubting-the-machine-trusting-the-human-the-role-of-accuracy-and-/)
- **Gartner (snippet, unverified):** 66% of sales leaders report low trust in AI-generated insights, attributed to advice being generic or wrong for specific deals. — [Gartner](https://www.gartner.com/en/articles/ai-for-sellers)

### Inferences
- Design implications:
  - Show few, high-precision opportunities (top-k per account).
  - Attach concrete, verifiable evidence (owned components, expiry dates, peer benchmarks).
  - Let sellers dismiss with a reason, and log overrides as feedback and as a future training signal.
  - Measure adoption (views, actions) as a first-class KPI alongside conversion.
- Lifecycle triggers (expiry/EoL) are inherently explainable and time-bound, so they are likely the easiest recommendations for sellers to trust. This is an inference; no study was found.

### Gaps
- No published evidence was found quantifying the conversion or renewal impact of warranty/license-expiry or end-of-life trigger programs at IT vendors or distributors.
- No override-rate data was found specifically for cross-sell (as opposed to pricing or lead) recommendations.
