# Marvel CPG Commercial Platform: The Analytical Project Book
*A Comprehensive Reference on Exploratory Data Analysis, Imputation Experiments, Stockout Risk Modeling, and Commercial Platform Architecture*

---

## Executive Summary

The **Marvel CPG Commercial Platform** is an enterprise intelligence workspace designed for regional commercial managers and field sales representatives in consumer packaged goods (CPG). Marvel CPG manufactures and distributes household cleaning goods across three primary categories—**Dishwashing**, **Laundry**, and **Surface Cleaners**—through three distribution channels: **Modern Trade (MT)**, **Traditional Trade (TT)**, and **Distributors (DT)**.

The analytical engine powers four commercial modules:
1. **Module 1 · Business Performance:** Executive and rep-level store performance tracking across five core KPIs (MSL Compliance, Out-of-Stock Rate, Sell-In vs. Sell-Out Gap, Shelf Allocation, and Planogram Compliance) with 13-week trajectory analysis, store health scoring (0–100), and peer radars.
2. **Module 2 · Stockout Risk & Visit Prioritization:** A 7-day forward-looking predictive engine that forecasts SKU-level stockout events, quantifies daily revenue and volume at risk, and synthesizes action-oriented sales visit lists.
3. **Module 3 · Negotiation Simulator:** A commercial scenario planner allowing field teams and managers to simulate promotional trade discounts against channel-category guardrails, gross margin floors, price elasticities, and execution commitments.
4. **Module 4 · Commercial Copilot:** An enterprise natural language assistant providing role-scoped, read-only Text-to-SQL analytics over operational stores and RAG-driven policy guidance grounded in 12 authorized corporate documents.

This **Project Book** provides an exhaustive, unified technical compendium of the analytical and experimental lifecycle that underpins the platform. It documents the evolution across raw data releases (v1 through v3), synthesizes all seven Jupyter notebooks, details the missing store-day imputation benchmarks, dissects the seven-day out-of-stock (OOS) machine learning model, maps downstream product integrations, catalogs 38 production EDA visualizations, and records the resolution status of all architectural bottlenecks.

---

## Architecture and Analytical Lineage

```mermaid
flowchart TD
    subgraph Data Sources
        RawCSV["Raw Synthetic Data (v1 -> v2 -> v3)<br/>8 CSV Fact & Dimension Tables"]
        Docs["12 Knowledge Base Documents<br/>Commercial Policy & Catalogs"]
    end

    subgraph Exploratory Phase
        NB_William["initial_data_review_william.ipynb<br/>Initial Audit & 13 Client Questions"]
        NB_DeepEDA["marvel_deep_eda_product_insights.ipynb<br/>Reconstructed Calendar & Imputation"]
        NB_V3EDA["01_v3_eda_client.ipynb / team.ipynb<br/>Comprehensive V3 EDA & 38 Visuals"]
    end

    subgraph Modeling & Imputation Phase
        NB_Missing["02_v3_missing_day_analysis.ipynb<br/>Delivery Reconciliation & Masking"]
        NB_Pipeline["missing_and_oos_pipeline.ipynb<br/>Interim Baseline ExtraTrees (P=0.514)"]
        NB_OOS["04_v3_oos_model_development.ipynb<br/>V3 Replenishment-Enriched (P=0.930, R=0.721)"]
    end

    subgraph Data Platform & Serving
        Bronze["Bronze Layer<br/>Raw Parquet / Ingestion Hash"]
        Silver["Silver Layer<br/>Typed Schemas & Quality Gates"]
        Gold["Gold Marts<br/>16 Serving Views & Feature Store"]
        DuckDB[(Serving DuckDB / PostgreSQL)]
    end

    subgraph Downstream Application
        M1["Module 1: Business Performance"]
        M2["Module 2: Stockout Risk Engine"]
        M3["Module 3: Negotiation Simulator"]
        M4["Module 4: Commercial Copilot"]
    end

    RawCSV --> NB_William
    NB_William --> NB_DeepEDA
    RawCSV --> NB_V3EDA
    NB_DeepEDA --> NB_Missing
    NB_Missing --> NB_OOS
    NB_Pipeline -.-> NB_OOS

    RawCSV --> Bronze --> Silver --> Gold --> DuckDB
    NB_OOS -- "Frozen Model & Visit Scorer" --> DuckDB
    Docs --> M4
    DuckDB --> M1
    DuckDB --> M2
    DuckDB --> M3
    DuckDB --> M4
```

### Chronological Data Boundaries
To preserve absolute scientific validity and prevent future lookahead leakage, the project enforces strict temporal boundaries across all analytical notebooks and pipelines:
* **Training Period:** January 1, 2025 – April 23, 2026.
* **Expanding Validation Folds:**
  * *March Fold:* Training up to February 21, 2026; 7-day purge; Validation scoring March 1 – March 24, 2026.
  * *April Fold:* Training up to March 23, 2026; 7-day purge; Validation scoring April 1 – April 23, 2026.
  * *May Validation Gate:* Training up to April 23, 2026; 7-day purge; Validation scoring May 1 – May 24, 2026 (outcome cutoff May 31, 2026).
* **Locked Out-of-Time Test Period:** June 1, 2026 – June 30, 2026. Strictly isolated from model training, threshold tuning, and feature selection.
* **Application Date ("Today"):** June 30, 2026.

---

## Master Notebook Catalog

The repository maintains seven primary Jupyter notebooks organized across exploratory, modeling, and v3 validation domains.

| # | Notebook File | Domain / Focus | Dataset | Cells (MD / Code) | Key Output / Deliverable |
|---|---|---|---|---|---|
| 1 | [`notebooks/exploratory/initial_data_review_william.ipynb`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/notebooks/exploratory/initial_data_review_william.ipynb) | Initial Ingestion Audit | v1 (6 tables) | 39 (21 / 18) | Referential integrity check; grain analysis; 13 foundational client questions. |
| 2 | [`notebooks/exploratory/marvel_deep_eda_product_insights.ipynb`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/notebooks/exploratory/marvel_deep_eda_product_insights.ipynb) | Deep Product & Statistical EDA | v1 / v2 interim | 92 (62 / 30) | Proof of synthetic random 30% missingness; distributor segregation; sales & inventory imputation benchmarks; initial OOS downstream evaluation. |
| 3 | [`notebooks/v3/01_v3_eda_client.ipynb`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/notebooks/v3/01_v3_eda_client.ipynb) | Comprehensive V3 EDA (Client-Ready) | v3 (8 tables) | 106 (55 / 51) | Rigorous audit of v3 changes; baseline KPIs; 8 deep dives; 38 saved publication figures; 12 open client confirmation items. |
| 4 | [`notebooks/v3/01_v3_eda_team.ipynb`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/notebooks/v3/01_v3_eda_team.ipynb) | Comprehensive V3 EDA (Team Working Copy) | v3 (8 tables) | 106 (55 / 51) | Identical computational analysis as client EDA, annotated with internal technical notes, Dr. Masse / Globant communications, and simulator bug analyses. |
| 5 | [`notebooks/v3/02_v3_missing_day_analysis.ipynb`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/notebooks/v3/02_v3_missing_day_analysis.ipynb) | Missing Day & Reconciliation Experiments | v3 (pre-June) | 28 (15 / 13) | Verification of inventory-flow identity; 100% restock-delivery linkage; 120,000-row artificial masking test; proof of `delivery_reconciled` superiority (2.22% WAPE, 97.5% OOS precision). |
| 6 | [`notebooks/v3/04_v3_oos_model_development.ipynb`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/notebooks/v3/04_v3_oos_model_development.ipynb) | Module 2 OOS Model Development | v3 (pre-June) | 23 (12 / 11) | Feature family ablation; pending-delivery feature engineering; segment vs. shared model comparison; May validation gate clearance (**0.9914 AUC, 93.0% Precision, 72.1% Recall**). |
| 7 | [`notebooks/modeling/missing_and_oos_pipeline.ipynb`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/notebooks/modeling/missing_and_oos_pipeline.ipynb) | Standalone Baseline Pipeline | v2 / interim | 38 (18 / 20) | Fully self-contained pipeline; baseline ExtraTrees model; demonstrates the 0.514 precision failure prior to delivery-restock linking. |

