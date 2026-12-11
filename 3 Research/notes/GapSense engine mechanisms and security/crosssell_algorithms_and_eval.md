# GapSense Engine 1 (cross-sell: "next product/category an account hasn't bought"): algorithms and evaluation protocol

Context: B2B IT/electronics distributor, about 10,000 partner accounts and 5,000 SKUs. Data is sparse implicit purchase history. Methods must fit in numpy/scipy in under 200 lines.

This file does not repeat material from `CNL wallet share research/detection_techniques.md`. That file already covers:
- Saraei 2025 numbers (P@3 0.358 hybrid vs 0.134 popularity; +23% from family-level aggregation; random 70/30 split).
- Dacrema headline counts.
- LinkedIn and VALOR RCT numbers.
- IBM MAP and OnTARGET.

They are cited briefly here only where needed.

## Q1. Which simple methods reliably beat popularity on sparse implicit B2B data, and what are their exact formulas and hyperparameters?

### Takeaway
Use **EASE** (Steck 2019) as the primary model. It is a closed form with one hyperparameter, solved by a single 5,000×5,000 matrix inversion, and it beat SLIM, WMF and deep autoencoders on most benchmarks. Its edge was largest on the sparsest, long-tail data (MSD), which is the regime closest to B2B. Keep two baselines:
- **Popularity** (TopPop), the floor that must be beaten.
- **Tuned ItemKNN-cosine with shrink**, the "simple-but-tuned" baseline Dacrema et al. showed that most fancy models fail to beat.

RP3beta is a cheap second candidate. Association rules (lift or confidence) are best used for *explanations* and as a matrix-reinforcement input (Saraei) rather than as the ranker.

### Cited Findings

