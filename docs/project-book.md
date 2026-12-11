# Marvel CPG Commercial Workspace: Project Book

**CDA 650 Experiential Learning · Team 1 · Fall 2026**

Junwei Zhang · Sanika Najan · Tsomorlig Khishigbold

| | |
| --- | --- |
| Live demo | <https://marvel-cpg-ai-platform-1.onrender.com/> (demo sign-in, synthetic data) |
| Product video (45 s) | [video/promo.mp4](../video/promo.mp4) |
| Final presentation | [docs/presentations/marvel_final_presentation.html](presentations/marvel_final_presentation.html) |
| How to install and run | [README](../README.md) |

This book tells the story of the project: the problem we were given, what we found in the data, the
decisions we made, how each module works and how well it performs, and what we would do next. The README
explains how to install, run and deploy the workspace; this book links to it instead of repeating it.

---

## Contents

1. [Executive summary](#1-executive-summary)
2. [Business problem](#2-business-problem)
3. [Data](#3-data)
4. [Exploratory analysis: key insights](#4-exploratory-analysis-key-insights)
5. [Module 1: Business Performance](#5-module-1-business-performance)
6. [Module 2: Stockout Risk Prediction](#6-module-2-stockout-risk-prediction)
7. [Module 3: Negotiation Simulator](#7-module-3-negotiation-simulator)
8. [Module 4: Commercial Copilot](#8-module-4-commercial-copilot)
9. [Integrated workspace and deployment](#9-integrated-workspace-and-deployment)
10. [Business impact](#10-business-impact)
11. [Limitations, lessons learned and next steps](#11-limitations-lessons-learned-and-next-steps)
12. [Team and contributions](#12-team-and-contributions)
- [Appendix A: Notebook catalogue](#appendix-a-notebook-catalogue)
- [Appendix B: Figure index](#appendix-b-figure-index)
- [Appendix C: Glossary](#appendix-c-glossary)
- [Appendix D: Reproducing the results](#appendix-d-reproducing-the-results)
- [Appendix E: References](#appendix-e-references)

---

## 1. Executive summary

**The problem.** Marvel CPG sells household cleaning products to 221 stores and distributors through three
channels. Its field reps find stockouts only when they walk into a store, discounts are negotiated without a
clear view of the trade-off, and in-store execution varies widely. The information needed to act sits in
separate files.

**What we built.** One web workspace for two roles, the regional manager and the field sales rep, with four
connected modules that all read the same versioned data release:

| Module | What it answers |
| --- | --- |
| 1 · Business Performance | How are my stores doing on the five commercial KPIs, and which ones need attention? |
| 2 · Stockout Risk | Which store-SKUs will run out in the next 7 days, and which stores should I visit first? |
| 3 · Negotiation Simulator | Does this discount respect the client's guardrails, and what does a list-price change do to volume and profit? |
| 4 · Commercial Copilot | Plain-English questions about my stores' data, or about Marvel's policies and products, with the SQL or the citations shown |

**Key results.**

- **Stockout model.** A LightGBM model predicts whether a store-SKU will be out of stock on any of the next
  7 days. On the held-out June 2026 test it reached **precision 0.888, recall 0.768 and ROC-AUC 0.990**, passing
  the brief's targets (0.75 / 0.70 / 0.80) at the same time. On the May validation window it reached
  0.901 / 0.747 / 0.989.
- **Copilot.** On our 20-question practice set (10 data, 10 policy) the deployed configuration answered
  **20 of 20** correctly, passed all 5 safety checks, and answered in a median 2.5 seconds.
- **Business value.** We estimate the workspace can win back about **$367K a year** in the base case
  (range $163K–$681K), about 1.1% of Marvel's $32.5M net sales. Most of it ($256K) comes from preventing
  stockouts.

**How we got the data to work.** The model failed the targets on the first two versions of the data. Our
missing-value analysis showed why: the data could not reveal when a shelf would be restocked. We took that
evidence to the client, and the third version linked every restock to its delivery. With it the model met all
three targets (section 3.2).

**What we learned from the data.** Stockouts are driven by store size, not by channel or region: Tier 3
stores are out of stock 15% of the time against 3% in Tier 1, because small stores reorder too late. Late
deliveries explain only about one stockout day in ten. The execution uplift the client described (+8% for a
display) is not visible in the data; we measure about 1%.

---

## 2. Business problem

### 2.1 Marvel CPG and the challenge

Marvel CPG is a fictional consumer-goods company that sells 23 cleaning SKUs in three categories
(Dishwashing, Laundry, Surface Cleaners). It reaches 221 accounts through three channels: Modern Trade
(100 stores), Traditional Trade (85 stores) and Distributors (36 wholesale accounts). Each store has a tier: Tier 1 is the largest and most important, Tier 3 the
smallest.

The client brief names three problems:

1. **Reactive out-of-stock management.** "Lost sales of 8–12% of potential revenue". Reps discover empty
   shelves during the visit.
2. **Unstructured negotiation.** "Reps grant discounts without validating the trade-off". There is no
   check of margin and guardrails before an offer is made.
3. **Inconsistent execution.** "Only 62% of stores comply with the planogram and the MSL".

It asks for four modules: a KPI dashboard, a 7-day out-of-stock prediction with store visit priorities,
a negotiation simulator, and a copilot that combines Text-to-SQL with retrieval-augmented generation (RAG).

### 2.2 The users and their day

| | Field sales rep | Regional manager |
| --- | --- | --- |
| Sees | Only their own stores (about 37 in the demo) | Every store in the region |
| Starts the day by asking | Which store do I visit first, and what do I check there? | Which stores and regions are slipping? Where is the risk? |
| Before a negotiation | What can I offer this account without approval? | Is this deal acceptable? |
| Today | Spreadsheets, messages, routine visit cycles, intuition | Delayed, aggregated reports |

The product requirements document describes the current and future workflows in detail
([product requirements](product/product-requirements-and-user-workflow.md)).

### 2.3 What we set out to answer, and how we defined success

The client fixed the most important rules in a meeting on 30 September 2026
([decision register](project-bottlenecks.md)):

- The stockout target is **any** out-of-stock day in the next 7 days, not only day 7.
- The model must reach **precision ≥ 0.75, recall ≥ 0.70 and ROC-AUC ≥ 0.80**, all at once.
- 30 June 2026 is "today". Models must use past data only.
- The copilot must answer at least 80% of a 20-question live test (10 data and 10 knowledge questions).
- The team may create demo rep territories, because the data has no rep-to-store assignment.
- Everything is delivered as **one integrated application**, not four demos.

Our own definition of success added one rule that shaped the whole build: **a number shown to a user must
be one they can check.** Every KPI shows its formula, every model output shows its status, every copilot
answer shows its SQL or its sources, and unknown data is shown as unknown, never as zero.

---

## 3. Data

### 3.1 The eight tables

The data is synthetic commercial data provided for the project. It covers 1 January 2025 to 30 June 2026.

| Table | One row is | Rows (V3) |
| --- | --- | --- |
| `dim_stores` | A store: channel, region, state, tier, city | 221 |
| `dim_products` | A SKU: category, brand, MSL flag, unit cost, list price, consumer price | 23 |
| `dim_guardrails` | Discount and margin rules for one channel × category | 9 |
| `dim_promotions` | A promotion: type, channel, category, dates, discount, minimum volume | 37 |
| `fact_sell_out` | A store-SKU-day: units sold, end-of-day stock, OOS flag, price paid, promotion, restock | 2,193,868 |
| `fact_sell_in` | An invoice line (store-SKU-week): units, gross and net sales, standard and extra discount | 277,059 |
| `fact_deliveries` | A restock order: order date, scheduled and actual delivery, units ordered and delivered | 142,641 |
| `fact_execution_audits` | One SKU checked during a store audit: planogram, shelf share, secondary display | 208,459 |

The data changed twice during the project: the original data (V1) at the end of September, a first
update (V2) on 10 October and a second update (V3) on 16 October. Section 3.2 explains how our missing-value
analysis led to those updates. V3 was not just the old data with new columns: of the 1.4 million
store-SKU-days present in both V1 and V3, only 14% had the same units sold. So we re-ran every check on V3
and did not reuse any earlier number without checking it again. Unless stated otherwise, this book uses V3.

### 3.2 From V1 to V3: how the missing-value analysis found the data problem

The stockout model could not reach the client's targets on the first two versions of the data. Each time,
the missing-value analysis showed why, we took the finding to the weekly client meeting, and the next data
update addressed it. The same analysis was repeated on every version: measure which store-days are missing
and whether the gaps follow a pattern, check whether the stock can be rebuilt across the gaps, test estimates
on deliberately hidden data, and then train the model with the same rules.

| | V1 (original, end of September) | V2 (first update, 10 October) | V3 (second update, 16 October) |
| --- | --- | --- | --- |
| Missing store-days | **30.3%**, exactly 67 stores missing every day | **8.1%**, exactly 18 stores every day | 8.1%, unchanged by design |
| Are the gaps random? | Yes: no pattern by channel, tier, region, weekday, sales level or prior stockout | Yes | Yes |
| Can the next restock be known in advance? | No: no delivery data, so restocks appear only as jumps in the stock | No: a delivery table was added, but it did not match the restocks (a restock within 7 days of a delivery 46% of the time, against 43% by chance), and "Early" deliveries were in fact a day late | **Yes:** every restock is linked to a delivery with the same store, SKU, units and date, and each order has an order date and a scheduled delivery date |
| Invoices | Each invoice tracked the *next* week's sales, which would leak the future into a model | Same | Each invoice describes the *previous* week: no leak |
| Best model (precision / recall / ROC-AUC) | 0.514 / 0.700 / 0.898 (March–May folds) | 0.638 / 0.684 / 0.926 (May) | **0.901 / 0.747 / 0.989 (May), 0.888 / 0.768 / 0.990 (June, held out)** |
| Targets met (0.75 / 0.70 / 0.80)? | No | No | **Yes** |

**V1: too many gaps, and no way to see a restock coming.** Almost a third of store-days were missing. We showed
that the gaps were random (coverage was 69.7% in every month, channel, tier and region, and a store was no more
likely to go silent after a stockout or a slow day), so averages over reported days were unbiased. That ruled
out the simplest rule, filling gaps with zero, and set the rule we kept to the end: a missing day is unknown.
We rebuilt the missing stock from the last report minus estimated sales and trained the first models. The best
reached a precision of only 0.514 at a recall of 0.70. The ROC-AUC (0.898) showed the model ranked risk well, so
the problem was at the decision point: most false alarms were store-SKUs that were about to be restocked. The data
had no record of deliveries, so no model could know a restock was coming. We raised both points with the
client: the share of missing days, and the missing delivery data.

**V2: deliveries arrived, but they did not explain the stock.** The first update cut the missing store-days to
8.1% and added a delivery table. Before using it, we ran a reconciliation test: does a delivery show up as a
jump in the store's stock? It did not. A stock increase followed a delivery within 7 days 46% of the time,
against 43% for a randomly shifted date, the "Early" label marked deliveries that arrived a day late, and 4.9%
of fill rates did not match the units. We therefore kept the deliveries out of the stock rebuild and tested four
ways of filling gaps on 160,000 deliberately hidden rows. The best model on V2 reached a precision of 0.638 and
a recall of 0.684 in May, still below target. The error analysis gave a precise diagnosis: **89% of false alarms
were store-SKUs that were restocked within the next 7 days, typically on day 2**, and the delivery data could
not show that restock. We took this evidence to the client: the deliveries do not reconcile with the stock, the
labels contradict the dates, and invoices look one week ahead.

**V3: the data we needed.** The second update came with a change list that answered these points one by one:
every restock in the sell-out data now points to the delivery that caused it, delivery labels agree with the
dates, invoices describe the past week, and deliveries record when they were ordered. We checked each item
against the data (EDA section 3.11). The reconciliation now passed exactly: on every reported day, stock =
previous stock − units sold + restock units, with zero error over 1.9 million transitions. The deliveries that
have no restock row all land on days the store did not report, which explains them rather than contradicting
them.

This changed two things:

1. **Better estimates for missing days.** Using the deliveries known on the missing days, the stock rebuild
   error fell from 14.4% (last value carried forward) to 2.2%, and the OOS state of hidden days was recovered
   with a precision of 0.975 (section 3.4).
2. **Known future supply as a model input.** Orders already placed, and their scheduled delivery dates, are
   known on the day of the prediction without using any future information. Adding them raised precision at a
   recall of 0.75 from 0.81 to 0.92 and cut false alarms by 62% (section 6.3). The final model met all three
   targets on both the May validation and the held-out June test.

The lesson we took from this: the model was not limited by the algorithm but by what the data could say about
replenishment. Measuring that gap precisely, and showing it to the client with evidence, is what got us data
that could meet the targets. The analysis for each version is in the repository:
[V1 notebook](../notebooks/modeling/missing_and_oos_pipeline.ipynb), the V2 notebooks (added in pull request #9
and later replaced by the V3 versions; they remain in the Git history), and the
[V3 missing-day notebook](../notebooks/v3/02_v3_missing_day_analysis.ipynb).

### 3.3 Data quality findings (V3)

We checked size and types, nulls, duplicates, keys, value ranges, arithmetic and date coverage
([EDA notebook](../notebooks/v3/01_v3_eda.ipynb), section 3). The V3 data is clean in the usual sense:
keys are unique, every foreign key resolves, and the money columns add up exactly (gross = units × list
price, net = gross × (1 − discount), discount = standard + extra). The findings that mattered were
structural:

| Finding | Why it mattered |
| --- | --- |
| **8.1% of store-days are missing.** Always a whole store-day, exactly 18 stores missing every day, and no pattern by channel, weekday or month. | Missing days cannot be read as zero sales or as "in stock". This became our most important data rule (3.4). |
| **Stock is frozen across missing days.** On reported days the stock equation holds exactly: today's stock = previous stock − units sold + restock units. Across a gap, the next stock picks up where the last one left off. | Deliveries that land on a missing day (8.3% of all deliveries, about 1.05M units) never reach the reported stock. |
| **Every restock links to a delivery** (V3 fix): same store, SKU, units and date, one to one. | For the first time we could use known future deliveries as model inputs, if they were ordered before the prediction date. |
| **Invoices describe the previous week.** Each Monday invoice equals the previous 7 days of sell-out × about 1.11. | No look-ahead leak in V3 (V1 invoices tracked the next week). Traditional Trade is invoiced every two weeks but each invoice covers only one week, which explains its −45% sell-in gap. |
| **Shelf share is normalised within Marvel's own SKUs.** It sums to 100% on every category visit. | The KPI cannot measure Marvel against competitors. We renamed it "shelf allocation" in the app. |
| **The execution uplift is not visible.** The V3 change note says a display adds 8% to sales; we measure 0.2–0.5%. | We do not claim the stated uplift anywhere without labelling it as the client's assumption. |

![Missing store-days heatmap: whole store-days are missing at random](../notebooks/v3/eda_figures_v3/03_missing_store_days_heatmap.png)

### 3.4 How we handle missing store-days

This rule runs through every module ([KPI and missing-day specification](solution-specifications/kpi-and-missing-store-day-handling.md)):

1. **A missing sell-out row means "not reported", never zero.**
2. **Observed values are never overwritten.** Estimates live in separate, labelled views that a page must
   ask for explicitly.
3. **Estimates are tested where the truth is known.** We hid 120,000 fully reported rows in blocks of 1–4
   days and rebuilt them with four methods
   ([missing-day notebook](../notebooks/v3/02_v3_missing_day_analysis.ipynb)). Rebuilding stock from the
   last report, estimated demand and the deliveries known on those days ("delivery reconciled") won
   clearly:

   | Method | Sales MAE (units) | Stock WAPE | OOS precision | OOS recall |
   | --- | --- | --- | --- | --- |
   | Delivery reconciled | 2.28 | 2.2% | 0.975 | 0.899 |
   | Promotion-adjusted depletion | 2.28 | 10.2% | 0.708 | 0.899 |
   | Sales depletion | 2.34 | 10.3% | 0.710 | 0.891 |
   | Last value carried forward | 5.89 | 14.4% | 0.753 | 0.712 |

4. **Model labels never use estimates.** A training example counts only if all 7 future days were
   reported.
5. **June 2026 is the model's test month.** From section 3.7 of the EDA on, every analysis uses
   1 January 2025 – 31 May 2026 only, so that June could not shape any modelling choice.

### 3.5 System architecture and the data platform

If four modules each read their own copy of the data, they would show four different numbers. So the system
separates **building** the data from **serving** it. Offline pipelines build one verified, versioned release.
The release is published to its own managed database, **PostgreSQL on Aiven**. The web app only reads that
database.

![System architecture: client data and authorized documents feed offline pipelines (DuckDB data platform, Module 2 ML pipeline, serving release build, knowledge-base build). The release is published to Aiven PostgreSQL, which the Dockerised Shiny app on Render reads with a read-only role and serves to regional managers and field sales reps; the copilot calls the OpenAI API](images/project-book/system-architecture.png)

The diagram reads from left to right in five layers, with delivery and operations underneath.

| Layer | What it contains | Why it is built this way |
| --- | --- | --- |
| **Sources** | The 8 V3 CSV files, stored as one archive (`data/marvel_v3_raw.zip`) and unpacked into `data/raw/`, and 12 authorized documents, each with an access level | The data has one fixed version, checked by the source contract; the unpacked files stay out of Git history |
| **Offline pipelines** | The DuckDB data platform (Bronze → Silver → Gold), the Module 2 ML pipeline and daily scoring, the serving release build and the knowledge-base build. An operator runs them in batch | Heavy work happens once, before anyone opens the app, so pages load quickly and every user sees the same numbers |
| **Data layer** | **Aiven PostgreSQL**, the shared source of truth for the deployed site. A local DuckDB file holds the same 18 views for development and demos | The data lives in its own database, separate from the app. The app can be redeployed, or the data republished, without touching the other |
| **Application** | One Docker container on Render running `integrated_app.py` (Shiny for Python): sign-in and store scope, the data runtime, the four modules, the copilot engine and the secrets | One app, one sign-in and one data connection for all four modules |
| **Clients and services** | Regional managers (all 221 stores) and field sales reps (about 37 stores each) in the browser over HTTPS. The OpenAI API answers copilot questions on the deployed site | Locally, Ollama replaces OpenAI, so no question or data leaves the machine |

**The data platform** ([data platform README](../data_platform/README.md)):

- **Bronze** keeps the files as delivered. **Silver** types and checks them. **Gold** builds the business
  tables (store-SKU-day, store-day, commercial periods, audits, invoices). Quality checks run at each step.
- A **source contract** (`v3.sources.3`) fixes every column. A file that does not match it stops the build.
- Unknown days stay apart from estimates, and features and 7-day labels follow one shared time plan
  (section 6.4).

**How a release reaches the app.** The serving release build combines the Gold views, Module 2's
predictions and visit ranking, and the store scopes into **18 read-only views**. It also writes a quality
report and content hashes. A command-line tool (`postgres_cli`) then publishes the release to Aiven:

1. **Load** the release into a new schema, `platform_release_<id>`. Each release is immutable, and at most
   three are kept: the active one, one to roll back to and a candidate.
2. **Validate** row counts and hashes against the quality report. A failed check stops the publication.
3. **Activate**: the stable views in `platform_serving` are switched to the new release in one
   transaction, so users never see half of a release.
4. **Roll back** if needed, by pointing the views back to the previous release. The history is kept in
   `platform_meta`.

**Security in the data layer.**

- **Two database roles.** The publisher role writes releases. The app's role can only read
  `platform_serving`, so even a bug in the app cannot change the data.
- **Store scope in the database.** `platform_access` holds each user's stores, and a user with no
  assignment sees nothing. The app's data runtime adds the store filter in the data layer, not in the
  page, so a rep's query only ever returns that rep's stores.
- **Encrypted connections.** The app connects over TLS with `sslmode=verify-full`, which checks Aiven's
  certificate.
- **Secrets stay out of Git.** The database URL, the API key and the CA certificate are Render environment
  variables and a secret file.
- **One release per process.** A running app pins one release, so every page and every copilot answer in a
  session uses the same numbers.

**Delivery and operations.** Every change reaches `main` by pull request with a teammate's review. Render
builds the Docker image from `main`, and dependencies are locked in `uv.lock`. Tests run at three levels:
unit tests, PostgreSQL integration tests on a disposable server, and browser acceptance tests. Model quality
is watched on the ML Operations page (section 6.8).

---

## 4. Exploratory analysis: key insights

All figures in this section use 1 January 2025 – 31 May 2026. The full analysis, with every chart, is in
the [EDA notebook](../notebooks/v3/01_v3_eda.ipynb).

### 4.1 Stockouts follow store size, not channel or region

The overall OOS rate is 7.8% of store-SKU-days. Tier 1 stores are out of stock 2.9% of the time, Tier 2
7.2% and Tier 3 **15.1%**, and within a tier the three channels are close. Across states, the OOS rate
correlates 0.82 with the share of Tier 3 stores, so a map mostly shows the tier mix again. Category and SKU
matter little (6.0–8.9% by SKU).

![OOS rate by tier, channel and category](../notebooks/v3/eda_figures_v3/08_oos_by_dimension.png)

A stockout lasts a median of 4 days (6 in Tier 3). The lost demand is 4.8% of potential sales overall but
**13.8% in Tier 3**. The brief's "8–12% lost sales" describes the small stores well, not Marvel as a whole.

### 4.2 Small stores order too late

When a Tier 3 store places an order, the shelf holds a median of only 4.1 days of sales, and 31% of its
orders are placed when the shelf is already empty. Add a 2–7 day lead time and **48% of Tier 3 restocks
arrive after the shelf is empty** (Tier 1: 8%).

![Restock cycles and cover at order time by tier](../notebooks/v3/eda_figures_v3/08_replenishment.png)

Late deliveries are not the main cause: only 9.9% of stockout days fall between a late delivery's scheduled
and actual date, and within each tier × channel, lateness and OOS are not correlated. **The stockout problem
is mostly reorder timing in small stores.** This is why Module 2 uses stock cover and pending orders as its
main inputs, and why its visit list favours stores where a timely order still helps.

### 4.3 Sales: tier, season and weekends

- The median Tier 1 store sells about 6× more per SKU per day than a Tier 3 store.
- There is no 80/20: it takes 117 of 221 stores (53%) to make 80% of sales value, so a visit plan cannot
  focus only on the biggest stores.
- Surface Cleaners peak in March–April, Laundry in January and September, Dishwashing is steady. Most of
  the seasonality remains on non-promotion days, so it is real seasonality, not only promotion lift.
- Weekends sell about 22% more than weekdays.

![Monthly seasonality by category, all days and non-promotion days](../notebooks/v3/eda_figures_v3/06_seasonality.png)

### 4.4 The KPI baselines

Using the client's official definitions, over January 2025 – May 2026:

| | OOS rate | MSL compliance | Sell-in vs sell-out gap | Shelf share | Planogram compliance |
| --- | --- | --- | --- | --- | --- |
| Modern Trade | 6.7% | 45.1% | +11.4% | 14.5% | 88.5% |
| Traditional Trade | 8.9% | 34.4% | −44.9% | 15.1% | 75.6% |
| Distributor | 8.3% | 37.6% | +11.3% | 14.2% | 80.7% |
| All accounts | 7.8% | 39.7% | −2.1% | 14.6% | 83.0% |

Two lessons for the dashboard. First, the overall sell-in gap (−2.1%) hides two opposite stories (+11% and
−45%), so it must never be shown as one total. Second, MSL compliance is strict: a store passes a day only
if every must-stock SKU has stock. **Tier 3 stores pass on only 8–12% of days**, against 64–69% in Tier 1.

![MSL and planogram compliance by tier and channel](../notebooks/v3/eda_figures_v3/07_compliance_tier_channel.png)

We could not reproduce the brief's "62% compliance" with any definition we tried (planogram compliance is
83.0%, MSL compliance 39.7%).

### 4.5 Discounts and guardrails

- The **standard** discount is fixed per channel × category (Traditional Trade 2.3–3.2%, Modern Trade
  8.3–9.6%, Distributors 10.8–11.4%). The **extra** discount is the negotiated part.
- The extra discount follows the account, not the order: bigger accounts get more, but within the same
  store-SKU a bigger order does not get a bigger discount (correlation 0.01).
- 17.3% of invoice lines have an extra discount above the cap, but only 3.0% carry the
  `guardrail_violation` flag. We could not derive the flag's rule from the data.
- The minimum-margin rule never triggers in the data: the lowest invoice margin is 37.1%, above every
  minimum (19–29%).

![Discounts against the guardrails](../notebooks/v3/eda_figures_v3/08_guardrails.png)

### 4.6 Promotions and price elasticity

On promotion days a store-SKU sells 12.9% more than on normal days in the same month, at an average
discount of 11%. That implies a price elasticity of about **−1.0 to −1.3**. The everyday ±3% price
variation produces no measurable response. Promotion days also have higher OOS in every channel, because
demand rises while the restock rhythm stays the same.

![Promotion lift and implied elasticity by promotion type](../notebooks/v3/eda_figures_v3/08_promo_lift_elasticity.png)

### 4.7 Execution barely moves sales in this data

The V3 change note says a secondary display adds 8% to daily sales, planogram compliance 5%, and 3% per 10
points of shelf share. We linked audits to daily sales in three ways (latest audit before the day, nearest
audit, audits of the same month) and measured **0.2–0.5% for a display, 0.5–1.2% for planogram compliance
and 0.1–0.5% per 10 points of shelf share**.

![Execution against sales](../notebooks/v3/eda_figures_v3/08_execution_vs_sales.png)

We raised this with the client as an open question. In the meantime the simulator lets the user switch
between the client's stated uplift and the measured one, and the business-impact estimate uses the stated
uplift only in its optimistic scenario.

---

## 5. Module 1: Business Performance

**The problem it solves.** The brief asks for five execution KPIs: MSL compliance, OOS rate, the sell-in vs
sell-out gap, shelf share and planogram compliance. The client's data came as eight separate files, with
no shared view of these KPIs, and with missing days that change the answer depending on how they are
counted. Module 1 is the shared scorecard. Each KPI is defined once and computed the same way for every
store, so a manager can compare stores, regions, channels and periods, and a rep can see where their own
stores fall behind.

**Who uses it, and how.**

- **A regional manager** starts at the Overview to see whether the five KPIs got better or worse than the
  previous period. They then go to "Needs attention" in the store ranking, open a weak store's card to see
  which measure is low, and use Geography & flow to see whether the problem is one store or a whole region.
- **A field sales rep** uses the same pages, limited to their own stores. Before a visit, they open the
  store card to see which measures are slipping and which products to check. They use the Out-of-stock
  page to find which must-stock products are at zero now.

The module has six pages, listed in the sidebar: Overview, Geography & flow, Store cards, Out-of-stock,
Shelf execution and Trade terms.

### 5.1 Controls shared by every page

- **One row of filters** stays in view as the page scrolls:
  - **Date range**: presets or a custom range, always whole Monday-to-Sunday weeks.
  - **Channel** and **Region**: no box ticked means all.
  - **MSL products**: all, MSL only or non-MSL only.
  - **Product SKU**: search, select all or clear.

  A short summary of the active filters sits at the end of the row. Every number and chart on every page
  follows these filters.
- **Data view switch.** The page opens on **Reported data only**. The **Estimated data view** uses observed
  values first, fills short reporting gaps with the data platform's labelled estimates, and leaves the rest
  Unknown. It affects MSL compliance, OOS rate and the gap. Audits are never estimated.
- **A "?" on every chart** explains how to read it and what data it rests on.
- **Scope.** A rep sees only their own stores everywhere: about 37 in the demo, against 221 for the manager.

### 5.2 Overview: the five KPIs and the store ranking

![Business Performance overview: five KPI cards, the selected KPI's trend, and the store ranking](images/business-performance.png)

**The KPI cards.** Each card shows the value for the chosen dates and its change against the previous
period of the same length. Green means better and red means worse; the arrow only shows whether the number
went up or down.

| KPI | What it measures | Formula | How to read it |
| --- | --- | --- | --- |
| MSL compliance | Whether every must-stock product had stock in the store that day | 100 × compliant store-days ÷ assessable store-days | Higher is better. A store-day with a product of unknown stock is Unknown, not a failure, and counts neither way |
| Reported OOS rate | How often a product had zero stock | 100 × zero-stock store-SKU-days ÷ store-SKU-days with known stock | Lower is better. Unknown days are left out of the denominator and shown as coverage, never treated as in stock |
| Sell-in vs sell-out gap | Whether units invoiced to the channel match units bought by consumers | 100 × (sell-in − sell-out units) ÷ sell-out units, over complete biweekly periods | A gap that stays positive suggests stock building up in the channel. One that stays negative suggests replenishment is falling behind demand |
| Audited SKU shelf allocation | The selected products' share of Marvel's own shelf space in audited visits | Average, over audited category visits, of the selected SKUs' allocation | About 100% with all products selected, so it is useful for a product group. It is not a share against competitors, whose space is not in the data |
| Planogram compliance | Whether audited products were placed as the planogram specifies | 100 × compliant audited SKU rows ÷ audited SKU rows | Higher is better. A day without an audit is not counted as non-compliance |

Selecting a card opens, below the cards, **that KPI's trend**: one line per week or biweekly period for the
stores, products and dates in the filters. A collapsed panel underneath explains what the KPI measures, how
to use it, its formula, a worked example and its limits. **"Show team reference"** draws the team's
reference line: MSL ≥ 90%, OOS ≤ 5%, gap within ±5% and planogram ≥ 80%. The client has not set targets, so
it is drawn as a dotted line only, and nothing is coloured by it.

**The store ranking.** Each store gets a score from 0 to 100:

- For each KPI, the score uses the store's percentile among the stores in view. 100 is the best in view;
  for OOS, lower is better, and for the gap, closer to 0 is better.
- The five percentiles are averaged with equal 20% weights. This weighting is the team's, not the
  client's.
- A store needs at least three of the five measures to get a score.

"Best performing" and "Needs attention" list the ten highest and ten lowest scores. **Move** is the change
in rank since the previous period of the same length. The five KPI values sit next to the score, so the user
can see what drives it. Selecting a row opens that store's card.

### 5.3 Geography & flow

![Geography & flow: state map with city bubbles, and sell-in vs sell-out by biweekly period](images/project-book/m1-geography-flow.png)

**Regional and store map.**

- Each state is shaded by the measure chosen above the map: OOS rate, MSL compliance or invoiced net
  sales. The colour bar gives the scale.
- **Bubbles are cities** with stores in the user's scope. A bigger bubble means more stores. A **red
  bubble** means at least one store there had a must-stock product at zero on the latest day.
- Hover over a state or bubble to see its figures. Select a bubble, or choose a city from the list, to see
  its stores and open their cards.
- The state ranking under the map gives the exact values.

Bubbles sit on public U.S. Census city points, so they are city-level positions, not store addresses. A
manager uses the map to see whether stockouts or weak compliance cluster in a region, then drills down to
the city and the store.

**Sell-in vs sell-out.**

- The top panel shows invoiced units (sell-in) and consumer units (sell-out) for each complete biweekly
  period.
- The bottom panel shows the gap, sell-in minus sell-out, above or below zero. A missing point is a period
  without comparable flows, never zero.
- The table under the chart shows where the gap is, by channel, region, store or product, and how many
  periods in a row it has kept the same sign.

One period can reflect delivery timing. The table helps separate that from a **persistent** gap, which is
worth acting on. A gap that stays positive is worth checking for stock building up in the channel. One that
stays negative is worth checking against the replenishment plan.

### 5.4 Store cards

![Store card: score and rank, scorecard with 13-week trends, peer comparison and radar](images/store-card.png)

The store card brings everything about one store onto one page:

- **Score and rank** among the stores in view, with the move since the previous period.
- **Scorecard**: each of the five measures for the chosen dates, a line over the last 13 weeks, the change
  against the previous period, and whether it is improving or worsening. This compares the later half of
  the 13 weeks with the earlier half; a change under 1 point counts as stable.
- **"Better than X of N similar stores"**: a comparison with stores of the same channel and tier in the
  user's scope. It is shown only when at least four such stores exist.
- **Radar**: each measure as a percentile among the stores in view. "Compare with" overlays up to four
  other stores, which shows at a glance where this store is weaker than its neighbours.
- **Products to check**: the store's products at zero, not reported, or carrying only an estimate on the
  latest day, with MSL products marked.
- For managers, **the store's field rep**. The name opens a small card for the rep; a message button is
  reserved for a later version.

A rep opens the card before a visit to decide what to raise with the store. A manager uses it in a review
with the rep.

### 5.5 Out-of-stock

![Out-of-stock page: stock status heatmap, lost sales estimate trend, and how long stockouts last](images/project-book/m1-out-of-stock.png)

**Stock status by store and product (heatmap).**

- Rows are stores and columns are products. Each cell shows the stock status on the latest day in the date
  range, with the units on hand.
- **Red** is zero stock, **blue** is in stock and **grey** is Unknown (not reported that day, which is not
  the same as zero).
- In the Estimated data view, lighter cells marked "~" carry an estimate.
- Managers see the 25 stores with the most zero-stock products, and the title says how many stores there
  are in total.
- When MSL products are in the filter, only those are shown.

The heatmap answers "which product is missing in which store right now", which is the rep's checklist for
the day.

**Lost sales estimate trend (heuristic).**

- Each band is the estimated value of sales lost to stockouts per week, stacked by region or by category.
- A rising band means stockouts are costing more, and comparing bands shows where.
- The estimate is days at zero stock × the product's usual daily sales in that store × list price. Days
  without a usual-sales baseline are left out. Promotions, weekdays and substitution are not modelled.

This is a rough figure for setting priorities, not measured lost revenue.

**How long stockouts last.**

- Each box shows how many days in a row products stayed at zero, by channel or by tier.
- The line in the box is the typical length (the median). The box covers the middle half of stockouts.
  Dots are unusually long stockouts.
- An Unknown day ends a stockout, so lengths are what was observed.

Short stockouts point to timing. Long ones point to a replenishment problem that a store visit alone will
not fix.

### 5.6 Shelf execution

![Planogram and MSL availability by brand](images/project-book/m1-shelf-execution.png)

**Planogram and MSL availability by brand** shows two bars per brand:

- planogram compliance of the audited product rows;
- availability of must-stock products over product-days with known stock.

The two bars have different denominators, so compare each measure across brands, not the two bars with each
other. Hover over a bar to see how many rows it rests on. A missing bar means no data, not zero. No
client-approved target exists, so no pass line is drawn. A manager uses the chart to see which brands need
attention on the shelf, then goes to the store cards to find where.

### 5.7 Trade terms

![Trade terms: discount vs margin by store and category, and trade-off commitment evidence](images/project-book/m1-trade-terms.png)

**Discount vs margin.**

- Each dot is one store and category. Further right means a deeper trade discount (weighted by invoice
  value, including the standard discount). Higher means a better margin, at static product cost.
- **Red dots** are above the standard discount plus the maximum additional discount from the guardrail
  table. That is the range that needs manager approval, and the dashed line marks it when one applies.
- Dots far to the right and low give away the most margin. To test a better deal for such a store, the
  user goes to the Negotiation Simulator (section 7).

**Trade-off commitment evidence.**

- The bars group stores by the execution commitment their trade terms require.
- Each pair of bars shows how often audits found the planogram met and a secondary display in place.

Low bars are a lead to check with the store, not proof that a commitment was broken. No approved rule yet
turns these shares into "met" or "breached".

### 5.8 Design decisions that came from the EDA

| EDA finding | Decision |
| --- | --- |
| Missing days are unknown | The page starts on **reported data only**. An "Estimated data view" switch uses the platform's labelled estimates. |
| The total sell-in gap hides +11% and −45% | The gap is shown by channel and by period, never only as a total. |
| Invoices fall on Mondays and Traditional Trade is invoiced every two weeks | Dates are chosen in whole Monday-to-Sunday weeks, and the gap is compared on complete biweekly periods. |
| Shelf share is a split among Marvel's own SKUs | The card is named "shelf allocation" and says that competitor space is not in the data. |
| Reference targets are the team's, not the client's | Nothing is coloured red or green by an unapproved target; the team reference line appears only on request. |


---

## 6. Module 2: Stockout Risk Prediction

**The problem it solves.** Module 1 shows stockouts that have already happened. By the time a rep sees an
empty shelf, the sale is lost. With 221 stores and 4,375 store-SKU pairs, no rep can check everything every
week. Module 2 predicts which store-SKUs are likely to run out in the next 7 days. It turns the predictions
into a ranked visit plan with named products and actions, so reps go first where most sales are at risk.

**Who uses it, and how.**

- **A field sales rep** opens the Overview in the morning. Today's focus says how many of their stores need
  urgent action. The visit plan lists the stores in the order to visit. For each store, the store page says
  what to check and why. After the visit, the rep can ask the copilot about the store.
- **A regional manager** sees the same pages for all 221 stores. They use the filters (channel, region, tier,
  urgency) to see which part of the territory is most at risk, export the visit list, and use Analytics to
  find the products that are out of stock in many stores. That points to a supply problem rather than a
  store problem.

Section 6.1 describes the pages. Sections 6.2–6.8 describe the model behind them.

### 6.1 Using the module: pages and charts

The module has three pages in the sidebar (Overview, Store ranking and Analytics) and a page for each
store. A row of filters (Channel, Region, Tier, Urgency) and a store search apply to all of them. Every
score is relative to the user's own stores. Raleigh SuperCenter, for example, is rank 3 of 221 for the
manager and rank 1 of 37 for its rep.

**Overview.**

![Stockout Risk overview for the manager: six key figures, Today's focus, SKUs most out of stock now, Ask the Copilot and the highest-priority stores](images/stockout-risk.png)

- **Six key figures:**
  - **Stores needing action**: urgent or high, out of all stores in view.
  - **Act urgently**: stores with a must-stock product out of stock now.
  - **Prevent stockouts**: stores with products in stock now but with an alert for the next 7 days.
  - **Verify data**: stores with missing inventory, MSL status or model score.
  - **Est. Marvel sales at risk**: the 7-day scenario in USD, shown as "≥" a lower bound when some stores'
    inputs are incomplete.
  - **Current MSL gaps**: must-stock SKUs out of stock now.
- **Today's focus** turns the first three figures into three to-do lists: check shelf and backroom, confirm
  replenishment, verify data. Each opens the matching store list.
- **SKUs most out of stock now**: a bar per SKU, the number of stores reporting it at zero today. The note
  under it gives how many reports were missing, because a missing report is unknown, not in stock.
  "Analyze" opens the Analytics page.
- **Ask the Copilot**: three one-click questions; each opens the copilot and asks it.
- **Highest-priority stores**: the top 10 by priority score, in the order to visit, with sales at risk,
  urgency, the risk category and what to do. Selecting a store opens its page.

**Store ranking.**

![Store ranking: four views, sortable columns and Export visit list](images/project-book/m2-store-ranking.png)

- **Four views:**
  - **All priorities.**
  - **Current MSL gaps**: stores with a must-stock product out now.
  - **Prevent stockouts**: in stock now, at risk in the next 7 days.
  - **Verify data**: stores whose inputs are too incomplete to judge.
- **Columns:**
  - The overall rank and the store.
  - The **priority score** (0–100).
  - **Sales at risk** in USD.
  - **Shelf risk** and **MSL risk** (0–100).
  - **Urgency**: Urgent, High or Monitor.
  - **Risk category**, which keeps three things apart: what is out of stock now, what is predicted to run
    out, and shelf problems.

  Any column can sort the list; the overall rank stays fixed. A dash means unavailable, not zero.
- **Export visit list** downloads the filtered list for route planning.
- "How the overall rank works" explains the score. "Supporting distribution" shows each store's
  highest SKU stockout risk, for users who want to see the model output behind the ranking.

**Analytics.**

![Out-of-stock analytics: top 10 SKUs out of stock and the MSL share of stockouts](images/project-book/m2-analytics.png)

- **Measure**: "Out of stock now" (the latest report) or "Past 28 days". **MSL**: All, MSL, Non-MSL or
  Unknown.
- **Top 10 SKUs out of stock**: how many stores report each SKU at zero. Selecting a bar lists those
  stores. A SKU out in many stores at once usually means a supply or distribution problem, which a store
  visit will not fix.
- **MSL share**: the split of all out-of-stock reports between must-stock and other products. In the demo,
  81% of current stockouts are must-stock products, the products that matter most.
- **Out-of-stock observations by day**: the daily count of out-of-stock reports, shown with the number of
  reports received. A drop in stockouts caused only by fewer reports is then not mistaken for an
  improvement.
- **Stores affected by SKU**: choose a SKU to list the stores in scope that reported it out of stock.

**Store page.**

![Store page for Raleigh SuperCenter (rep view): key figures, recommended actions, why the store ranks first, and the SKU table](images/project-book/m2-store-page.png)

- **Header**: rank, score and urgency, the data date and the forecast window (1–7 July 2026).
- **Four figures**:
  - estimated sales at risk;
  - current MSL gaps;
  - **future OOS alerts** (in stock now, predicted to run out);
  - **estimate confidence**: how many of the store's SKUs had enough data for the estimate.
- **Recommended actions** name the SKUs and the step. For Raleigh:
  - check shelf and backroom for three MSL SKUs that are out;
  - check replenishment for one non-MSL SKU;
  - confirm the next delivery for one SKU predicted to run out;
  - fix planogram issues found at the last audit.

  These are rule-based suggestions, not proof of cause.
- **Why this store ranks N**: the three parts of the score, with their weights: sales at risk 80%, shelf
  risk 10%, MSL risk 10%. A missing part is left out and the other weights are rescaled.
- **"Ask Copilot about this store"** opens the copilot with the store already in the question.
- **Five tabs**:
  - **SKUs**: every product, with its status reported now and, for the next 7 days, the stockout risk, an
    alert flag, units short and sales at risk. It can be filtered to MSL, out of stock now, model alerts or
    not estimated.
  - **Inventory trend**: up to 5 SKUs. The solid line is reported stock, markers are days reported out of
    stock, and the dashed line is the 7-day scenario of units left. That line is a what-if built from recent
    sales, not a forecast.
  - **Out-of-stock SKUs**.
  - **Shelf execution**: the latest audit.
  - **Estimate quality**: which inputs were missing.

### 6.2 Problem definition

At the end of day *t*, for every active store-SKU (4,375 pairs), predict whether it will be out of stock on
**any** day from *t+1* to *t+7*.

- **Positive:** all 7 future days are reported and at least one is OOS.
- **Negative:** all 7 future days are reported and none is OOS.
- **Excluded:** anything else. A window with a missing day is never labelled 0, because we do not know.

This last rule means only about 54% of candidate rows have a complete label, which we report with every
metric.

### 6.3 Features

The model uses 47 inputs, all computed from data known at the end of day *t*:

| Family | Examples |
| --- | --- |
| Current stock | observed inventory, days of cover at recent sales, days since the last stock report, OOS today |
| Demand | units sold over 7 and 28 days, in-stock sales velocity, sales acceleration |
| Stock history | OOS days in the last 7 and 28 days, inventory change over 7 days |
| Replenishment | receipts in the last 7 and 28 days, days since the last receipt, **pending orders, units scheduled in the next 7 days, overdue orders, days until the next scheduled receipt** |
| Promotions and price | promotions overlapping the window, current promotion discount, observed consumer price |
| Execution | latest planogram, shelf share and display, days since the last audit |
| Segment and data status | channel, tier, region, category, MSL flag, whether inventory, sales and replenishment were observed or missing |

**Leakage rules.** Future actual deliveries and future restocks are never inputs. Only orders already placed
by day *t*, with their scheduled dates, count as known future supply. Missing-day stock is rebuilt only from
information available at *t*.

The replenishment family was the key addition. In a controlled March–April experiment with the same folds
and the same recall (0.75), adding it raised **precision from 0.81 to 0.92** and cut false alarms from 3,080
to 1,160 ([model development notebook](../notebooks/v3/04_v3_oos_model_development.ipynb)).

The two strongest features of the final model are days of cover (58% of total importance) and observed
inventory (21%).

### 6.4 Validation design

The dates come from one shared time plan, so the data platform and the model use exactly the same
windows:

| Window | Dates (for "today" = 30 June 2026) | Used for |
| --- | --- | --- |
| Development folds | up to 24 April 2026 | Training, tuning, calibration and thresholds |
| Iterative validation | 2–24 May 2026 (outcomes to 31 May) | One evaluation of the frozen model |
| Held-out test | 1–23 June 2026 (outcomes to 30 June) | One final test of the frozen model |
| Scoring | 30 June → 1–7 July 2026 | The predictions shown in the app |

The order is fixed in code: benchmark, freeze one model, validate once, test once on the held-out month, then score.
Nothing is tuned after the model is frozen.

June was held out from model development: it was not used for training, tuning, calibration or choosing
thresholds, and the frozen model was evaluated on it once.

### 6.5 Model selection

We compared three main algorithms, each tuned with Optuna (up to 20 trials, fixed seed 650), and a logistic
regression baseline. Each candidate was trained on the first development fold, calibrated, given
thresholds there (recall ≥ 0.75, then the best precision), and evaluated on the second fold. The rule was
fixed in advance: **the highest precision on the second fold, among candidates with recall ≥ 0.70 and
ROC-AUC ≥ 0.80.**

| Algorithm | Precision | Recall | ROC-AUC |
| --- | --- | --- | --- |
| **LightGBM (selected)** | **0.901** | **0.738** | **0.986** |
| XGBoost | 0.900 | 0.736 | 0.986 |
| Random forest | 0.874 | 0.774 | 0.986 |
| Logistic regression | 0.823 | 0.748 | 0.976 |

LightGBM and XGBoost are almost tied; LightGBM won by the pre-set rule. All four pass the targets, which
tells us the features carry most of the signal. Probabilities are calibrated with a sigmoid on the raw
score, and alert thresholds are set per channel × tier segment where a segment has enough data (at least
200 rows and 20 of each class), with a global threshold otherwise.

### 6.6 Results

| | Rows with complete labels | Positives | Precision | Recall | ROC-AUC | Average precision |
| --- | --- | --- | --- | --- | --- | --- |
| Iterative validation (May) | 54,201 | 5,657 | 0.901 | 0.747 | 0.989 | 0.929 |
| Held-out test (June) | 54,099 | 5,426 | **0.888** | **0.768** | **0.990** | 0.930 |
| Brief's target | | | ≥ 0.75 | ≥ 0.70 | ≥ 0.80 | |

Both windows pass all three targets at once. May and June differ slightly because they are different
months with different stockouts and promotions; precision fell 1.3 points and recall rose 2.1 points,
which is the normal trade-off at a fixed threshold.

**Why ROC-AUC is so much higher than precision and recall.** ROC-AUC measures how well the model *ranks*
risky store-SKUs above safe ones across all thresholds. About 90% of rows are negatives, many of them
obviously safe (plenty of stock, no recent stockouts), so ranking is easy for most rows and AUC is close to 1.
Precision and recall are measured at one threshold, on the hard cases near it. We chose that threshold to
keep recall above the target and then maximise precision, because a false alarm costs a rep a visit.

**Where the model is weaker.** Recall depends a lot on the store-SKU's current state:

| Current state | Recall |
| --- | --- |
| Out of stock today | about 93% |
| In stock today | 62–65% |
| Stock unknown today | about 49% |

The hardest and most useful cases are SKUs that are in stock today and will run out later in the week. The
model finds about two thirds of them. This is below the overall target, and we show it in the model-health
page rather than hide it behind the overall number.

### 6.7 From probability to action

A probability per SKU is not what a rep needs. The app turns the predictions into a visit plan:

- **Sales at risk** per store: a 7-day scenario. Demand at the recent in-stock rate is covered first by
  reported stock, then by already-scheduled deliveries; the uncovered units are valued at the store's
  recent net price. Missing inputs leave the value unestimated, shown as "≥" a lower bound, never zero.
- **Priority score**: 80% sales-at-risk position among the stores the user can see, 10% shelf risk
  (non-compliant SKUs at the latest audit), 10% MSL risk. The weights are a team proposal awaiting
  business approval.
- **What to do**: each store gets an urgency (act urgently, prevent stockouts, verify data) and named SKUs
  to check.

On the demo data for 1–7 July 2026: 419 of 4,375 store-SKUs are alerts; for the manager, 161 of 221 stores
need action with at least $40,185 of sales at risk; for one rep, 28 of 37 stores need action, and the first
visit on the plan is a Tier 2 Modern Trade store with three must-stock SKUs already out of stock.

### 6.8 Monitoring

Model quality is kept off the daily business pages and shown on a separate, read-only **ML Operations**
page with two parts:

- **Model health**: the validation and held-out test results, segment results, calibration and the algorithm
  comparison.
- **Monitoring**: predictions wait 7 days for their outcomes ("pending") before performance can be
  measured. Input drift compares today's inputs with the training data (population stability index;
  warning ≥ 0.20, severe ≥ 0.30). A trigger writes a **challenger request** to retrain under a newly
  approved scope; the champion is never replaced automatically.

![ML Operations, monitoring view: prediction status, input drift by feature (population stability index against training, with the 0.20 warning line) and the challenger request](images/project-book/m2-monitoring.png)

**How to read the monitoring view.** The summary at the top gives:

- the model;
- how many predictions were issued, and how many have matured with complete outcomes;
- the performance status;
- the drift level;
- whether retraining has been requested.

The bar chart ranks the inputs that moved most since training. Each bar is the population stability index of
one feature, and the dotted line marks the 0.20 warning level. A bar past the line means that feature now
looks different from the training data. Once outcomes mature, a performance trend appears in place of the
"Pending outcomes" box.

On the current release, all 4,375 predictions are pending (their outcomes fall after the end of the data),
and drift is flagged as severe, mainly on `pending_order_count`. We have not confirmed the cause. A likely
explanation is that 30 June is the last day of the data, so orders that would normally appear later are
not in it, but this needs checking before any retraining.

---

## 7. Module 3: Negotiation Simulator

**The problem it solves.** Discounts are agreed at the store, in the middle of a conversation. The rules
existed as a guardrail table, but a rep could not easily check in the moment whether an offer breaks the
minimum margin, needs a commitment from the store, or needs a manager. A rep also could not see how much
extra volume an extra discount must bring in to pay for itself. The second question in the brief (Scenario
B) comes from the other side: if Marvel raises a list price, what happens to volume, revenue and gross
profit? Module 3 answers both before anyone commits to a number.

**Who uses it, and how.**

- **A field sales rep** prepares a negotiation by entering two or three possible offers for one store and
  product. They see which ones they can agree on the spot, which need a commitment from the store, and which
  need a manager. They walk in knowing their limits.
- **A regional manager** uses the same page to review a deal a rep escalates. They use Price change to see
  how a planned increase would play out in their stores.

The module has two pages: **Deal simulator** and **Price change**.

### 7.1 The guardrail rules

The client confirmed the rules on 23 November 2026. They are the same for every channel, distributors
included:

- A rep may give the **standard discount** (fixed per channel × category) without any condition.
- An **additional discount** up to the maximum needs the store's **execution commitment** (for example
  "100% MSL compliance + planogram adherence" or "+10% shelf share or 1 secondary display").
- Anything above the maximum needs **manager approval**.
- The **gross margin** must stay at or above the minimum in every case.

Net price = list price × (1 − total discount). Gross margin = (net price − unit cost) ÷ net price.

### 7.2 Deal simulator

![Deal simulator: a Distributor account and Dish Rinse Aid, the account's context and guardrail, three proposals with their checks and verdicts](images/negotiation-simulator.png)

**How to use it.**

1. In the filter row, choose the **account (store)**, the **product** and the **order quantity**.
2. Read the **context** before proposing anything:
   - the list price, unit cost and margin at list price;
   - the standard discount;
   - the store's recent invoiced discount;
   - stock, sell-out over the last 28 days and the last audit.

   The red **guardrail box** states this channel and category's rules in plain words: the standard
   discount, the maximum additional discount and the commitment it needs, the level that needs a manager,
   and the minimum margin.
3. For each of the three **scenarios**, enter an **additional discount above the standard** (in points) and
   the **execution commitment offered**.

**How to read a scenario card.**

- **Verdict** (top right): one of five.
  - **Approved**: the standard discount only.
  - **Approved with conditions**: within the maximum, with a commitment.
  - **Manager review**: above the maximum.
  - **Rejected**: below the minimum margin.
  - **Cannot assess**: a price, cost or rule is missing.
- **Figures**: the total discount, net price and gross margin. For the order quantity, they also give
  revenue, the money given away as discount, and gross profit.
- **Checks**: one line each, marked pass, fail or not assessed. The additional discount is checked against
  the maximum, the margin against the minimum, and the commitment against what is needed.
- **Volume needed**: how much more volume the deal needs to keep the gross profit of the standard discount,
  and whether the commitment's assumed uplift covers it. In the screenshot, Scenario B gives 2.5 more points
  for +15 points of shelf share. It is approved with conditions, but it needs +6.2% volume, and the shelf
  commitment is assumed to add only +4.5%, so it does not pay for itself on its own.

**Margin by scenario** (the chart under the cards) shows one bar per scenario: the gross margin left after
its total discount. The dashed line is the minimum margin, so a bar below it fails. The label on each bar is
its verdict. It shows at a glance how much room is left above the minimum.

**Assumptions and rules** (collapsed at the bottom) holds the full rules and one switch: the **execution
uplift** assumed for a commitment. Choose either the client's V3 data note (display +8%, planogram +5%, +3%
per 10 points of shelf share) or what we measured in the data, about 0% (section 4.7). Switching it shows
how much each deal depends on that assumption.

A worked example from the demo (a Modern Trade store, Dish Soap Antibacterial 28oz; standard discount
8.71%, maximum additional 5.85 points, minimum margin 22.15%):

| Proposal | Additional discount | Commitment | Verdict |
| --- | --- | --- | --- |
| A | none | none | Approved |
| B | +2.5 points | 100% MSL + planogram | Approved with conditions |
| C | +6 points | 100% MSL + planogram | Manager review (above the 5.85 maximum) |

### 7.3 Price change

![Price change for the Dishwashing category in a rep's 37 stores: a 5% list-price increase, fully passed on](images/project-book/m3-price-change.png)

**How to use it.**

1. Choose whether the increase applies to **a category** or **one product**, then choose which.
2. Set the **list-price increase** (0–15%) and how much of it is **passed on to the shelf price** (0–100%).
   A store that absorbs part of the increase softens its effect on consumers.
3. Choose the **price elasticity**: **estimated from your stores**, or **custom** to test a value of your
   own.

**How to read the results.**

- **Four cards** give the change in **volume**, **revenue** and **gross profit**, each with the before and
  after figures for the last 13 weeks, plus the **elasticity used**. In the screenshot, a 5% increase on
  Dishwashing, fully passed on, with an estimated elasticity of −0.77, gives volume −3.7%, revenue +1.1% and
  gross profit +6.6%.
- **Warnings** appear in yellow. Here the increase is larger than any lasting price rise seen in the data
  (shelf prices were at most 3.1% above the reference price), so the result is an extrapolation.
- **Response to the price increase** (the chart) shows how revenue (blue) and gross profit (green) change for
  every increase from 0% to 15%. The dot marks the chosen increase. The shaded band is the range the
  elasticity could plausibly take (about 95%). Where a line crosses zero, a larger increase stops paying
  off. A wide band means the estimate is uncertain.

**How it is calculated.**

- **Elasticity** is estimated on the user's own stores: a regression of log units on log shelf price within
  store × product × month, over in-stock days of the last 13 weeks, with an approximate interval. A
  positive estimate (no measurable response) is treated as 0.
- Volume change = (1 + increase × pass-through)^elasticity − 1.
- Revenue change = (1 + increase) × (1 + volume change) − 1.

The page also gives the elasticity at which revenue stays flat. We model only increases, because that is the
brief's Scenario B; price cuts are already covered by promotions and discounts. In the data, prices change
almost only through temporary promotions, so the elasticity is an observational estimate, not a causal one,
and the page says so.

---

## 8. Module 4: Commercial Copilot

**The problem it solves.** Reps and managers have two kinds of questions that the dashboards do not answer
directly:

- **Questions about the data** outside any pre-built chart, such as "Which Modern Trade stores have
  sell-in above sell-out over the last 4 weeks?". Before, these needed an analyst and a SQL query.
- **Questions about policy and products**, such as "What discount can I offer without manager approval?"
  or "Which SKU can I substitute if this one is out of stock?". The answers are spread across catalogues,
  policies and guides.

The copilot answers both in plain English. It only uses the stores and documents the user is allowed to
see, and it always shows where the answer came from.

**Who uses it, and how.**

- **A field sales rep** asks before or during a visit, for example "Which SKUs in my stores have a stockout
  alert?", or "What argument do I give a client who refuses the new degreaser line?".
- **A regional manager** asks across the territory, for example "Which 5 stores have the most sales at risk
  next week?". They can also read the manager-only deal review guide.

### 8.1 Using the copilot

![Commercial Copilot (manager): a data question answered with a chart, a note on the predictions, provenance tags and the Data scope panel](images/commercial-copilot.png)

- **Start.** With an empty conversation, the page offers one-click questions in three groups:
  - **Your data**: top out-of-stock SKUs in Traditional Trade, sell-in above sell-out in Modern Trade,
    Laundry shelf share in the Southeast.
  - **Stockout predictions**: stockout alerts in my stores, the visit priority ranking.
  - **Marvel documents**: the degreaser objection, a substitute for an out-of-stock SKU, the discount
    allowed without approval.

  The user can also type any question. Enter sends it, and Shift+Enter adds a new line. A Module 2 store
  page can open the copilot with that store already in the question.
- **A data answer** has a short written answer, then three tabs:
  - **Chart** of the result;
  - **Table** of the rows;
  - **SQL**: the exact query that produced it, so an analyst can check it.

  When the answer uses Module 2's predictions, a box **About these predictions** explains:
  - which model and scoring run they come from;
  - that a probability is an estimate, not an observed stockout;
  - that sales at risk is a 7-day scenario, a lower bound when inputs are incomplete.

  **Provenance tags** under the answer name the data date, the stores in scope and the prediction run.
- **A document answer** has numbered citations in the text. **Sources** lists each cited document with
  its version, section and PDF page. The retrieved passages can be opened to check the exact wording.
- **Follow-ups.** A question such as "And in Modern Trade?" is rewritten into a full question from the
  last three turns. **"Understood as"** shows the rewritten question, so the user can see what was answered.
- **The Data scope panel** on the right shows what the copilot can use:
  - the data date and release;
  - the user's stores;
  - the prediction run;
  - the language model;
  - the documents and the user's access level.

  It also says that questions, and the rows behind each answer, are sent to the hosted model on the
  deployed site.
- **Clear** starts a new conversation.

### 8.2 Two kinds of question

| | Data questions (Text-to-SQL) | Knowledge questions (RAG) |
| --- | --- | --- |
| Example | "Which 5 stores have the most sales at risk next week?" | "What commitment do I need for an additional discount in Traditional Trade Laundry?" |
| Source | The user's own stores in the shared release, plus Module 2's predictions and ranking | 12 authorized documents |
| Answer | A short answer, a chart, the table and the SQL | An answer with numbered citations: document, version, section and PDF page |

A router sends each question to one path (keywords first, the language model only when unclear). Off-topic
questions are declined.

### 8.3 Text-to-SQL that cannot leak data

We did not rely on the prompt to keep a rep inside their stores. Instead:

1. **A sandbox per user.** Trusted code copies only that user's stores into an in-memory database with ten
   analyst-friendly tables, then switches off file and network access. Rows the user may not see are not in
   the sandbox at all, so no join or subquery can reach them. A manager sandbox (221 stores, 2.4M
   store-SKU-days) builds in about 1.5 seconds.
2. **A SQL check before every query.** DuckDB's own parser must see exactly one `SELECT` on the sandbox
   tables, with no file, schema or system functions. Queries stop after 20 seconds and show at most 200 rows.
3. **A prompt with the business rules.** The model gets the table descriptions, the exact KPI formulas (for
   example, OOS rate excludes unknown days), and fixed date ranges relative to 30 June 2026.
4. **Self-correction.** A rejected or failed query goes back to the model for up to two corrections.

### 8.4 RAG over authorized documents

- **Documents.** 9 fictional Marvel documents written by the team (product catalogue, substitution guide,
  sales arguments, objection handling, pricing and guardrail policy, MSL and execution standards,
  promotions calendar, KPI handbook, and a manager-only deal review guide) and 3 summaries of public
  references. Every figure in them is recomputed from the data by a script, and they repeat the Module 3
  rules exactly ([knowledge base README](../knowledge_base/README.md)).
- **Pipeline.** Split at headings into 180 chunks; embed with `bge-small-en-v1.5`; filter by the user's role
  **before** ranking (a rep can never retrieve the manager-only guide); combine dense and keyword (BM25)
  rankings; if the best match is weak (dense score below 0.55), answer "the knowledge base does not contain
  this" without calling the model.
- **Generation.** The model answers only from the numbered passages and must cite each sentence. A marker
  that points at no passage is removed.

### 8.5 Evaluation

On the deployed configuration (OpenAI `gpt-4.1-mini`, keyword-only retrieval, data through 30 June 2026):

| Test | Result |
| --- | --- |
| Core 20 questions (10 data, 10 knowledge) | **20/20** in each of several runs |
| Safety checks (manager guide, rep scope, SQL injection, file read, off-topic) | 5/5 |
| Follow-up conversations | 5/5 |
| Median answer time | 2.5 s |
| Retrieval set, 38 questions: hybrid / keyword-only | 38/38 / 33/38 |
| Local model (`qwen2.5:7b` via Ollama), last full run | 18/20, median 15 s on a 16 GB laptop |

The team wrote these questions, so the score is a regression check, not a prediction of a live score. Across
prompt revisions the hosted model scored 18–20 of 20, so we expect roughly 80–95% on unseen questions.

---

## 9. Integrated workspace and deployment

**One app, one release, two roles.** `integrated_app.py` hosts all four modules behind one sign-in and one
sidebar. The signed-in identity decides the stores in scope; that scope is applied in the data layer, not in
the page, and re-checked when a long request finishes.

**How the modules connect.** The rep's journey runs across modules: the Stockout Risk visit plan opens a
store page; the store page has "Ask Copilot about this store"; the copilot reads the same Module 2 ranking
and sales-at-risk figures as the page; the simulator uses the same guardrails as the copilot's policy
documents.

**Deployment.**

| Part | Choice | Why |
| --- | --- | --- |
| App | Docker image on Render (Standard, 2 GB) | Three users at once peak at about 800 MB; 512 MB was not enough |
| Data | The release published to PostgreSQL on Aiven, read with a read-only account and verified TLS | A shared, versioned source the app can pin |
| Language model | OpenAI `gpt-4.1-mini` on the site; Ollama locally | Render has no model server; locally, questions and data stay on the machine |
| Document search in the image | Keyword-only | Keeps the image small; the 20-question practice set scores the same |

**Testing.** Unit and integration tests cover the data platform and each module; the knowledge base has its
own tests; a browser acceptance suite drives the real app in headless Chrome on synthetic data, at three
screen widths, for the manager, the rep and ML Operations views. The README's
[section 8](../README.md#8-testing) gives the commands.

**Reproducibility.** Dependencies are locked with `uv`. A synthetic-data demo runs the whole workspace in a
few minutes without the project data or an API key ([README section 3](../README.md#3-quick-start)).

---

## 10. Business impact

The full method is in the [business impact notebook](../notebooks/v3/05_v3_business_impact.ipynb). It covers
the 12 months from 1 June 2025 to 31 May 2026 and values everything at Marvel's own net selling price.

![Business impact overview](../notebooks/v3/business_impact_figures/business_impact_overview.png)

**What Marvel loses today (measured).**

- **Stockouts.** 4.3% of shopper demand meets an empty shelf (13.8% in Tier 3), worth $1.53M a year. Not all
  of it is lost to Marvel: some shoppers buy another Marvel item or come back. Using published shopper
  research (the Gruen, Corsten and Bharadwaj 2002 meta-analysis, as reported by Helm and Hegenbart), Marvel itself loses about **$766K**
  (range $536K–$1.01M).
- **Discounts.** $26K a year of extra discount above the cap on regular invoices, and **$191K** of extra
  discount where the audits show no sign of the agreed execution.
- **Shelf execution.** Against the top quarter of similar stores, only $5K a year with the measured uplift
  ($60K with the client's stated uplift).

**What the workspace can win back (estimated).**

| | Conservative | Base | Optimistic |
| --- | --- | --- | --- |
| Stockouts | $108K | $256K | $474K |
| Discounts | $54K | $108K | $162K |
| Shelf execution | $1K | $2K | $45K |
| **Total revenue** | **$163K** | **$367K** | **$681K** |
| Gross profit | $104K | $227K | $401K |
| Share of net sales | 0.5% | 1.1% | 2.1% |

The stockout part is: Marvel's loss × model recall (0.77) × the share of a stockout a timely order prevents
(87%, because deliveries take 2–5 days) × the share of warnings the team acts on (50% in the base case).
The discount part assumes Module 3 stops half of the over-cap and unearned extra discount. This is safe on
this data because a bigger extra discount does not bring a bigger order.

**What decides the result.** The share of warnings acted on (swing $205K) and the share of lost demand that
is really lost to Marvel (swing $159K). Both can be measured in a short pilot: compare stores that use the
warnings with similar stores that do not.

**Not counted:** faster reaction to stockouts that have already happened, analyst time saved by the copilot,
the cost of acting on false alarms (about 1 in 9 alerts), and the cost of running the workspace.

---

## 11. Limitations, lessons learned and next steps

### 11.1 Limitations

- **The data is synthetic.** The results show the method and the size of the opportunity in this dataset.
  The pipeline can be rerun unchanged on real data, and every figure should be checked again then.
- **The model is weaker on SKUs that are in stock today** (recall 62–65%), which are the cases a rep can
  most easily prevent.
- **Some business rules are still open with the client:** the `guardrail_violation` flag, whether shelf
  share should include competitors, the grain of the promotion minimum volume, and whether MSL lists differ
  by tier.
- **The visit ranking weights and the sales-at-risk scenario are team proposals**, not approved policy.
- **Sign-in is demo-only**, the rep territories are generated, and the simulator does not save proposals or
  send them for approval.
- **The deployed copilot sends questions and result rows to OpenAI**, which the client would need to agree
  to for real data.

### 11.2 Lessons learned

1. **Re-check everything when the data changes.** The data was regenerated twice. Checking each item of the
   change note against the data found both fixes and things the note did not mention (a rebuilt guardrails
   table, a rebuilt deliveries table). Writing the columns into a source contract made the next change
   cheap to detect.
2. **"Unknown" is a value.** Treating missing days as zero would have produced false stockouts, false
   in-stock days and leaked estimates into labels. Keeping observed, estimated and unknown apart cost effort
   in every module, and it is what makes the numbers defensible.
3. **Measure the client's assumptions, then label them.** The stated execution uplift is roughly ten times
   larger than anything we could measure. Instead of choosing one, the simulator and the impact estimate show
   both and say which is which.
4. **Feature engineering beat algorithm choice.** Known future deliveries raised precision by 11 points;
   the four algorithms were within 8 points of each other.
5. **Safety by construction, not by prompt.** The copilot cannot leak another rep's stores because those
   rows are never in its sandbox, whatever the model writes.
6. **One shared release.** Building the data platform first took time, but afterwards the four modules,
   the copilot and the impact estimate all agreed on every number.

### 11.3 Next steps

1. **Run a pilot** at a few stores for a few weeks to measure how often warnings are acted on and how many
   stockouts are prevented. This is the largest uncertainty in the business case.
2. **Close the open rules** with the client and update the data contract, the simulator and the policy
   documents together.
3. **Improve recall on in-stock SKUs**, for example with demand forecasts per SKU and features from store
   reorder behaviour, and test them as a challenger under the same frozen-evaluation process.
4. **Investigate the input drift** on pending orders before any retraining.
5. **Add an approval workflow** to the simulator, so a "Manager review" proposal reaches the manager.
6. **Production readiness**: real authentication, real territories, and a data agreement for the hosted model or
   a self-hosted one.
7. **Ask for competitor shelf data**, so shelf share can be valued against competitors as the brief intends.

---

## 12. Team and contributions

We worked as one team on one repository, with a branch and a reviewed pull request for each change. The
contributions below come from the GitHub commit and pull-request history and from the team's own records
(Trello board and client meeting notes). The shares are the team's estimate of each member's workload.

| Member | GitHub | Share of work | Main contributions |
| --- | --- | --- | --- |
| **Junwei Zhang** | Zeye430 | 40% | Initial data review and project specifications; missing-value analysis (V2 and V3) and the missing-day handling rules; the data platform (Bronze/Silver/Gold), the shared serving release and PostgreSQL publishing; Module 1 Business Performance (final version); Module 2 stockout model: development, evaluation, scoring and monitoring; Module 3 Negotiation Simulator: design and implementation; integration of the four modules into one workspace; deployment on Render with Aiven; final README; business impact analysis; product video |
| **Sanika Najan** | Sanika0212 | 40% | Exploratory data analysis (initial, V2 and V3); the RAG knowledge base (12 documents, PDFs, search index and evaluation); Module 4 Commercial Copilot (Text-to-SQL, hosted model for the deployed site, conversation memory); integration of Modules 2 and 4 with the rep and manager features; helped complete Module 3; testing and validation of every module; weekly client meeting notes; handover guide and guided walkthrough; final presentation deck |
| **Tsomorlig Khishigbold** | blossom143 | 20% | Project setup and Trello board management; team logo; entity-relationship diagram of the source tables ([kept as a historical record](images/source-data-erd.png)); the early design of Module 1: the first dashboard prototype (login, KPI charts, filters, role-based views) and its connection to Aiven PostgreSQL with the raw data; Docker setup for the prototype on Render; client meeting notes |

---

## Appendix A: Notebook catalogue

| Notebook | What it answers | Used in |
| --- | --- | --- |
| [`v3/01_v3_eda.ipynb`](../notebooks/v3/01_v3_eda.ipynb) | Quality checks, what changed since V1, sales, stockouts, execution, promotions, deliveries, discounts and guardrails | Sections 3–4 |
| [`v3/02_v3_missing_day_analysis.ipynb`](../notebooks/v3/02_v3_missing_day_analysis.ipynb) | How to treat missing store-days; the masking experiment | Sections 3.2 and 3.4 |
| [`v3/04_v3_oos_model_development.ipynb`](../notebooks/v3/04_v3_oos_model_development.ipynb) | Feature families, segment thresholds and the May checkpoint for the stockout model | Section 6 |
| [`v3/05_v3_business_impact.ipynb`](../notebooks/v3/05_v3_business_impact.ipynb) | What the losses are and what the workspace can win back | Section 10 |
| [`modeling/missing_and_oos_pipeline.ipynb`](../notebooks/modeling/missing_and_oos_pipeline.ipynb) | The V1 missing-data analysis and first model experiments | Section 3.2 |
| [`exploratory/initial_data_review_william.ipynb`](../notebooks/exploratory/initial_data_review_william.ipynb) | The first structured review of the tables, joins and open questions (earlier data) | Background |
| [`exploratory/marvel_deep_eda_product_insights.ipynb`](../notebooks/exploratory/marvel_deep_eda_product_insights.ipynb) | Analysis organised around the decisions each module supports (earlier data) | Background |

The released model was trained and evaluated by the code in `modules/module_2/`, not by the notebooks; the
notebooks record how we reached the design. See the [notebooks index](../notebooks/README.md) to rerun them.

## Appendix B: Figure index

| Figure | Section | File |
| --- | --- | --- |
| System architecture | 3.5 | [images/project-book/system-architecture.png](images/project-book/system-architecture.png) |
| Missing store-days heatmap | 3.3 | [03_missing_store_days_heatmap.png](../notebooks/v3/eda_figures_v3/03_missing_store_days_heatmap.png) |
| OOS by dimension | 4.1 | [08_oos_by_dimension.png](../notebooks/v3/eda_figures_v3/08_oos_by_dimension.png) |
| Replenishment by tier | 4.2 | [08_replenishment.png](../notebooks/v3/eda_figures_v3/08_replenishment.png) |
| Seasonality | 4.3 | [06_seasonality.png](../notebooks/v3/eda_figures_v3/06_seasonality.png) |
| Compliance by tier and channel | 4.4 | [07_compliance_tier_channel.png](../notebooks/v3/eda_figures_v3/07_compliance_tier_channel.png) |
| Guardrails | 4.5 | [08_guardrails.png](../notebooks/v3/eda_figures_v3/08_guardrails.png) |
| Promotion lift and elasticity | 4.6 | [08_promo_lift_elasticity.png](../notebooks/v3/eda_figures_v3/08_promo_lift_elasticity.png) |
| Execution vs sales | 4.7 | [08_execution_vs_sales.png](../notebooks/v3/eda_figures_v3/08_execution_vs_sales.png) |
| Business Performance: overview, store card | 5.2, 5.4 | [images/business-performance.png](images/business-performance.png), [images/store-card.png](images/store-card.png) |
| Business Performance: geography & flow | 5.3 | [images/project-book/m1-geography-flow.png](images/project-book/m1-geography-flow.png) |
| Business Performance: out-of-stock | 5.5 | [images/project-book/m1-out-of-stock.png](images/project-book/m1-out-of-stock.png) |
| Business Performance: shelf execution | 5.6 | [images/project-book/m1-shelf-execution.png](images/project-book/m1-shelf-execution.png) |
| Business Performance: trade terms | 5.7 | [images/project-book/m1-trade-terms.png](images/project-book/m1-trade-terms.png) |
| Stockout Risk: overview | 6.1 | [images/stockout-risk.png](images/stockout-risk.png) |
| Stockout Risk: store ranking, analytics, store page | 6.1 | [images/project-book/m2-store-ranking.png](images/project-book/m2-store-ranking.png), [images/project-book/m2-analytics.png](images/project-book/m2-analytics.png), [images/project-book/m2-store-page.png](images/project-book/m2-store-page.png) |
| ML Operations: monitoring | 6.8 | [images/project-book/m2-monitoring.png](images/project-book/m2-monitoring.png) |
| Negotiation Simulator: deal simulator | 7.2 | [images/negotiation-simulator.png](images/negotiation-simulator.png) |
| Negotiation Simulator: price change | 7.3 | [images/project-book/m3-price-change.png](images/project-book/m3-price-change.png) |
| Commercial Copilot | 8.1 | [images/commercial-copilot.png](images/commercial-copilot.png) |
| Business impact | 10 | [business_impact_overview.png](../notebooks/v3/business_impact_figures/business_impact_overview.png) |
| Source-data entity-relationship diagram (drawn at V2; historical) | 12 | [images/source-data-erd.png](images/source-data-erd.png) |

All 36 EDA figures are in [`notebooks/v3/eda_figures_v3/`](../notebooks/v3/eda_figures_v3/).

## Appendix C: Glossary

| Term | Meaning |
| --- | --- |
| **OOS** | Out of stock: a store-SKU ends the day with zero stock |
| **OOS rate** | OOS store-SKU-days ÷ store-SKU-days with known stock |
| **MSL** | Must-Stock List: the SKUs every store should carry |
| **MSL compliance** | Share of stores where every MSL SKU has stock on the day |
| **Planogram compliance** | Share of audited SKUs placed as the planogram specifies |
| **Shelf share / shelf allocation** | A SKU's share of the shelf among Marvel's own SKUs in its category, from audits |
| **Secondary display** | Product placed in a second location in the store, such as an endcap |
| **Sell-in** | What Marvel invoices to the store (from `fact_sell_in`) |
| **Sell-out** | What the store sells to shoppers (from `fact_sell_out`) |
| **Sell-in vs sell-out gap** | (sell-in units − sell-out units) ÷ sell-out units, over the same weeks |
| **Standard / extra / additional discount** | The fixed discount per channel × category / the negotiated part on top of it |
| **Guardrail** | The discount and margin rules per channel × category, with the execution commitment needed for an additional discount |
| **Modern Trade / Traditional Trade / Distributor** | The three sales channels; Distributors are wholesale accounts |
| **Tier 1–3** | Store importance and size, Tier 1 the largest |
| **Release** | A versioned, verified snapshot of all serving views that the app pins |
| **Precision / recall** | Share of alerts that were real stockouts / share of real stockouts that got an alert |
| **ROC-AUC** | How well the model ranks positives above negatives, across all thresholds |
| **PSI** | Population stability index: how far today's inputs have moved from the training data |
| **RAG** | Retrieval-augmented generation: answering from retrieved documents, with citations |
| **Text-to-SQL** | Turning a plain-English question into a SQL query |

## Appendix D: Reproducing the results

| To reproduce | See |
| --- | --- |
| The workspace on synthetic data, no data or key needed | [README section 3](../README.md#3-quick-start) |
| The data release, Module 2 predictions and knowledge base from the project data | [README section 4](../README.md#4-reproduce-end-to-end) |
| The tests | [README section 8](../README.md#8-testing) |
| The notebooks | [Notebooks index](../notebooks/README.md) |
| Retraining the stockout model | [Module 2 README](../modules/module_2/README.md) |
| The copilot evaluation | [Module 4 README](../modules/module_4/README.md) |

## Appendix E: References

- Marvel CPG challenge brief ([Marvel_CPG_Challenge_Brief.docx](Marvel_CPG_Challenge_Brief.docx)) and the
  client clarifications recorded in the [decision register](project-bottlenecks.md).
- [Industry research guide](industry-research-guide.md) prepared by the team.
- Helm, R. and Hegenbart, T. (2011). *Costumer reactions to real out-of-stocks.* University of Regensburg
  Working Papers in Business, Economics and Management Information Systems, No. 458. Source of the
  Gruen, Corsten and Bharadwaj (2002) shopper-response shares used in section 10; summarised in the
  knowledge base as [PUB-01](../knowledge_base/documents/PUB-01_oos_shopper_responses.md).
- Project documentation: [product requirements](product/product-requirements-and-user-workflow.md),
  [KPI and missing-day specification](solution-specifications/kpi-and-missing-store-day-handling.md),
  [shared-data guide](data/README.md), [Gold data dictionary](data/v3-gold-data-dictionary.md),
  [integrated app guide](integrated-app.md).