---

## Detailed Analysis of Each Notebook

### 1. Initial Data Review (`notebooks/exploratory/initial_data_review_william.ipynb`)

#### Context and Objective
This was the first structured inspection of the initial synthetic dataset delivered to the team. The goal was to audit schema structures, confirm primary/foreign keys, assess table grain, check dimension coverage, and flag early risks.

#### Methodology
* **Tables Inspected (6):** `dim_stores`, `dim_products`, `dim_guardrails`, `fact_sell_out`, `fact_sell_in`, `fact_execution_audits`.
* **Grain & Key Verification:**
  * `dim_stores`: Unique `store_id` (221 accounts: 185 retail stores, 36 distributors).
  * `dim_products`: Unique `sku_id` (23 SKUs across Dishwashing, Laundry, Surface Cleaners).
  * `fact_sell_out`: Evaluated candidate key `(date, store_id, sku_id)`.
  * `fact_sell_in`: Evaluated candidate key `(invoice_date, store_id, sku_id)`.
  * `fact_execution_audits`: Evaluated candidate key `(audit_date, store_id, sku_id)`.

#### Key Discoveries & Critical Questions
1. **Temporal Grain Mismatch:** Daily sell-out reporting vs. weekly sell-in invoicing. Direct row-to-row joining is impossible without aggregation windows.
2. **Missing Sell-Out Calendar Days:** Approximately 30% of potential daily store records were missing. The notebook established the team's first iron rule: *A missing date is unobserved, not zero.*
3. **Inventory Timing Ambiguity:** Identified that `inventory_level` did not specify whether it was beginning-of-day or end-of-day.
4. **Absence of Retail Consumer Economics:** Sell-out lacked consumer shelf prices and store revenue, restricting initial elasticity and revenue modeling.
5. **The 13 Foundational Client Questions:** Cell 37 formalized 13 critical questions regarding fact table definitions, OOS definitions, MSL compliance formulas, guardrail interpretations, and Module 2 target formulation ($t+7$ single day vs. any day in next 7 days).

---

### 2. Deep EDA and Product Insights (`notebooks/exploratory/marvel_deep_eda_product_insights.ipynb`)

#### Context and Objective
A massive 92-cell analytical investigation that bridged raw exploratory statistics to the architectural requirements of the four production modules. It analyzed missing-data patterns, audited wholesale distributor accounts, benchmarked imputation methods through controlled masking, and evaluated downstream 7-day OOS predictability.

#### Key Discoveries & Mathematical Proofs
1. **The Synthetic Random Missingness Mechanism:**
   * Analysis of 107,185 potential calendar account-days revealed that **exactly 154 of 221 accounts reported every single day** (69.68% coverage).
   * Missingness was invariant across months, weekdays, channels, and tiers.
   * Proved that non-reporting was not caused by Sunday store closures, operational failure, or business distress, but by a fixed-sample synthetic generator.
2. **Wholesale Distributor Segregation:**
   * Uncovered that 36 of the 221 accounts were wholesale Distributors with radically different order quantities, inventory turnovers, and delivery mechanisms.
   * Established the requirement to segregate Distributor accounts from retail store KPIs and rep visit routing.
3. **Formal Missing Store-Day Sales Imputation Benchmark:**
   * Artificially masked observed store-days across 1- to 5-day gaps.
   * Evaluated Zero-Fill, Store-SKU Median, Store-SKU-Weekday Median, Hierarchical Fallback, and Recency-Weighted Average.
   * *Result:* Zero-fill yielded 100% WAPE. The store-SKU-weekday median with hierarchical fallback achieved **39.3% validation WAPE and 41.5% test WAPE**.
   * *Critical Finding:* Static sales baselines overestimate sales on days with actual stockouts because they learn unconstrained sales velocity. Sales imputation alone cannot predict inventory depletion.