**EASE (Embarrassingly Shallow Autoencoder), Steck, WWW 2019**
- Training objective: `min_B ||X − XB||_F² + λ·||B||_F²` subject to `diag(B) = 0`. — [Steck 2019, arXiv 1905.03375](https://arxiv.org/abs/1905.03375)
- Closed form:
  - Eq. 4: `P̂ = (XᵀX + λI)⁻¹`
  - Eq. 7: `B̂ = I − P̂ · diagMat(1 ⊘ diag(P̂))`
  - Equivalently `B̂_ij = −P̂_ij / P̂_jj` for i≠j, and 0 on the diagonal.
  - Scores are `S = X · B̂`. — [Steck 2019 (PDF)](https://arxiv.org/pdf/1905.03375)
- The paper's Algorithm 1 is 5 lines of numpy:
  - `G = X.T@X`
  - `G[diag] += λ`
  - `P = inv(G)`
  - `B = P / (−diag(P))`
  - `B[diag] = 0` — [same](https://arxiv.org/pdf/1905.03375)
- Cost and fit:
  - Complexity is O(|I|³) for the inversion and is independent of the number of users and interactions, because G can be precomputed. This is practical when the |I|×|I| matrix fits in memory.
  - Training took under 2 minutes on Netflix (17,769 items) and under 20 minutes on MSD (41,140 items) on a 64 GB, 16-vCPU AWS instance. — [same](https://arxiv.org/pdf/1905.03375)
- Optimal λ: about **500 on ML-20M, 1,000 on Netflix, 200 on MSD**, and **λ = 3000** on a small training set. The paper notes that λ values are much larger than the values of about 1 typically used for SLIM. — [same](https://arxiv.org/pdf/1905.03375)
- Negative weights matter:
  - About 60% of learned weights are negative on all datasets.
  - Zeroing them ("EASE ≥ 0") lowers accuracy to about SLIM's level. Netflix Recall@20 falls from 0.362 to 0.345. — [same](https://arxiv.org/pdf/1905.03375)
- Accuracy (Recall@20 / NDCG@100), EASE vs popularity vs best competitor:

  | Dataset | EASE | Popularity | Best competitor |
  |---|---|---|---|
  | ML-20M | 0.391 / 0.420 | 0.162 / 0.191 | Mult-VAE 0.395 / 0.426 |
  | Netflix | 0.362 / 0.393 | 0.116 / 0.159 | Mult-VAE 0.351 / 0.386 |
  | MSD | 0.333 / 0.389 | 0.043 / 0.058 | Mult-VAE 0.266 / 0.316 |

  On MSD, EASE beat the best competitor by 25% on Recall@20 and 23% on NDCG@100. Steck links this to EASE recommending long-tail items more often. — [same](https://arxiv.org/pdf/1905.03375)

**Dacrema, Cremonesi & Jannach, RecSys 2019 ("Are we really making much progress?")**
- Only 7 of 18 deep top-N papers were reproducible, and 6 of those 7 did not consistently beat simple, well-tuned baselines. — [Dacrema et al. 2019 (PDF)](https://arxiv.org/pdf/1907.06902)
- In one case the non-personalized most-popular method was best on some metrics. It beat CMN on Epinions (HR@5 0.543 vs ItemKNN 0.382), which the authors attribute to that dataset's very uneven popularity distribution. — [same](https://arxiv.org/pdf/1907.06902)
- Baseline formulas used in the paper:
  - **TopPopular**: rank items by number of interactions.
  - **ItemKNN**: `s_ij = (r_i · r_j) / (‖r_i‖·‖r_j‖ + h)`. Here r_i ∈ R^|U| is item i's user vector and h is a **shrink term** that lowers similarity for items with few interactions. Ratings can optionally be TF-IDF or BM25 weighted. The other hyperparameter is neighbourhood size k.
  - **P3α**: a 3-step random walk with `p_ui = (r_ui/N_u)^α` (user→item) and `p_iu = (r_ui/N_i)^α` (item→user), giving `s_ij = Σ_v p_jv·p_vi`.
  - **RP3β**: P3α with each similarity divided by item popularity raised to the power β (β=0 gives P3α). Its parameters are k, α and β. — [same](https://arxiv.org/pdf/1907.06902)
- Hyperparameter search: Bayesian search (scikit-optimize) with 35 cases per algorithm, the first 5 random. Ranges were **k ∈ [5, 800], shrink h ∈ [0, 1000], α and β ∈ [0, 2]**. — [same](https://arxiv.org/pdf/1907.06902)
- In the CMN comparison on CiteULike-a, the baselines scored HR@10 of 0.894 (RP3β), 0.888 (ItemKNN) and 0.278 (TopPopular), against 0.855 for CMN. The simple graph baseline was the best method. — [same](https://arxiv.org/pdf/1907.06902)
- RP3β originates from Paudel et al. (RecSys 2015 / ACM TiiS). They introduced it to re-rank items by 3-hop random-walk probability while penalising popularity, keeping accuracy while surfacing long-tail items. In irspack, α is the exponent applied to the interaction matrix and β sets "how the user->item transition probability will be penalized by the popularity." — [irspack docs](https://irspack.readthedocs.io/en/latest/_modules/irspack/recommenders/rp3.html); [Paudel et al. DOI](https://dx.doi.org/10.1145/2792838.2800180)

**Industrial-distributor evidence (from the background file, not re-fetched)**
- Saraei et al. 2025 report:
  - P@3: i-ALS hybrid 0.358, BPR 0.316, popularity 0.134.
  - Rolling SKUs up to item families: +23% precision.
  - Low-confidence association-rule reinforcement: +4.7%.
  - Split: random 70/30, not temporal. — [Saraei et al. 2025](https://publications.polymtl.ca/61966/1/2025_Saraei_Hybrid_Recommendation_System_Association_Rule.pdf)

**Microsoft Business Central "Suggest sales lines with Copilot"**
- This is not a collaborative-filtering cross-sell engine. It creates sales-document lines from structured input or natural language, and it finds products from "vague, incomplete, or inaccurate descriptions."
- It fills only Type=Item lines (No., Unit of Measure, Quantity).
- CSV upload is capped at 10,000 characters. It is not supported on-premises, and works best in English.
- Different Microsoft pages label it as preview or production-ready preview, so its status is inconsistent across docs. — [MS Learn: Suggest sales lines with Copilot](https://learn.microsoft.com/dynamics365/business-central/sales-suggest-sales-lines-with-copilot); [MS Learn FAQ](https://learn.microsoft.com/en-gb/dynamics365/business-central/faq-sales-suggest-sales-lines-with-copilot); [2024 wave 1 release plan](https://learn.microsoft.com/en-us/dynamics365/release-plan/2024wave1/smb/dynamics365-business-central/create-sales-lines-easily-copilot)
- The Business Central sales-line suggestion URL the task supplied (`/sales-suggest-sales-lines`) returned 404. The working path ends in `-with-copilot`.

### Inferences

**Exact formulas for implementation.** X is binary accounts×items (or recency/value-weighted, see Q2). Let n_i = |U_i| be the number of accounts that bought item i, c_ij = (XᵀX)_ij the co-buyer count, and N the number of accounts.

| Method | Item–item score or model | Account score |
|---|---|---|
| Popularity | `pop_j = n_j` over the training window, optionally only the last 12 months | `score(u,j) = pop_j` |
| ItemKNN cosine + shrink | `s_ij = c_ij / (sqrt(n_i·n_j) + h)`, keep top-k per column | `score(u,j) = Σ_{i∈owned(u)} s_ij` |
| Jaccard | `s_ij = c_ij / (n_i + n_j − c_ij)` | same as above |
| Association rule i→j | `conf = c_ij / n_i`; `lift = N·c_ij / (n_i·n_j)`; require min support c_ij ≥ 3–5 distinct accounts | used for explanations ("62% of partners who buy firewalls also buy …") |
| EASE | as above | `score = X_u · B` |
| RP3β | `W = (Pui^α)(Piu^α)` row-normalised; `W[:,j] /= n_j^β`; keep top-k | `score = X_u · W` |

Always mask owned items (`score[X>0] = −inf`) before taking the top-10.

**Starting hyperparameter grids** (choose on a temporal validation fold, never on the test fold):

| Method | Grid |
|---|---|
| EASE | λ ∈ {10, 50, 100, 250, 500, 1000, 2500, 5000} |
| ItemKNN | k ∈ {20, 50, 100, 200, 500}, h ∈ {0, 10, 50, 100, 500} |
| RP3β | α ∈ {0.5, 0.75, 1.0, 1.25}, β ∈ {0, 0.25, 0.5, 0.75}, k ∈ {50, 100, 200} |

Dacrema's ranges (k 5–800, h 0–1000, α and β 0–2) bound the search. Steck's λ values (200–3000) come from datasets with far more users than 10k accounts. With few accounts relative to items, λ may need to be large relative to the Gram diagonal, which is the "small training set needed λ=3000" pattern.

**Compute.** For 5,000 SKUs, G is 5,000×5,000, which is 200 MB in float64 (100 MB in float32). One `np.linalg.inv` takes seconds on a laptop. At the category level (a few hundred categories) everything is trivial.

**Recommended ranking.**
1. EASE at **both** SKU and category level. Category level follows Saraei's family-aggregation result and is likely the main lever for B2B sparsity.
2. Tuned ItemKNN as the honest baseline.
3. RP3β as a cheap alternative that boosts the long tail.

Skip iALS for v1. It needs iterative solvers and more hyperparameters (factors, α, regularisation, iterations), and Dacrema/Steck show no reliable gain over a tuned linear or neighbourhood model. Use association rules only to generate human-readable reasons.

**Minimal numpy reference** (about 30 lines; the training formulas come from the sources above):
```python
import numpy as np, scipy.sparse as sp
def ease(X, lam):                       # X: csr accounts x items (binary or weighted)
    G = (X.T @ X).toarray().astype(np.float64)
    G[np.diag_indices_from(G)] += lam
    P = np.linalg.inv(G)
    B = P / (-np.diag(P)); np.fill_diagonal(B, 0.0)
    return B                            # scores = X @ B
def itemknn(X, k=100, h=10):
    Xb = (X > 0).astype(np.float64); C = (Xb.T @ Xb).toarray(); n = np.diag(C).copy()
    S = C / (np.sqrt(np.outer(n, n)) + h); np.fill_diagonal(S, 0)
    idx = np.argpartition(-S, k, axis=0)[k:]; np.put_along_axis(S, idx, 0, axis=0)  # keep top-k per column
    return S
def rp3beta(X, alpha=1.0, beta=0.5, k=100):
    Xb = sp.csr_matrix((X > 0).astype(np.float64))
    Pui = sp.diags(1/np.maximum(Xb.sum(1).A1, 1)) @ Xb           # user->item
    Piu = sp.diags(1/np.maximum(Xb.sum(0).A1, 1)) @ Xb.T.tocsr()  # item->user
    W = (Piu.power(alpha) @ Pui.power(alpha)).toarray()
    W /= np.power(np.maximum(Xb.sum(0).A1, 1), beta)[None, :]; np.fill_diagonal(W, 0)
    idx = np.argpartition(-W, k, axis=1)[:, k:]; np.put_along_axis(W, idx, 0, axis=1)
    return W
def topn(X, S_or_B, n=10):
    s = np.asarray(X @ S_or_B); s[np.asarray(X.todense()) > 0] = -np.inf
    return np.argsort(-s, axis=1)[:, :n]
```

### Gaps
- The Paudel et al. RP3β paper text was not retrieved. The RP3β formula above follows Dacrema's description and the irspack docstring (whose source page later returned 404).
- No published head-to-head of EASE vs ItemKNN vs RP3β was found on *B2B distributor* data. Saraei did not test EASE or RP3β. Whether EASE beats popularity on 10k-account B2B data is plausible but unverified until the UCI backtest runs.
- The iALS formulation (Hu, Koren & Volinsky 2008, confidence `c_ui = 1 + α·r_ui`) was not re-fetched in this session.

## Q2. How to add value/margin weighting and recency decay

### Takeaway
Apply both **as weights on X before fitting** (recency) and **as a re-ranking factor after scoring** (value). Use exponential decay `w = exp(−ln2·Δt/T_half)` with T_half tuned on validation (start at about 180–365 days for B2B). Rank by expected value: `score(u,j)·value_j^γ`, with γ ∈ {0, 0.5, 1} tuned on captured revenue. γ=0 recovers the pure relevance ranking.

### Cited Findings
- **Time weighting in item-based CF (Ding & Li, CIKM 2005).**
  - They define a half-life T0 with `f(T0) = ½·f(0)` ("the weight reduces by 1/2 in T0 days"), a decay rate `λ = 1/T0`, and a time function `f(t) = e^(−λ·t)`.
  - The time weight multiplies the user's past opinion O_ic in the item-based prediction `Σ_c O_ic·sim(I_j, I_c)·f(t_ic) / Σ_c sim·f`.
  - They also propose a personalised decay factor per user.
  - They report that the method "substantially improves the precision of item-based collaborative filtering without introducing higher order computational complexity." — [Ding & Li 2005 (PDF)](https://cseweb.ucsd.edu/classes/fa17/cse291-b/reading/p485-ding.pdf); [Webis anthology record](https://ir.webis.de/anthology/2005.cikm_conference-2005.120/)
  - Note: as written, `e^(−t/T0)` gives weight e⁻¹ ≈ 0.37 (not 0.5) at t=T0. A true half-life needs `λ = ln2/T0`.
- A piecewise decay function for time-aware CF has also been proposed as an alternative to pure exponential decay. — [arXiv 1010.3988](https://arxiv.org/pdf/1010.3988)
- **Price and profit awareness (Jannach & Adomavicius, VAMS@RecSys 2017).** Recommenders can weigh purchase probability, price and resulting profit, not only relevance. Academic work has mostly optimised relevance, while businesses want direct sales and profit impact. They use simulations to estimate the business value. — [arXiv 1707.08029](https://arxiv.org/abs/1707.08029)
  - Follow-ups:
    - De Biasio, Navarin & Jannach (2023) survey 135 papers on "economic recommender systems."
    - A 2024 *Expert Systems with Applications* paper argues that model-based profit-aware approaches can be cheaper at prediction time than post-hoc re-ranking (from search excerpts; not opened). — [arXiv 2308.11998](https://arxiv.org/pdf/2308.11998.pdf); [Unipd PDF](https://research.unipd.it/retrieve/755fafec-066b-42f1-a9da-2674a0b96a93/1-s2.0-S0957417424005086-main.pdf)
- **VALOR (2026)** applies value weighting at the loss level: a "value-weighted ranking loss that scales penalties based on financial magnitude" inside a Cost-Sensitive Focal-ZILN objective for zero-inflated B2B revenue. — [VALOR arXiv 2604.02472](https://arxiv.org/abs/2604.02472)

### Inferences
Concrete recipe for GapSense:
1. **Recency weighting of the input matrix.**
   - Formula: `X_uj = Σ_{lines of u on j} exp(−ln2 · (T_cut − t_line)/T_half)`, optionally capped at 1 (`min(1, ·)`) so that a single whale account with many orders does not dominate.
   - Use the **binary-capped** version for similarity estimation (G = XᵀX) so that co-buyer counts stay "distinct accounts" robust.
   - T_half grid: {90, 180, 365, ∞} days.
2. **Value re-rank.**
   - Formula: `final(u,j) = rel(u,j) · v_j^γ`, where `v_j` is the median train-period line revenue (or gross margin, if available) of item j across accounts that bought it. Use the median, not the mean, to resist whales.
   - Optionally normalise `rel` to [0,1] per account first (rank-based or `rel / max_rel_u`).
   - Optional account-size prior: multiply by `log(1 + account_train_revenue)` only for *prioritising accounts*, not for ranking items within an account.
   - Tune γ ∈ {0, 0.25, 0.5, 1} on **captured revenue@10** while reporting HitRate@10, because value weighting trades hit rate for revenue.
3. **Expected-value framing.** `EV(u,j) ≈ P(u buys j in horizon) · margin_j`. EASE/KNN scores are not calibrated probabilities. If EV in currency is needed, fit an isotonic or Platt calibration of scores against validation-period hits.

### Gaps
- No B2B-specific study was found that quantifies the hit-rate vs revenue trade-off of value re-ranking. The γ grid is a design choice, not a sourced recommendation.
- Ding & Li's best T0 values (for their e-commerce data) were not extracted. They plotted T0 = 20, 50 and 100 days as examples.

## Q3. UCI Online Retail II: columns, size, licence, download, cleaning and row counts

### Takeaway
1,067,371 rows of UK online-gift-wholesaler transactions (many customers are wholesalers), 01/12/2009–09/12/2011, licensed CC BY 4.0, distributed as a 43.5 MB zip containing `online_retail_II.xlsx`. The standard cleaning gives these counts:
- **805,549 rows**: drop C/A invoices, null Customer ID, and Quantity ≤ 0 or Price ≤ 0.
- **801,559 rows**: also drop non-product StockCodes.
- **775,543 rows**: also drop exact duplicates.

The "~776,577" figure in the brief was **not** confirmed by any source. The closest documented ledger ends at 775,543.

### Cited Findings
- **UCI page facts.**
  - 1,067,371 instances.
  - Variables: InvoiceNo, StockCode, Description, Quantity, InvoiceDate, UnitPrice (sterling), CustomerID, Country.
  - "If this code starts with the letter 'c', it indicates a cancellation."
  - Has missing values.
  - Licence **CC BY 4.0**; DOI **10.24432/C5CG6D**.
  - File `online_retail_II.xlsx`, download `https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip` (43.5 MB). — [UCI Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii)
  - Note: the UCI page names columns InvoiceNo, UnitPrice and CustomerID. The actual workbook headers are commonly `Invoice`, `Price` and `Customer ID` (the ledger below uses "Customer ID" and "Price"). Code should match on the real headers.
- **Five-step cleaning ledger** (Shao 2026, arXiv 2609.36825, Supplementary Table S4a, pre-specified):

  | Step | Rows in | Rows out | Removed |
  |---|---|---|---|
  | 1. Invoice starts with "C" or "A" | 1,067,371 | 1,047,871 | 19,500 |
  | 2. Missing Customer ID | 1,047,871 | 805,620 | 242,251 |
  | 3. Quantity ≤ 0 or Price ≤ 0 | 805,620 | 805,549 | 71 |
  | 4. Non-product StockCode pattern | 805,549 | 801,559 | 3,990 |
  | 5. Exact duplicates | 801,559 | **775,543** | 26,016 |

  StockCodes removed in step 4: POST 1,838; 15056BL 838; M 709; C2 253; 79323LP 159; 79323GR 76; BANK CHARGES 32; ADJUST 32; PADS 17; DOT 16; TEST001 9; D 5; ADJUST2 3; SP1002 2; TEST002 1. — [Shao 2026, arXiv 2609.36825 (PDF)](https://arxiv.org/pdf/2609.36825)
  - The same paper used annual windows W1 = 2009-12-01 to 2010-11-30 and W2 (4,239 and 4,293 customers; 2,708 in both). — [same](https://arxiv.org/pdf/2609.36825)
- AMAZONFEE does not appear in the step-4 list. It was presumably already removed in steps 1–2 (C/A invoices or missing customer); this is an inference.
- Another pipeline (OVHcloud tutorial) with different rules (exact-duplicate removal first) reports 1,021,128 rows. Published "cleaned" counts depend on rule order and choice. — [OVHcloud tutorial](https://docs.ovhcloud.com/en/guides/public-cloud/data-platform/tutorials-ecommerce-sales)

### Inferences
- **Reproducible cleaning spec for GapSense.** Read both sheets with `pd.read_excel(path, sheet_name=None)` and concatenate. Then:
  1. Drop Invoice starting with "C" or "A". Cast to str first, because Invoice is mixed int/str.
  2. Drop null Customer ID.
  3. Keep Quantity > 0 and Price > 0.
  4. Drop StockCodes matching `^(POST|DOT|M|C2|D|S|B|CRUK|PADS|BANK CHARGES|AMAZONFEE|ADJUST\d*|TEST\d+|gift_.*|SP1002|15056BL|79323LP|79323GR)$`, or more generally codes with no leading 5-digit number, after reviewing the list.
  5. `drop_duplicates()` on all columns.
- Report the counts after each step, and expect 805,549, then about 801.5k, then about 775.5k.
- Line revenue = Quantity × Price. Customer ID is a float in pandas; cast to int, then str.
- Use StockCode as the item key. The first 5 digits can serve as a coarse "family" proxy for category-level EASE; letter suffixes are colour or size variants. This parallels Saraei's family aggregation.

### Gaps
- Sheet names ("Year 2009-2010" and "Year 2010-2011") and per-sheet row counts were **not verified** from any fetched source. Confirm with `pd.ExcelFile(path).sheet_names`.
- No source was found for exactly 776,577 rows. It may come from a different duplicate rule or a different StockCode list. Treat it as unverified and report your own ledger.
- It is unverified whether the two sheets overlap in early December 2010, a possible source of some of the 26,016 exact duplicates.

## Q4. Backtest protocol, metrics, bootstrap CI and common leakage mistakes

### Takeaway
Use a **global temporal split**, with all fitting and tuning done strictly before the cutoff:
- Validation fold: train before 2011-06-01, validate 2011-06-01 to 2011-08-31.
- Test fold: refit on everything before 2011-09-01, test 2011-09-01 to 2011-12-09.

Recommend 10 items each account has **never bought in train**. Report HitRate@10, Precision@10, Recall@10 and captured revenue, with a **paired customer-level bootstrap 95% CI for lift over popularity**.

### Cited Findings
- Data leakage in recommender evaluation is caused by "not observing global timeline," i.e., the train/test split does not follow the global timeline. Giving models different amounts of future data can raise or lower accuracy for BPR and NeuMF, which makes comparisons unreliable. — [Ji, Sun, Zhang & Li, arXiv 2010.11060](https://arxiv.org/abs/2010.11060v4)
- A global temporal split (GTS) sets a global cutoff and puts all later interactions in the holdout. Leave-one-out "permits the overlap between training and test periods, which leads to temporal leakage." Of 75 papers surveyed, 77.3% used LOO-based splits and only 16% used GTS. — [Time to Split, arXiv 2507.16289](https://arxiv.org/html/2507.16289v1)
- Dacrema et al.:
  - Tuned baselines on the same split and the same metrics: Bayesian search, 35 configurations.
  - Weak or untuned baselines and inconsistent protocols are a main reason reported gains do not hold.
  - Several of the original papers they examined used random 80/20 splits. — [Dacrema et al. 2019](https://arxiv.org/pdf/1907.06902)
- Saraei et al. (distributor) used P@3 and a random 70/30 matrix split, not a temporal split. Their numbers are therefore not directly comparable to a temporal backtest. — [Saraei et al. 2025](https://publications.polymtl.ca/61966/1/2025_Saraei_Hybrid_Recommendation_System_Association_Rule.pdf)

### Inferences
Exact protocol, proposed for GapSense on UCI Online Retail II.

1. **Cutoffs.**
   - T_val = 2011-06-01, T_test = 2011-09-01, end = 2011-12-09 (inclusive; last invoice is 2011-12-09).
   - Train = cleaned rows with InvoiceDate < T.
   - Test window = [T, end].
2. **Eligible accounts.** Customers with ≥1 train line.
   - Report two denominators: (a) all eligible accounts, and (b) "active-new" accounts, meaning those that bought ≥1 item in the test window that they never bought in train.
   - The main HitRate uses (b), because accounts with no new purchases cannot be hit. Also report (a) for business realism.
3. **Candidate items.** Items with ≥1 train buyer, excluding the account's own train items.
   - Never filter candidates using test-period information (for example, "items sold in test").
   - Items first sold in the test window are cold. They count in the recall denominator but cannot be recommended. Report their share.
4. **Targets.** `T_u = {j : u bought j in test window and j ∉ train_items(u)}`.
5. **Metrics at k=10.**
   - `HitRate@10 = mean_u 1[|top10_u ∩ T_u| ≥ 1]`
   - `Precision@10 = mean_u |top10_u ∩ T_u| / 10`
   - `Recall@10 = mean_u |top10_u ∩ T_u| / |T_u|`
   - `CapturedRevenue@10 = Σ_u Σ_{j∈top10_u∩T_u} test_revenue(u,j)`, also as a share of `Σ_u Σ_{j∈T_u} test_revenue(u,j)`.
   - Optional: NDCG@10 and catalogue coverage (number of distinct items recommended).
6. **Popularity baseline.** `pop_j` = number of distinct train-window accounts that bought j. Also try a last-90-days variant. Apply the same mask of owned items.
7. **Tuning.**
   - Choose λ, k, h, α, β, T_half and γ on the validation fold only (train < 2011-06-01 → targets in Jun–Aug 2011).
   - Then refit on all data before 2011-09-01 and evaluate once on the test fold.
8. **Bootstrap 95% CI for relative lift.**
   - For B = 2,000 resamples, draw eligible customers with replacement. On the **same** resample compute `L_b = metric_model / metric_pop − 1`.
   - Report the 2.5th and 97.5th percentiles (percentile CI) and the share of resamples with L_b ≤ 0.
   - Pairing (same customers for both methods) is essential.
   - For captured revenue, resampling customers handles whale skew. Also report the lift with the top-1% revenue accounts excluded.
9. **Robustness.** Repeat with rolling origins (for example T = 2011-03-01, 2011-06-01, 2011-09-01) and report the mean and spread.

**Leakage mistakes to avoid:**
- Random or LOO splits.
- Computing popularity, co-occurrence or Gram matrices on the full dataset.
- Tuning hyperparameters on the test fold.
- Defining "never bought" using test-period data.
- Restricting candidates to items that sell in the test period.
- Using item prices or revenue from the test window for value weighting.
- Cleaning steps that look ahead. For example, dropping customers who cancel later, or matching cancellations to future invoices. Cleaning rules should be row-local.
- Counting duplicate lines as extra co-purchases.
- Letting one customer's repeated orders inflate co-occurrence (binarise per account).
- Including test-period "C" cancellations as negative targets without a rule (simplest is to ignore them).
- Evaluating only customers who happen to have targets while reporting it as a population hit rate.

### Gaps
- No published EASE/KNN/popularity numbers on Online Retail II under this exact temporal protocol were found. Values must be produced by running the backtest.
- No source was found specifying the "10 never-bought items per customer" protocol as a named standard. It is a sensible design but not a citation.

## Q5. How LinkedIn Account Prioritizer, VALOR and IBM wallet estimation frame prioritisation, uplift and propensity

### Takeaway
The three framings are complementary:
- **IBM** sizes the opportunity: wallet is a high quantile of spend among similar firms, and opportunity = wallet − current spend.
- **LinkedIn** ranks accounts by predicted spend change and product quantity change, and proves value through an RCT on a business KPI.
- **VALOR** argues the right target is **incremental** value-weighted revenue (uplift), not propensity.

For GapSense, Engine 1's offline metric measures *propensity* ("will buy"). Incrementality needs a holdout or A/B design.

### Cited Findings
- **IBM.**
  - MAP gave "a novel regression-based method to estimate the unobservable 'wallet'". — [IBM Research, Interfaces 2010](https://research.ibm.com/publications/operations-research-improves-sales-force-productivity-at-ibm)
  - Perlich, Rosset et al. model wallet as a high quantile (for example the 90th percentile) of spend among similar firms, using quantile kNN or quantile trees. — [IBM RC24278](https://dominoweb.draco.res.ibm.com/reports/rc24278.pdf) (from background file; PDF timed out previously)
- **LinkedIn Account Prioritizer.**
  - XGBoost regressors predict account-level spend change and product-level quantity change.
  - SHAP-based narratives are generated by CrystalCandle.
  - Evaluated by a 6-month account-level A/B test on Renewal Incremental Growth: +8.08%. — [arXiv 2306.07464](https://ar5iv.labs.arxiv.org/html/2306.07464)
- **VALOR** ("Value-Aware Revenue Uplift Modeling with Treatment-Gated Representation for B2B Sales," 2 Apr 2026).
  - It targets "persuadable" accounts in zero-inflated revenue with a value-weighted ranking loss and a Treatment-Gated Sparse-Revenue Network. It also has an interpretable Robust ZILN-GBDT variant.
  - Its production A/B test showed a 2.7× increase in incremental revenue per account. — [arXiv 2604.02472](https://arxiv.org/abs/2604.02472)
  - Per the background file, the paper states that propensity models "fail to separate the effect of the treatment from the likelihood of purchase." — [VALOR HTML](https://arxiv.org/html/2604.02472v1)

### Inferences
- GapSense should layer these as follows:
  1. Engine 1 (EASE) produces a per-account ranked list of never-bought items with relevance × value.
  2. Account priority = Σ of the top-k expected values, optionally capped by an IBM-style peer-quantile wallet gap.
  3. Claims of business impact require a seller-level or account-level holdout (LinkedIn/VALOR style).
- Offline HitRate lift over popularity should be labelled "propensity accuracy," not "incremental revenue."

### Gaps
- Not re-fetched in this session: the IBM wallet paper's accuracy numbers, and VALOR's exact definition of its propensity baseline (the abstract page did not mention propensity; the quote comes from the HTML body via the background file).

## Q6. Planted-pattern synthetic benchmarks (true patterns vs decoys)

### Takeaway
No published benchmark was found that plants cross-sell rules plus *named decoys* (one-whale pairs, seasonal pairs) and scores recall against decoy hits. The standard tools are related but partial:
- QUEST/IBM-style generators.
- Inverse frequent-itemset generation.
- Independence null models for spurious rules.

A GapSense-specific generator is therefore a design contribution and should be described as such.

### Cited Findings
- The QUEST synthetic datasets (T10I4D100K, T40I10D100K) are standard association-mining benchmarks. Cooper & Zito argue that QUEST data has structural properties unlike real baskets and propose an alternative generator. — [Cooper & Zito 2007 (researchr)](https://researchr.org/publication/CooperZ07); [Springer PDF](https://link.springer.com/content/pdf/10.1007/978-3-540-74976-9_39.pdf)
- Inverse frequent-itemset mining generates transaction databases that reproduce a target set of frequent itemsets and supports. This is the closest existing idea to "planting" known patterns. — [arXiv 1207.5466](https://arxiv.org/pdf/1207.5466)
- Generating synthetic databases in which all items occur independently, then comparing discovered rules against them, is a standard way to judge which rules arise by chance. — [US patent 6182070](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/6182070)

### Inferences
Proposed generator: 10,000 accounts, 5,000 SKUs in about 200 categories, 24 months.
1. **Background.** Zipf item popularity (s ≈ 1.0–1.2). Each account has a lognormal number of distinct items (median about 15) and a lognormal size, with order dates spread uniformly. This is the independence null.
2. **True patterns.** Plant K = 50 pairs A→B (and 10 triples).
   - Pick 2–5% of accounts, give them A, and with probability p = 0.3–0.6 give them B 30–180 days later.
   - Vary A's popularity (head, torso, tail) so that recall can be measured by popularity band.
3. **Decoys.**
   - **One-whale pair**: one account buys C and D together in 50 orders with huge quantity and revenue. Distinct-account support is 1, but quantity or revenue co-occurrence is very high.
   - **Seasonal pair**: E and F are both bought by many accounts but only in Nov–Dec, independently of each other. Co-occurrence is driven by shared timing, not affinity.
   - **Popular-popular pair**: two head items with lift ≈ 1.
   - **Bundle-artifact**: two SKUs always on the same invoice because of a catalog kit. Optional; label as true or decoy depending on the business view.
4. **Hold out.** For accounts with A but not yet B at cutoff T, B in (T, T+90d] is the target.
5. **Scores.**
   - Planted recall@10 = share of planted-target accounts whose top-10 contains B.
   - Decoy hit rate = share of all top-10 slots occupied by decoy completions (D given C, F given E, and so on).
   - Precision on planted pairs among recommended (antecedent, consequent) explanations.
   - Report by popularity band.
6. **Expected behaviour** (hypotheses to test, not findings):
   - Binarised per-account matrices with min-support ≥ 3 accounts should ignore the one-whale pair, while revenue-weighted co-occurrence will not.
   - Recency weighting plus a time-window-conditional lift (or month-of-year de-seasonalised popularity) should suppress the seasonal pair.
   - EASE's negative weights and RP3β's β-penalty should reduce popular-popular hits relative to raw co-occurrence.

### Gaps
- No peer-reviewed source was found for "one-whale" or "seasonal decoy" benchmarks in recommender or cross-sell evaluation. The design above is an inference.
- No source was found giving recommended planted-pattern strengths (p, support) for B2B. Values are illustrative.
