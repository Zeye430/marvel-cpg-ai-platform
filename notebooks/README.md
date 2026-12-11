# Notebooks

The analysis behind the product. The app does not run these notebooks: the data platform (`data_platform/`) and
Module 2 (`modules/module_2/`) hold the code the app uses. The notebooks show how the team reached its definitions
and models, and they can be rerun to check the figures.

| Notebook | What it answers | Data |
| --- | --- | --- |
| [`v3/01_v3_eda.ipynb`](v3/01_v3_eda.ipynb) | Exploratory analysis of the V3 data: quality checks, what changed since the first delivery, sales, stock-outs, execution, promotions, deliveries, discounts and guardrails. Its figures are in [`v3/eda_figures_v3/`](v3/eda_figures_v3/). | V3 |
| [`v3/02_v3_missing_day_analysis.ipynb`](v3/02_v3_missing_day_analysis.ipynb) | How to treat store-days with no sell-out report, and whether stock can be rebuilt across those gaps. The KPI specification is based on it. | V3 |
| [`v3/04_v3_oos_model_development.ipynb`](v3/04_v3_oos_model_development.ipynb) | Development of the seven-day out-of-stock model (Module 2) against the targets precision ≥ 0.75, recall ≥ 0.70 and ROC-AUC ≥ 0.80. | V3 |
| [`modeling/missing_and_oos_pipeline.ipynb`](modeling/missing_and_oos_pipeline.ipynb) | The earlier end-to-end walk from missing data to the first OOS model experiments. | Earlier delivery |
| [`exploratory/initial_data_review_william.ipynb`](exploratory/initial_data_review_william.ipynb) | The first structured review of the client tables, joins and open questions. | Earlier delivery |
| [`exploratory/marvel_deep_eda_product_insights.ipynb`](exploratory/marvel_deep_eda_product_insights.ipynb) | Analysis organised around the decisions each module has to support. | Earlier delivery |

## Running them

1. Install the project environment from the repository root: `uv sync --all-extras`.
2. Unpack the client CSV files into `data/raw/`: `unzip data/marvel_v3_raw.zip -d data/raw` (see [section 4.1 of the README](../README.md#41-inputs)).
3. Open a notebook from the repository root, for example with `uv run --with jupyterlab jupyter lab`, and run all cells.

Notes:

- **June 2026 is held out.** The model notebooks never load it, because it is the out-of-time test month for Module 2.
- **A missing store-day is unknown.** No notebook treats it as zero sales, zero stock or "in stock".
- **Outputs stay local.** Notebooks that write files put them under `outputs/`, which is ignored by Git.
- The notebooks marked *Earlier delivery* were written on the first client data and are kept as the record of
  how the analysis developed. Use the V3 notebooks for current figures.