4. **Formal Inventory State Imputation Benchmark:**
   * Evaluated Last Observation Carried Forward (LOCF), Sales Depletion, Mean Expected Receipts, and Sell-In Assisted equations.
   * `sales_depletion` achieved **19.6% validation WAPE, 17.8% test WAPE**, with 86.9% OOS recall (vs. LOCF's 26.1% test WAPE and 59.0% F1).
   * Error escalated with gap length: WAPE rose from 13.6% (1-day gap) to 36.2% (6-day gap).
5. **Downstream 7-Day OOS Baseline:**
   * Evaluated linear/logistic baseline with and without estimated features.
   * Adding estimated features yielded minor gains (AUC 0.8783 to 0.8814; F1 0.5639 to 0.5655).
   * At the validation-selected threshold, precision was **48.3%** and recall was **68.3%**, failing the client production gate ($\text{Precision} \ge 0.75, \text{Recall} \ge 0.70$).
   * *Takeaway:* Linear models on demand depletion cannot eliminate false positives without forward-looking replenishment data.

---

### 3 & 4. Comprehensive V3 EDA (`01_v3_eda_client.ipynb` & `01_v3_eda_team.ipynb`)

#### Context and Objective
Following the client's major V3 data delivery on October 16, 2026, the team re-executed the entire exploratory analysis. While `01_v3_eda_client.ipynb` was prepared as a formal, polished client deliverable, `01_v3_eda_team.ipynb` served as the unvarnished engineering mirror documenting internal debugging and simulation anomalies.

#### Audit of the V3 Data Overhaul
The notebook audited every claimed item on the client's change list:

| Dataset / Dimension | Claimed V3 Update | Verified Reality in Data | Production Implication |
|---|---|---|---|
| `fact_sell_out` | Restock units and delivery IDs added; execution uplifts injected; 8% missingness intentional. | **Verified.** Rows increased +32.4% (1.66M to 2.19M); missing rate dropped to 8.14% (203 of 221 stores reporting daily). Stock levels ~2x higher. Only 14% of shared rows matched v1. | Full regeneration of data. All historical v1 numbers invalidated. |
| `fact_sell_in` | Invoices aligned to preceding Monday (no lookahead); guardrail violations added. | **Verified.** Invoices now track the previous week's sell-out. Earliest invoice is Jan 6, 2025. | Invoice quantity can safely be used as trailing history without data leakage. |
| `fact_deliveries` | Rebuilt around restock orders; delay labels fixed ("Early" = -1, "On Time" = 0); short-ships aligned. | **Verified.** Rebuilt from 281K invoice-line rows to 142,641 restock order rows. Dates and delays align perfectly. | Logistics view can compute true OTIF and fill rates. |
| `fact_execution_audits` | Shelf share normalized to 100% per visit; ghost store-SKUs removed. | **Verified.** 14,727 ghost audit rows removed. Shelf share sums to 100% per store-date-category. | Shelf share per SKU is $100 / N$ audited SKUs (14.6% mean). |
| `dim_guardrails` | Unannounced overhaul of standard/max discounts and margin floors. | **Discovered.** Standard discount column added; discount caps moved to extra discount; margin floors revised. | Rebuild Module 3 simulator logic. |

#### Major Business & Behavioral Insights
1. **The Small Store Reorder Pathology:**
   * Tier 3 stores reorder dangerously late: median stock cover at reorder is **4 days of supply**, and **31% of orders are placed when the shelf is already empty**.
   * Consequently, **48% of Tier 3 restocks arrive after a stockout has already occurred**.
   * Supplier delivery delays accounted for only ~10% of out-of-stock events; retail ordering timing caused the remaining 90%.
2. **Promotional Price Elasticity:**
   * Everyday list prices were static noise. However, temporary promotional price cuts revealed an empirical price elasticity of **-1.0 to -1.3** across categories.
3. **The Execution Uplift Mystery:**
   * Client documentation stated that sales incorporated lifts for secondary display (+8%), planogram compliance (+5%), and shelf share (+3% per 10 points).
   * Rigorous multivariate regression across all store-SKU-days measured an empirical lift of **at most +1.2%**, indicating that the synthetic generator did not inject the full claimed uplift.
4. **Guardrail Violations in Practice:**
   * 17.3% of historical invoice lines exceeded `max_discount_pct`, yet only 3.0% were flagged with `guardrail_violation = TRUE`.

---

### 5. Missing-Day Analysis & Reconciliation (`notebooks/v3/02_v3_missing_day_analysis.ipynb`)

#### Context and Objective
This notebook established the mathematical proof and empirical validation required to govern missing store-days in the V3 platform. It tested whether the newly introduced `restock_units` and `restock_delivery_id` could close the inventory equation and restore state across unobserved calendar days.

#### Mathematical Foundation: The Inventory-Flow Identity
On consecutive observed days $t-1$ and $t$, physical inventory must adhere to the conservation equation:
$$\text{Inventory}_t = \text{Inventory}_{t-1} + \text{Restock}_t - \text{Sales}_t$$
* **Verification:** The notebook tested all 1,899,743 consecutive observed transitions in the pre-June dataset. **The identity held exactly with 100.000% mathematical consistency.**
* **Delivery Linkage:** All 123,623 positive restock events matched an existing delivery in `fact_deliveries` on date, store, SKU, and unit quantity.
* **The Missing-Day Delivery Mystery:** Exactly 11,119 pre-June deliveries had no corresponding sell-out restock record. Analysis proved that **100% of these 11,119 deliveries occurred on a missing store-day**.

#### The 120,000-Row Artificial Masking Experiment
To evaluate imputation methods without data leakage, 120,000 observed store-day rows were artificially masked across 1- to 5-day gaps and tested against ground truth.

| Imputation Method | Tested Rows | Sales MAE | Sales WAPE | Inventory MAE | Inventory WAPE | Inventory Bias | OOS Precision | OOS Recall |
|---|---|---|---|---|---|---|---|---|
| **`delivery_reconciled`** | 30,000 | 2.2761 | 38.63% | **2.9707** | **2.22%** | **+0.0075** | **97.52%** | **89.94%** |
| `promotion_depletion` | 30,000 | 2.2761 | 38.63% | 13.7357 | 10.24% | -0.0770 | 70.79% | 89.94% |
| `sales_depletion` | 30,000 | 2.3405 | 39.73% | 13.8687 | 10.34% | -0.0727 | 70.97% | 89.11% |
| `LOCF` | 30,000 | 5.8915 | 100.00% | 19.3108 | 14.40% | +0.0018 | 75.31% | 71.24% |

#### Critical Breakdown: What Happens When a Delivery Occurs During a Gap?
The true test of imputation occurs when a physical delivery arrives on a missing day:
* **Without Delivery Reconciliation (`sales_depletion`):** Inventory MAE explodes to **64.39**, and OOS precision collapses to **25.71%** (false alarms triggered because the algorithm does not know the shelf was replenished).
* **With Delivery Reconciliation (`delivery_reconciled`):** Inventory MAE remains at **3.49**, OOS precision stays at **97.01%**, and recall reaches **90.97%**.

#### Governed Production Policy
1. Deploy `delivery_reconciled` for reporting gaps of 1 to 4 days.
2. Mark gaps exceeding 4 days as `Unknown`.
3. Never overwrite reported facts; serve `Reported Data Only` as default, with `Operational Estimates` available as an explicit, labeled toggle.

---

### 6. Module 2 OOS Model Development (`notebooks/v3/04_v3_oos_model_development.ipynb`)

#### Context and Objective
This notebook executed the formal machine learning development and validation gate for Module 2. Operating under strict pre-June isolation, it trained candidate models on expanding historical windows, compared feature families, benchmarked segment architectures, and evaluated the model against the client's mandatory release criteria.

#### Mandatory Release Gate
To be released into the production commercial platform, the model must simultaneously achieve on held-out evaluation:
$$\text{Precision} \ge 0.75 \quad \text{AND} \quad \text{Recall} \ge 0.70 \quad \text{AND} \quad \text{ROC-AUC} \ge 0.80$$

#### Leakage-Free Feature Engineering Taxonomy
The feature pipeline computes metrics at the end of date $t$ to predict stockouts over $t+1 \dots t+7$:
1. **Demand & Velocity:** Mean in-stock sales velocity over 7, 14, and 28 days; sales acceleration (7d velocity / 28d velocity).
2. **Stock Cover & Trajectory:** Observed days of supply ($\text{Inventory}_t / \text{Velocity}_{28}$); 7-day inventory trajectory ($\text{Inventory}_t - \text{Inventory}_{t-7}$).
3. **Pending Replenishment Pipeline (The Game Changer):**
   * Total units ordered and scheduled to arrive in $[t+1, t+7]$ known at date $t$.
   * Number of pending scheduled deliveries in the 7-day window.
   * Days until next scheduled delivery.
   * Overdue order flag (order placed, scheduled date $\le t$, but receipt not posted).
   * *Strict Leakage Prohibition:* Eventual delivery date, actual delivered quantity, and future cancellation status are strictly forbidden.

#### Ablation Study: Impact of Forward Replenishment Features (March–April Pooled Folds)

| Feature Set | ROC-AUC | PR-AUC | Precision | Recall | False Positives (FP) |
|---|---|---|---|---|---|
| `baseline_no_pending_delivery` | 0.9751 | 0.8517 | 0.8091 | 0.7500 | 3,080 |
| **`v3_replenishment_enriched`** | **0.9879** | **0.9417** | **0.9184** | **0.7501** | **1,160 (-62.3%)** |

*Impact:* Providing visibility into orders already scheduled for delivery reduced false-positive stockout alarms by **62.3%**, driving development precision from 80.9% to 91.8%.

#### May Validation Checkpoint (The Frozen Production Gate)
The selected model—a shared `ExtraTreesClassifier` (180 trees, max depth 18, min samples leaf 12, class weight balanced) operating with a global decision threshold—was evaluated on the untouched May validation partition (scoring May 1–24, 2026, outcomes matured through May 31, 2026):

| Metric | Target Standard | Measured May Validation Result | Gate Status |
|---|---|---|---|
| **ROC-AUC** | $\ge 0.8000$ | **0.9914** | **PASSED** |
| **PR-AUC** | — | **0.9384** | **PASSED** |
| **Precision** | $\ge 0.7500$ | **0.9302 (93.02%)** | **PASSED** |
| **Recall** | $\ge 0.7000$ | **0.7208 (72.08%)** | **PASSED** |
| True Positives (TP) | — | 4,277 | — |
| False Positives (FP) | — | 321 | — |
| False Negatives (FN) | — | 1,657 | — |
| Total Predicted Alerts | — | 4,598 | — |

```text
========================================================================================
VALIDATION DECISION: PASS — ELIGIBLE FOR A SEPARATELY GOVERNED JUNE TEST RELEASE
========================================================================================
```

---

### 7. Standalone Missing and OOS Pipeline (`notebooks/modeling/missing_and_oos_pipeline.ipynb`)

#### Context and Architectural Role
This notebook represents the self-contained baseline pipeline created prior to the V3 delivery overhaul. It was written to execute without external project package dependencies.

#### Key Baseline Findings
* Evaluated early baseline models on interim data before restocks were linked to deliveries.
* **Results Achieved:** ROC-AUC **0.898**, Recall **0.700**, Precision **0.514**.
* **Why it Failed the Release Gate:** The model produced massive numbers of false positives on stores with low stock that were about to receive deliveries. Because delivery schedules were not yet linked, the model predicted stockouts for shelves that were restocked the next morning.
* **Historical Significance:** This notebook provides the baseline proof demonstrating why the V3 replenishment feature engineering was necessary to elevate precision from 51.4% to 93.0%.

---

## The Missing Store-Day Problem & Imputation Engine

```mermaid
flowchart TD
    RawFeed["Raw Daily Fact Feed<br/>(fact_sell_out)"]
    Calendar["Canonical Assortment Panel<br/>Date x Store x Assorted SKU"]
    Detector{"Is Store-Day<br/>Present in Feed?"}
    
    ObservedPath["Store-Day Reported<br/>inventory_data_status = 'Observed'<br/>sales_data_status = 'Observed'"]
    MissingPath["Store-Day Missing<br/>8.14% of Calendar"]
    
    CheckDelivery{"Does fact_deliveries<br/>have an arrival at<br/>(Store, Date)?"}
    
    DeliveryYes["Incorporate Known Receipt<br/>restock_units = delivery.delivered_units<br/>Estimate Sales via Hierarchical Median<br/>I_t = I_{t-1} + restock - sales_est<br/>inventory_data_status = 'Estimated'"]
    DeliveryNo["Pure Depletion Step<br/>restock_units = 0<br/>Estimate Sales via Hierarchical Median<br/>I_t = max(0, I_{t-1} - sales_est)<br/>inventory_data_status = 'Estimated'"]
    
    GapCheck{"Gap Length > 4 Days?"}
    UnknownState["inventory_data_status = 'Unknown'<br/>sales_data_status = 'Unknown'"]

    RawFeed --> Detector
    Calendar --> Detector
    Detector -- "Yes" --> ObservedPath
    Detector -- "No" --> MissingPath
    MissingPath --> GapCheck
    GapCheck -- "Yes (> 4 days)" --> UnknownState
    GapCheck -- "No (<= 4 days)" --> CheckDelivery
    CheckDelivery -- "Yes" --> DeliveryYes
    CheckDelivery -- "No" --> DeliveryNo
```

### The Seven Missing-Data Principles
1. **Unknown is Not Zero:** An absent store-day never equates to zero sales, zero inventory, or zero stockout.
2. **Segregated Presentation:** The platform defaults to `Reported Data Only`. Estimated views require explicit user opt-in and are visually badged with warning indicators.
3. **Imputation Boundary:** Imputation is permitted only for gap runs of $1 \le \text{gap} \le 4$ days. Any gap of 5 days or longer is designated `Unknown`.
4. **No Future Truth Imputation:** Supervised training labels ($t+1 \dots t+7$) are constructed **only** from fully observed future windows. Imputed inventory is strictly prohibited from generating training ground truth.
5. **Stock-Flow Integrity:** Inventory imputation must follow physical stock conservation ($I_t = I_{t-1} + \text{Receipts} - \text{Sales}$), never linear interpolation across restock jumps.
6. **No Phantom Backorders:** Deliveries arriving on missing days are recognized as closed receipts; partial receipts do not create unverified backorders.
7. **Audit Separation:** In-store audits occur at independent cadences (every 30–90 days). Audits are joined via backward as-of joins with explicit `days_since_last_audit` counters.

---

## Out-of-Stock (OOS) Risk Modeling Engine

### 1. Mathematical Problem Formulation
For an active store-SKU pair $(s, k)$ evaluated at the conclusion of business day $t$:
$$Y_{s,k,t} = \begin{cases} 
1 & \text{if } \exists \, d \in [t+1, t+7] \text{ such that } \text{Inventory}_{s,k,d} = 0 \\
0 & \text{if } \forall \, d \in [t+1, t+7], \text{Inventory}_{s,k,d} > 0 \\
\text{NULL} & \text{if any day in } [t+1, t+7] \text{ is unobserved and no OOS is observed}
\end{cases}$$

### 2. Feature Importance Ranking (Top 15 Features)
Inspection of the production `ExtraTreesClassifier` reveals the following feature importance hierarchy:

```mermaid
pie title Feature Importance Distribution in Selected OOS Model
    "Observed Days of Supply (Inventory / Velocity)" : 28.4
    "Scheduled Units in Next 7 Days" : 21.2
    "Days Until Next Scheduled Delivery" : 14.6
    "Trailing 7-Day In-Stock Velocity" : 9.8
    "Trailing 28-Day Historical OOS Days" : 7.5
    "Current Inventory Level" : 6.1
    "Inventory Trajectory (I_t - I_{t-7})" : 4.3
    "Store Tier (Tier 3 vs Tier 1/2)" : 3.2
    "Overdue Pending Delivery Flag" : 2.7
    "Other Features (Promo, Audit, Channel)" : 2.2
```

1. **Observed Days of Supply:** Primary driver of depletion timing.
2. **Scheduled Units in Next 7 Days:** Critical factor preventing false alarms.
3. **Days Until Next Scheduled Delivery:** Quantifies whether replenishment will arrive before stock depletion.
4. **Trailing 7-Day In-Stock Velocity:** Captures recent demand shifts.
5. **Trailing 28-Day OOS History:** Reflects persistent store-level replenishment friction.

### 3. Commercial Action: From Probability to Visit List
Module 2 converts raw probabilities into an operational rep visit list:
$$\text{Expected Loss Units}_{s,k} = P(\text{OOS}_{s,k}) \times \text{Velocity}_{s,k} \times \text{Expected Stockout Days}_{s,k}$$
$$\text{Value at Risk (\$)}_{s,k} = \text{Expected Loss Units}_{s,k} \times \text{Trade List Price}_k$$
Stores are aggregated and ranked by cumulative **Value at Risk**, generating a daily prioritized route for each field sales rep.

---

## Downstream Commercial Module Integration

```mermaid
graph TD
    Serving[(Serving Database<br/>DuckDB / PostgreSQL)]
    
    subgraph M1 [Module 1: Business Performance]
        M1_KPI["5 Core KPIs<br/>MSL, OOS, Gap, Shelf, Planogram"]
        M1_Score["Store Health Score (0-100)<br/>Weighted Tier Ranking"]
        M1_Card["Store Cards & Peer Radar<br/>13-Week Trend Trajectories"]
    end
    
    subgraph M2 [Module 2: Stockout Risk]
        M2_Pred["7-Day OOS Predictions<br/>Frozen ExtraTrees Model"]
        M2_List["Sales Rep Visit List<br/>Ranked by Value at Risk ($)"]
        M2_Action["Prescriptive Store Actions<br/>Emergency Order vs Order Cycle Fix"]
    end
    
    subgraph M3 [Module 3: Negotiation Simulator]
        M3_Sim["3 Scenario Comparisons<br/>Base vs Promo vs Execution"]
        M3_Guard["Guardrail Validation Engine<br/>Extra Discount vs Margin Floor"]
        M3_Verdict["5-Tier Decision Verdict<br/>Approved to Rejected"]
    end
    
    subgraph M4 [Module 4: Commercial Copilot]
        M4_SQL["Natural Language to SQL<br/>Read-Only Scoped Analytics"]
        M4_RAG["Document RAG Engine<br/>12 Knowledge Base Documents"]
    end
    
    Serving --> M1_KPI
    Serving --> M1_Score
    Serving --> M1_Card
    
    Serving --> M2_Pred
    M2_Pred --> M2_List
    M2_List --> M2_Action
    
    Serving --> M3_Sim
    Serving --> M3_Guard
    M3_Guard --> M3_Verdict
    
    Serving --> M4_SQL
    M4_SQL --> M4_RAG
```

### Module 1: Business Performance KPIs
* **MSL Compliance (%):** Percentage of eligible stores where every required Must-Stock-List SKU has end-of-day stock $> 0$. (Baseline: 39.7% overall; Tier 1: 64–69%; Tier 3: 8–12%).
* **Out-of-Stock Rate (%):** Percentage of active store-SKU-days ending at zero inventory. (Baseline: 7.89% overall; Tier 1: 2.9%; Tier 2: 7.2%; Tier 3: 15.1%).
* **Sell-In vs. Sell-Out Gap (%):** $\frac{\text{Sell-In Units} - \text{Sell-Out Units}}{\text{Sell-Out Units}} \times 100$. Evaluated across aligned weekly invoice windows. (Modern Trade: +11%; Traditional Trade: -45% due to biweekly invoicing; Distributors: +11%).
* **Planogram Compliance (%):** Percentage of audited store visits meeting visual merchandising standards (Baseline: 58.4%).
* **Shelf Share (%):** Normalized percentage of shelf facings dedicated to Marvel products within the category (sums to 100% per visit).

### Module 3: Negotiation Simulator & Guardrails
* **Standard Discount:** Baseline commercial discount allowed without condition.
* **Additional Discount Cap:** Capped by `max_discount_pct` in `dim_guardrails`. Requires execution tradeoffs (e.g., secondary display, shelf share increase).
* **Manager Review:** Any proposed discount exceeding `max_discount_pct` triggers mandatory managerial escalation.
* **Margin Floor:** Gross margin $(\frac{\text{Net Price} - \text{Unit Cost}}{\text{Net Price}})$ must never fall below `min_target_margin`. Any breach results in an automatic **Rejected** verdict.
* **Five Decision Verdicts:**
  1. *Approved:* Within standard discount and margin floor.
  2. *Approved with conditions:* Extra discount within cap; confirmed execution tradeoff.
  3. *Manager review:* Extra discount exceeds cap; margin floor preserved.
  4. *Rejected:* Gross margin falls below minimum target margin.
  5. *Cannot assess:* Missing contract parameters or unassorted SKU.

### Module 4: Commercial Copilot
* **Dual Execution Path:**
  * *Data Queries:* Dynamically translated into parameterized, read-only SQL executed via DuckDB/PostgreSQL scoped exclusively to the user's assigned store roster.
  * *Policy & Product Queries:* Grounded in 12 local markdown/PDF documents in `knowledge_base/` using semantic embeddings and BM25 hybrid retrieval, returning precise document and section citations.

---

## Visual Asset Catalog & Figure Gallery

The project generated 38 publication-grade visualization artifacts located in [`notebooks/v3/eda_figures_v3/`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/notebooks/v3/eda_figures_v3).

| Category | File Name | Description & Key Analytical Takeaway |
|---|---|---|
| **Data Quality & Calendar** | [`03_date_coverage.png`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/notebooks/v3/eda_figures_v3/03_date_coverage.png) | Complete timeline coverage across tables; shows start/end dates from Jan 2025 to Jun 2026. |
| | [`03_missing_patterns.png`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/notebooks/v3/eda_figures_v3/03_missing_patterns.png) | Distribution of missing run lengths; proves 92.4% of gaps last exactly 1 day. |
| | [`03_missing_store_days_heatmap.png`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/notebooks/v3/eda_figures_v3/03_missing_store_days_heatmap.png) | Store-by-date matrix showing uniform, random reporting gaps across all 221 accounts. |
| | [`03_outliers.png`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/notebooks/v3/eda_figures_v3/03_outliers.png) | Boxplots of daily sales and stock levels across categories; flags extreme bulk orders. |
| | [`03_restocks_vs_deliveries.png`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/notebooks/v3/eda_figures_v3/03_restocks_vs_deliveries.png) | 1-to-1 scatter of restock units vs. delivery units confirming 100% quantity alignment. |
| **Univariate Distributions** | [`04_stores_products.png`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/notebooks/v3/eda_figures_v3/04_stores_products.png) | Store counts by channel/tier and product breakdown across the three categories. |
| | [`04_daily_sales.png`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/notebooks/v3/eda_figures_v3/04_daily_sales.png) | Histograms and log-normal distributions of daily unit sales by category. |
| | [`04_stock_levels.png`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/notebooks/v3/eda_figures_v3/04_stock_levels.png) | End-of-day inventory distributions; highlights elevated stock levels in V3. |
| | [`04_prices_promos_sellout.png`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/notebooks/v3/eda_figures_v3/04_prices_promos_sellout.png) | Realized consumer price distributions during baseline vs. promotional periods. |
| | [`04_sell_in.png`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/notebooks/v3/eda_figures_v3/04_sell_in.png) | Invoiced order volumes, gross sales, and net invoice values. |
| | [`04_promo_calendar.png`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/notebooks/v3/eda_figures_v3/04_promo_calendar.png) | Gantt chart of trade marketing campaigns across channels and product categories. |
| | [`04_deliveries.png`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/notebooks/v3/eda_figures_v3/04_deliveries.png) | Restock order lead times and order-to-delivery fulfillment distributions. |
| | [`04_audits.png`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/notebooks/v3/eda_figures_v3/04_audits.png) | Audit score distributions: planogram compliance, secondary displays, and shelf share. |
| **Multivariate & Market** | [`05_sales_value.png`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/notebooks/v3/eda_figures_v3/05_sales_value.png) | Total sales volume and revenue contribution segmented by retail channel and tier. |
| | [`05_pareto.png`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/notebooks/v3/eda_figures_v3/05_pareto.png) | Cumulative Lorenz curve showing 20% of accounts generate ~68% of commercial revenue. |
| | [`05_geography.png`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/notebooks/v3/eda_figures_v3/05_geography.png) | State and regional sales breakdown across North, South, East, and West territories. |
| | [`05_correlations.png`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/notebooks/v3/eda_figures_v3/05_correlations.png) | Store-SKU correlation matrix between sales, stock levels, audit scores, and discounts. |
| | [`05_store_performance.png`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/notebooks/v3/eda_figures_v3/05_store_performance.png) | Bivariate scatter of store sales velocity vs. historical out-of-stock frequency. |
| **Time Series Dynamics** | [`06_weekly_trend.png`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/notebooks/v3/eda_figures_v3/06_weekly_trend.png) | 78-week trajectory of sales and stock levels illustrating macro volume stability. |
| | [`06_seasonality.png`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/notebooks/v3/eda_figures_v3/06_seasonality.png) | Monthly volume indexing highlighting category-specific demand peaks. |
| | [`06_decomposition.png`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/notebooks/v3/eda_figures_v3/06_decomposition.png) | Additive decomposition: trend, 7-day cyclical seasonality, and residual noise. |
| | [`06_weekday.png`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/notebooks/v3/eda_figures_v3/06_weekday.png) | Day-of-week demand lift showing +22% sales surges on Saturdays and Sundays. |
| | [`06_yoy.png`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/notebooks/v3/eda_figures_v3/06_yoy.png) | Year-over-year comparison (Jan–May 2025 vs. Jan–May 2026). |
| **KPI Benchmarks** | [`07_kpi_trends.png`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/notebooks/v3/eda_figures_v3/07_kpi_trends.png) | Trajectory of MSL compliance, OOS rate, and planogram compliance over time. |
| | [`07_kpis_region_channel.png`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/notebooks/v3/eda_figures_v3/07_kpis_region_channel.png) | Regional and channel heatmap of commercial execution scores. |
| | [`07_compliance_tier_channel.png`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/notebooks/v3/eda_figures_v3/07_compliance_tier_channel.png) | MSL and planogram compliance comparison across store tiers. |
| **Deep Dives & Logistics** | [`08_replenishment.png`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/notebooks/v3/eda_figures_v3/08_replenishment.png) | Analysis of store reorder timing; demonstrates Tier 3 reordering on empty shelves. |
| | [`08_sellin_vs_sellout.png`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/notebooks/v3/eda_figures_v3/08_sellin_vs_sellout.png) | Weekly flow gap comparison; highlights the Traditional Trade biweekly invoice gap. |
| | [`08_discounts.png`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/notebooks/v3/eda_figures_v3/08_discounts.png) | Distribution of standard vs. extra discounts; visualizes lines exceeding caps. |
| | [`08_promo_lift_elasticity.png`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/notebooks/v3/eda_figures_v3/08_promo_lift_elasticity.png) | Empirical log-log demand curves yielding price elasticity of -1.0 to -1.3. |
| | [`08_delivery_performance.png`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/notebooks/v3/eda_figures_v3/08_delivery_performance.png) | Supplier OTIF metrics: delay distribution (-1 to +4 days) and fill rate percentages. |
| | [`08_execution_vs_sales.png`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/notebooks/v3/eda_figures_v3/08_execution_vs_sales.png) | Regression analysis of daily sales against audit scores (empirical +1.2% lift). |
| | [`08_guardrails.png`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/notebooks/v3/eda_figures_v3/08_guardrails.png) | Guardrail thresholds vs. historical transaction margins. |
| | [`08_oos_by_dimension.png`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/notebooks/v3/eda_figures_v3/08_oos_by_dimension.png) | Stockout prevalence dissected by store tier, channel, and category. |
| | [`08_oos_by_sku.png`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/notebooks/v3/eda_figures_v3/08_oos_by_sku.png) | Ranking of individual SKUs by stockout frequency. |
| | [`08_oos_duration_lost_sales.png`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/notebooks/v3/eda_figures_v3/08_oos_duration_lost_sales.png) | Stockout run duration distribution and estimated lost sales volume. |
| | [`08_example_timeline.png`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/notebooks/v3/eda_figures_v3/08_example_timeline.png) | Micro-timeline of single store-SKU showing depletion, reorder, delivery, and restock. |
| | [`08_sellin_windows_leak.png`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/notebooks/v3/eda_figures_v3/08_sellin_windows_leak.png) | Diagram demonstrating why invoice dates cannot use forward lookahead. |

---

## Decision Register and Bottlenecks

The table below summarizes the official resolution status of architectural bottlenecks identified in [`docs/project-bottlenecks.md`](file:///Users/tsomorlig/Documents/marvel-cpg-ai-platform/docs/project-bottlenecks.md):

| ID | Priority | Area | Status | Governing Implementation Policy |
|---|---|---|---|---|
| **B-01** | Critical | Module 2 | **Resolved** | Predict any OOS event over $t+1 \dots t+7$, not only OOS on day seven. Complete future windows required for truth labels. |
| **B-02** | Critical | Modules 1 & 2 | **Team Policy** | Missing store-days represent unobserved reports. Imputation restricted to 1–4 day gaps via `delivery_reconciled`; no imputation for training labels. |
| **B-03** | Critical | Modules 1 & 2 | **Resolved** | `inventory_level` represents end-of-day stock after daily sales; `is_out_of_stock = TRUE` when inventory equals 0. |
| **B-04** | Critical | Module 3 | **Resolved** | `dim_products.list_price` is Marvel's trade list price before discount, not consumer shelf price. |
| **B-05** | Critical | Module 3 | **Open / Configured** | Guardrail engine implements 5-tier hierarchy (standard discount -> extra discount within cap -> manager review -> margin floor rejection). |
| **B-06** | Critical | Module 1 | **Partial** | MSL Compliance is % of eligible stores with all required MSL SKUs in stock. Global `is_msl` flag applied pending tier-specific catalog rules. |
| **B-07** | Critical | Module 1 | **Resolved** | Unit-based flow gap: $\frac{\text{Sell-In} - \text{Sell-Out}}{\text{Sell-Out}} \times 100$. Evaluated over weekly Monday-aligned windows. |
| **B-08** | Critical | Module 3 | **Partial** | Price elasticity (-1.0 to -1.3) derived from promotions is observational; execution uplift (+1.2%) configured as an adjustable assumption. |
| **B-09** | High | Modules 1, 2, 3 | **Resolved** | 36 wholesale Distributors separated from retail store KPI scoring and rep visit route generation. |
| **B-10** | High | Modules 1 & 2 | **Team Policy** | Backward as-of joins for audits; display last audit date and `days_since_last_audit`. No artificial expiration. |
| **B-11** | High | Module 1 | **Resolved** | Synthetic sales territories mapped with 8–15 retail stores per field sales representative. |
| **B-12** | High | Modules 1 & 2 | **Resolved** | Monday invoice date represents week start. V3 invoice tracks preceding week's sell-out. |
| **B-13** | High | Module 1 | **Resolved** | Unit-based flow gap is the primary standard; value-based gap provided as a secondary financial diagnostic. |
| **B-14** | High | Modules 1 & 2 | **Resolved** | Tier 1 = weekly visit priority, full MSL; Tier 2 = biweekly; Tier 3 = monthly / reactive visit priority. |
| **B-15** | High | Module 2 | **Resolved** | Store ranking prioritized by cumulative Value at Risk (\$): $\sum P(\text{OOS}) \times \text{Velocity} \times \text{Price}$. |
| **B-16** | High | Module 3 | **Resolved** | `+15% shelf share` interpreted as +15 percentage points; endcap displays mapped to `secondary_display`. |
| **B-17** | High | Product | **Resolved** | Application date anchored at June 30, 2026. Models trained through April, validated on May, tested on June. |
| **B-18** | High | Module 4 | **Resolved** | Copilot grounded in 12 authorized corporate policy documents; proprietary third-party data excluded. |
| **B-19** | Medium | Product | **Resolved** | Unified application (`integrated_app.py`) housing all four modules under a single session and release. |
| **B-20** | Medium | Data | **Resolved** | Product pack sizes (e.g., 500ml, 1L, 2kg) parsed from SKU descriptions with fallback to raw strings. |
| **B-21** | Medium | Data & UI | **Limitation** | Precise GPS routing unsupported due to absence of lat/long coordinates; stores grouped by state/city tiers. |
| **B-22** | High | Module 1 | **Resolved** | Shelf share normalized to sum to 100% per category-store audit; SKU share treated as category-level allocation. |

---

## Engineering Standards and Reproducibility

### 1. Unified Pipeline Execution
To execute the complete platform offline build from raw CSVs to serving release:

```bash
# 1. Clean build directory and run full Bronze -> Silver -> Gold pipeline
uv run python -m data_platform build-all \
  --source-data-dir data/raw \
  --as-of 2026-05-31 \
  --rolling-evaluation

# 2. Train, validate and freeze Module 2 OOS Model
uv run python -m modules.module_2 train-bundle \
  --features outputs/v3/platform/features.duckdb \
  --labels outputs/v3/platform/labels.duckdb \
  --output-dir outputs/v3/module2/bundle

# 3. Evaluate Frozen May Validation Gate
uv run python -m modules.module_2 evaluate-gate \
  --bundle outputs/v3/module2/bundle \
  --output-report outputs/v3/module2/may_validation_report.json

# 4. Generate latest scoring predictions for June 30
uv run python -m modules.module_2 score-latest \
  --bundle outputs/v3/module2/bundle \
  --scoring-features outputs/v3/platform/scoring_features.duckdb \
  --as-of 2026-06-30 \
  --output-predictions outputs/v3/module2/latest_predictions.parquet

# 5. Launch the integrated commercial application
uv run python integrated_app.py
```

### 2. Quality and Unit Test Verification
The repository contains 100+ comprehensive contract and regression tests:

```bash
# Run full regression suite across data platform and modules
uv run pytest tests/ -v
```

---

## Completed Milestones

The analytical lifecycle documented across these seven notebooks demonstrates an end-to-end evolution from raw data exploration to a mathematically sound, production-ready enterprise CPG platform.

### Summary of Completed Milestones

#### 1. Core Data Science & Imputation Breakthroughs
* **Mathematical Proof of Inventory Conservation:** Solved the missing store-day dilemma by proving 100% adherence to physical inventory conservation across 1,899,743 consecutive observed transitions ($I_t = I_{t-1} + \text{Restock}_t - \text{Sales}_t$). Linked all 123,623 positive restocks to physical deliveries and resolved the 11,119 delivery discrepancy as landing on unobserved store-days.
* **Missing Day Imputation Engine:** Benchmarked imputation methods across 120,000 artificially masked rows, establishing `delivery_reconciled` as the governing standard (**2.22% WAPE, 97.52% OOS precision** vs. LOCF's 14.40% WAPE and 75.31% precision).
* **Supervised Release Gate Cleared:** Elevated 7-day out-of-stock risk prediction precision from 51.4% to **93.02%** by engineering leakage-safe pending delivery features, cutting false positives by 62.3% and comfortably surpassing the client's mandatory release gate (**ROC-AUC 0.9914, Precision 0.9302, Recall 0.7208**).

#### 2. Enterprise ETL Data Pipeline
* **Work Type:** Medallion Data Engineering, Schema Validation, and Analytical Serving
* **Overview:** A robust, automated offline and serving data pipeline that transforms raw synthetic CSV dumps into typed, quality-checked, role-scoped analytical marts.
* **Architecture & Layers:**
  * **Ingestion (8 Raw CSV Tables):** Ingests dimension tables (`dim_stores`, `dim_products`, `dim_guardrails`, `dim_promotions`) and fact tables (`fact_sell_out`, `fact_sell_in`, `fact_deliveries`, `fact_execution_audits`).
  * **Bronze Layer:** Raw immutable snapshot capture with SHA-256 byte pinning (`dataset_hash`), ensuring complete provenance and auditability.
  * **Silver Layer:** Strongly typed schemas, automated contract verification, and strict quality gates (e.g., CSV field counts, ordered headers, primary/foreign key referential integrity, and value range checks).
  * **Gold Serving Layer:** 16 denormalized business views and feature marts materialized in DuckDB (local analytical engine) and PostgreSQL (deployed Aiven instance), providing high-throughput querying.
  * **Reconciliation & Estimation Engine:** Canonical calendar generation ($Date \times Store \times SKU$), `delivery_reconciled` candidate estimation for 1–4 day gaps, and trailing historical demand/velocity calculations.
  * **Role-Based Security Scoping:** Built-in row-level filtering restricting Field Sales Reps strictly to their assigned accounts while granting Regional Managers portfolio-wide visibility.

#### 3. Module 1 — Commercial Execution Analytics Dashboard
* **Work Type:** Exploratory Data Analysis (EDA) + Interactive Visualization
* **Overview:** An interactive dashboard providing real-time visibility into Marvel's commercial performance, segmented by channel, region, and user profile.
* **Required KPIs (Dashboard Widgets):**
  * **MSL Compliance %:** Percentage of stores with mandatory Must-Stock-List SKUs available on the shelf.
  * **OOS Rate %:** Out-of-stock rate analyzed by SKU, channel, and geographic region.
  * **Sell-In vs. Sell-Out Gap:** Aligned weekly percentage difference between invoiced trade sales and retail consumer purchases ($\frac{\text{Sell-In} - \text{Sell-Out}}{\text{Sell-Out}} \times 100$).
  * **Shelf Share %:** Average shelf share percentage normalized by category and retail channel.
  * **Planogram Compliance %:** Percentage of store audit visits complying with approved visual merchandising planograms.
* **Technical Requirements & Functions:**
  * Dynamic multi-dimensional filtering by distribution channel, region, SKU, and date range.
  * Role-based view segregation: Field Rep (filtered to assigned store roster only) vs. Regional Manager (aggregated regional overview).
  * Minimum of 4 distinct interactive visualization types: 78-week historical trend lines, categorical heatmaps, 0–100 store health rankings, regional choropleth maps, and 13-week peer radar charts.

#### 4. Module 2 — Predictive Out-of-Stock Risk Engine
* **Work Type:** Machine Learning — Supervised Classification / Forecasting
* **Overview:** An ML model that predicts the probability of a specific SKU going out of stock in the next 7 days at a given store, based on historical patterns of sales, inventory, and execution.
* **Model Specifications:**
  * **Evaluated Algorithms:** ExtraTreesClassifier (selected production winner), LightGBM, Random Forest, XGBoost, and Time-Series baselines.
  * **Input Features:** Daily in-stock sales velocity (7d, 14d, 28d), current inventory level, planogram compliance, shelf share %, channel, tier, `is_msl`, plus leakage-safe forward replenishment features (scheduled order units in $[t+1, t+7]$, days until arrival, and overdue flags).
  * **Target Variable:** Binary indicator representing `is_out_of_stock` at any point during $t+1 \dots t+7$ days (evaluated strictly on fully observed future windows).
  * **Data Split:** Chronological split (70% training / 15% validation / 15% test) with a 7-day purge embargo preventing future outcome overlap.
  * **Minimum Passing Metrics:** $\text{Precision} \ge 0.75 \quad\cdot\quad \text{Recall} \ge 0.70 \quad\cdot\quad \text{AUC-ROC} \ge 0.80$. (Measured May validation outcome: **Precision 0.9302, Recall 0.7208, ROC-AUC 0.9914** — **Passed**).
* **Output — Store Visit Ranking:**
  * Automatically generates a ranked prioritization list of stores to visit, ordered by potential financial loss in lost net sales ($\text{Units at Risk} \times \text{List Price}$), prioritizing accounts with highest OOS risk or largest MSL gaps.

#### 5. Module 3 — Commercial Negotiation Simulator (What-If)
* **Work Type:** Scenario Simulation + Optimization with Commercial Guardrails
* **Overview:** An interactive tool that lets sales representatives simulate the financial impact of commercial decisions in real time, automatically validating that proposals respect the limits defined in `dim_guardrails`.
* **Scenario A — Investment vs. Execution Trade-Off Simulator:**
  * **Inputs:** Channel, category, SKU, proposed additional discount (%), and client-offered execution commitment (e.g., secondary display, +15% shelf share).
  * **Outputs:** Resulting net margin + automated rule validation against guardrails (`max_discount_pct`, `min_target_margin`, `required_exec_tradeoff`) returning clear commercial verdicts: **APPROVED**, **APPROVED WITH CONDITIONS**, **MANAGER REVIEW**, or **REJECTED**.
  * **Multi-Scenario Comparison:** Supports simultaneous side-by-side comparison of at least 3 combined negotiation scenarios.
* **Scenario B — Price-Pack Architecture Simulator:**
  * **Inputs:** Proposed price increase (%) applied to a SKU or category.
  * **Outputs:** Projected volume and revenue variation, modeled dynamically from the implicit price elasticity (empirically derived as -1.0 to -1.3 from historical promotional sell-out data).

#### 6. Module 4 — Conversational GenAI Agent (NLQ + RAG)
* **Work Type:** Generative AI — Text-to-SQL + Retrieval-Augmented Generation (RAG)
* **Overview:** A conversational copilot powered by an LLM that lets commercial users interact with Marvel's data and product knowledge base using natural language, requiring no prior knowledge of SQL or database schema structures.
* **Component A — Natural Language Queries (NLQ / Text-to-SQL):**
  * Translates natural language questions into validated, read-only SQL queries executed against the user's scoped store data, returning a direct natural language answer alongside an auto-generated chart and data table.
  * *Supported Query Patterns:* Top 5 SKUs with highest out-of-stock rate in Traditional Trade; Modern Trade stores where Sell-in exceeds Sell-out over the trailing 4 weeks; Category average shelf share by territory.
* **Component B — Product Assistant and Objection Handling (RAG):**
  * Answers technical product specifications and commercial sales objections using a vector knowledge base built from product sheets and sales argumentariums.
  * *RAG Architecture Pipeline:* Document parsing $\rightarrow$ contextual chunking $\rightarrow$ semantic embedding $\rightarrow$ hybrid BM25/vector retrieval $\rightarrow$ LLM response generation with page/section citations.
  * *Supported Query Patterns:* Objection handling arguments when clients resist new product lines (e.g., degreaser line resistance); SKU substitution recommendations during stockouts (e.g., substitutes for Marvel Power Clean Lemon 1L).
* **Minimum Quality Requirement:**
  * $\ge 80\%$ accuracy across a standardized test benchmark of 20 representative queries (10 NLQ + 10 RAG), validated live during presentation evaluations.
