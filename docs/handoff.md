# Handover guide

For the team that takes over the Marvel CPG Commercial Workspace. The [README](../README.md) explains the product
and how to run it; this page says what is handed over, what to do before real use, and how to keep the parts
consistent when something changes.

## What is handed over

| Part | Where | State at handover |
| --- | --- | --- |
| The workspace app: Business Performance, Stockout Risk, Negotiation Simulator, Commercial Copilot | [`integrated_app.py`](../integrated_app.py), [`modules/`](../modules/), [`shared/`](../shared/) | Working on the V3 data, with demo sign-in |
| Shared data platform: raw files → Bronze / Silver / Gold → a verified serving release (DuckDB, or PostgreSQL) | [`data_platform/`](../data_platform/), [shared-data guide](data/README.md) | Builds and validates the V3 release; publishes to PostgreSQL |
| Seven-day stockout model | [`modules/module_2/`](../modules/module_2/) | Benchmarked; predictions are labelled as a review candidate until a model passes the release gate (precision ≥ 0.75, recall ≥ 0.70, ROC-AUC ≥ 0.80 together on held-out data) |
| Discount guardrails | [`modules/module_3/calc.py`](../modules/module_3/calc.py), [MCPG-05](../knowledge_base/documents/MCPG-05_pricing_guardrail_policy.md) | Rules confirmed by the client (rules version `m3-rules.v2`) |
| The Copilot's knowledge base: 12 documents, PDFs and search index | [`knowledge_base/`](../knowledge_base/README.md) | Retrieval evaluation 38/38 with hybrid search, 33/38 with the keyword-only search the Docker image uses |
| Copilot practice evaluation | [`modules/module_4/eval_results.md`](../modules/module_4/eval_results.md) | 20/20 and safety 5/5 on the deployed setup: hosted model, keyword-only search (30 Nov 2026) |
| Tests | [`tests/`](../tests/), [`knowledge_base/tests/`](../knowledge_base/tests/) | Unit and integration tests, and a browser acceptance suite on synthetic data |
| Analysis record | [`notebooks/`](../notebooks/) | Exploratory analysis and model development on the V3 data |

## Read in this order

1. [README](../README.md), sections 1 to 3: what the product does, the architecture, a quick start.
2. [Integrated app guide](integrated-app.md): what every page shows and its limits.
3. [Shared-data guide](data/README.md): how a data release is built, checked and published.
4. The README of the module you will change: [Module 2](../modules/module_2/README.md),
   [Module 4](../modules/module_4/README.md), [knowledge base](../knowledge_base/README.md).

## Before real users

- [ ] **Replace the demo sign-in** with your own authentication. The three demo identities have no password, and
      each user's store scope must come from your own account system.
- [ ] **Use your own accounts and keys.** The database, the hosting service and the OpenAI API key used during the
      project belong to project accounts. Create your own, set them as described in [README section 7](../README.md#7-deployment),
      and retire the project ones.
- [ ] **Approve the model provider.** With the hosted model, each Copilot question and the rows behind its answer
      are sent to OpenAI. To keep all data in house, run the local model instead (`MODULE4_LLM_PROVIDER=ollama`)
      on a server with enough memory; it is slower (about 15 s per answer on a 16 GB laptop).
- [ ] **Release the stockout model** only after it passes the release gate on held-out data
      ([Module 2 README](../modules/module_2/README.md)).
- [ ] **Size the server.** At least 2 GB of memory ([README section 7](../README.md#7-deployment)).
- [ ] **Settle the open business points** below.

## Open points that need a client decision

| Point | Where it matters |
| --- | --- |
| KPI targets. The dashboard can show the team's reference lines (MSL ≥ 90%, OOS ≤ 5%, gap ±5%, planogram ≥ 80%), labelled as not client-approved; nothing is coloured by them. | Business Performance |
| How a "+10 / +15 points of shelf share" commitment is verified, since shelf share in the audits is the split among Marvel's own SKUs. | Negotiation Simulator, MCPG-05, MCPG-06 |
| The grain of the promotion minimum volume. | MCPG-07 |
| Whether the Must-Stock List differs by store tier. | MCPG-06, MSL compliance |
| Signing off the knowledge-base documents as company documents (they are marked *draft for team review*). | Copilot answers |

## Keeping the parts consistent

| When this changes | Do this, in the same pull request |
| --- | --- |
| **New client data** | Follow [README section 4](../README.md#4-reproduce-end-to-end): build and check the release, add the Module 2 predictions, rebuild the knowledge base, run the app and the tests. Run `knowledge_base/tools/compute_data_facts.py` and compare its figures with the documents. |
| **The discount rules or the guardrail table** | Change `modules/module_3/calc.py` and its tests, update MCPG-04, MCPG-05 and MCPG-09, rebuild the knowledge base, and rerun both evaluations. |
| **A knowledge-base document** | Raise its version, run `knowledge_base/tools/build_kb.py`, then the knowledge-base tests and the retrieval evaluation ([knowledge base README](../knowledge_base/README.md), section 3). |
| **The Copilot's prompts or SQL checks** | Rerun the practice set (`python -m modules.module_4 eval`) and read the SQL of any answer that changed: a prompt edit can change answers to other questions. |
| **Any code** | Run the unit tests and, for anything a user sees, the browser acceptance suite ([README section 8](../README.md#8-testing)). |

Never commit passwords, API keys or `.env` files. The V3 source data is in Git only as the archive
`data/marvel_v3_raw.zip`; `data/raw/` (where it is unpacked) and `outputs/` are ignored by Git, so do not commit
other copies of the data or generated outputs.

## Known limitations

- The data is the synthetic Marvel dataset; store-to-rep assignments are demo assignments.
- A missing store-day is unknown. The app never treats it as zero sales or zero stock, and estimates are a separate,
  labelled view.
- The Copilot answers from the user's own stores and the 12 documents only, and remembers the last three turns
  of the current conversation for follow-up questions (never saved). Treat its table as the answer: a summary can
  still misread a row of a long table.
- More detail: [README section 11](../README.md#11-status-and-limitations), the
  [integrated app guide](integrated-app.md) and the limitations section of each module README.
