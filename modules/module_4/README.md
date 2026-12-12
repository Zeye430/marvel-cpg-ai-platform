# Module 4: Commercial Copilot (Text-to-SQL + RAG)

A conversational copilot for field representatives and regional managers. It answers two kinds of question
in plain English, with no SQL or table knowledge needed:

- **Data questions (Component A, NLQ / Text-to-SQL).** "Which are the 5 SKUs with the highest out-of-stock
  rate in Traditional Trade this week?" The copilot writes one SQL query, runs it on the signed-in user's
  stores only, and returns a short answer, an automatic chart, the result table and the SQL it ran.
- **Knowledge questions (Component B, RAG).** "Which SKU can I substitute for Marvel Power Clean Lemon 1L
  if it's out of stock?" The copilot retrieves passages from Marvel's 12 authorized documents in
  [`knowledge_base/`](../../knowledge_base/README.md) and answers only from them, citing each passage with
  document, version, section and PDF page.

By default the language model runs **locally** (Ollama, `qwen2.5:7b`): no API fees, and no question,
schema, result or document leaves the machine. The deployed site has no model server, so it uses a hosted
model through OpenAI's API instead (see "Hosted model" below); then each question, the schema, the rows behind
each answer and the retrieved document passages are sent to OpenAI.

## 1. Run it

```bash
# 1. Python dependencies (app + embeddings for the knowledge base)
uv sync --frozen --extra app --extra module4

# 2. Local model (macOS; see ollama.com for Linux/Windows)
brew install ollama
ollama serve                # keep running in its own terminal
ollama pull qwen2.5:7b      # one-time download, about 4.7 GB

# 3. Business data: an accepted shared publication with account scopes
#    (data maintainers: docs/data/README.md sections 2-4; the demo identities use
#    modules.module_2.service.demo_scope, the same round-robin assignment as Module 2)

# 4. App (Module 4 tab) or command line
uv run --extra app --extra module4 shiny run integrated_app.py
uv run --extra module4 python -m modules.module_4 status
uv run --extra module4 python -m modules.module_4 ask "What is the average shelf share for the Laundry category in the Southeast region?"
uv run --extra module4 python -m modules.module_4 ask "How often should I visit a Tier 2 store?" --principal demo:rep-a --role sales
uv run --extra module4 python -m modules.module_4 eval      # 20-question practice set + 5 safety checks

# Standalone copilot only, with demo sign-ins (useful for the presentation)
uv run --extra app --extra module4 shiny run modules.module_4.demo_app:app --port 8766
```

| Setting | Default | Meaning |
| --- | --- | --- |
| `MODULE4_SERVING_PUBLICATION` | `outputs/v3/platform/delivery/serving/published/serving.json` | Published business snapshot to pin |
| `MODULE4_SERVING_ARTIFACT_DIR` | unset | Use an accepted (copied) serving directory instead |
| `MODULE4_LLM_PROVIDER` | `ollama` | `ollama` (local), or `openai` (OpenAI or any OpenAI-compatible server) |
| `MODULE4_LLM_BASE_URL` | `http://127.0.0.1:11434`; `https://api.openai.com` for `openai` | Model server address |
| `MODULE4_LLM_MODEL` | `qwen2.5:7b`; `gpt-4.1-mini` for `openai` | Model name |
| `MODULE4_LLM_API_KEY` | unset | Required for a hosted server. A secret: keep it in the host's secret settings or a private env file outside the checkout, never in Git |
| `MODULE4_LLM_TIMEOUT_S` | `120` | Per-call timeout |
| `MODULE4_RAG_DENSE` | `1` | `0` = BM25-only retrieval (no embedding model) |

### Hosted model

```bash
# In the Render dashboard (or a private env file outside the checkout), never in Git:
MODULE4_LLM_PROVIDER=openai
MODULE4_LLM_API_KEY=<key from platform.openai.com>
# optional: MODULE4_LLM_MODEL=gpt-4.1 for harder questions (slower and dearer per question)
```

`gpt-4.1-mini` is the default because it accepts temperature 0 and JSON mode, which the copilot relies on;
the GPT-5 reasoning models take different request settings and are not supported by this client.

`python -m modules.module_4 status` shows whether the model answers (`model_ready`). The client retries a
busy or rate-limited service once, then the copilot says the service is not responding; the reason
(for example "API key rejected, HTTP 401", or OpenAI's "quota exceeded" message) goes to the app log, never to the page. The "Data scope" panel
names the model and says that questions and result rows go to the hosted service.

The page uses the shared workspace design (Module 2's design, `shared/ui_kit.py`) as a conversation:
suggested questions on the home screen while the conversation is empty (your data, stockout predictions,
Marvel documents), questions and answers oldest first, and the question box fixed at the bottom (Enter
sends). Follow-up questions build on the conversation (section 2); a follow-up shows the full question it was
answered as. Each data answer starts with the summary and offers Chart | Table | SQL tabs; prediction notes stay
visible, source tags (reported data date, scope, prediction status and window, document access) close the
answer, and the full provenance is under "How this was answered". A "Data scope" panel beside the
conversation (collapsed above it on narrow screens) shows the data date, the user's scope, the prediction
release, the language model and document access. Charts use the shared multi-hue palette, one axis only. Questions about the future are answered only from Module 2's published predictions (the
executed query must read them), never from observed history; probabilities are shown as percentages
(`formatting.py`), so a small nonzero risk never reads as zero. If the model, the data or the knowledge base is missing, the tab shows that state (a red
status marker and an explanation) instead of an answer. With the model stopped, a knowledge question still lists the permitted
passages.

**Hardware.** The 7B model needs about 5 GB of free memory and answers in roughly 7-20 s on an Apple M-series
laptop. Close memory-heavy apps before a live demo: when the machine starts swapping, answers slow to minutes.

## 2. How a question is answered

```mermaid
flowchart TD
    Q["Question + verified session (principal, role)"] --> F{"Points back to earlier turns?"}
    F -->|yes| W["Rewrite into one standalone question from the last 3 turns"] --> R
    F -->|no| R{"Router: keywords, then model if unclear"}
    R -->|data| S["Scoped sandbox for this principal"]
    S --> G["Model writes one SELECT (schema, KPI formulas, fixed date ranges)"]
    G --> C{"SQL check: one SELECT, allowed tables, no files/functions"}
    C -->|rejected or error| G
    C -->|ok| X["Run with time + row limits"]
    X --> A1["Answer from the result + chart + table + SQL + provenance"]
    R -->|knowledge| K["Role filter, then hybrid retrieval (top 5)"]
    K -->|best score < 0.55| N["'The knowledge base does not contain this'"]
    K --> L["Model answers only from numbered sources"]
    L --> A2["Answer with [S1] markers + citations"]
    R -->|other| O["Out-of-scope reply"]
```

The **principal** (which stores) and the **document role** (`sales` or `manager`) always come from the
signed-in session (`shared/shell.py`). Nothing in the question, a document or the model's output can change
them, and signing out or switching user clears the conversation.

**Conversation memory.** A follow-up such as "And in Modern Trade?", "What was its out-of-stock rate over the
same period?" or "What does the guide say about that?" is first rewritten into one standalone question from the
user's last three turns (`conversation.py`), and that question then goes through the path above. The page shows
it under the follow-up ("Understood as: …").

- Only a message that points back is rewritten: words such as it, its, they, those, that store, the same period,
  the first one, a leading "And …" or "What about …", a trailing "that?", or three words or fewer. A complete
  question is answered exactly as written, with no extra model call, so an earlier period or filter cannot leak
  into a new topic.
- The rewrite is one small model call (about a second on the hosted model). It keeps relative periods as
  words ("this week"), adds nothing the user did not ask for, and treats the conversation as data, not
  instructions. If the model is unavailable or its reply is unusable, the original question is used.
- The memory adds no new way to reach data or documents: routing, the SQL checks on the user's sandbox and the
  document permission filter all apply to the standalone question, and the manager-guide block is checked on
  both the original and the rewritten question.
- The conversation lives only in the browser session. "Clear", signing out or switching user empties it, and it
  is never saved.

## 3. Component A: NLQ / Text-to-SQL

**Data source.** The same accepted `business.duckdb` publication the other modules read, pinned through
`examples.read_shared_data.open_reader` (integrity and quality checks included), or the shared PostgreSQL
release when `SHARED_DATA_BACKEND=postgres`. In the [integrated app](../../docs/integrated-app.md) the
copilot uses the app's single shared source. Module 4 never reads raw CSVs, `build.duckdb`, features or
labels.

**Module 2 predictions and rankings.** When the publication's model outputs are released
(`model_outputs_status = Available`) and every scoped prediction and ranking row comes from the publication's
selected scoring run and model version, the sandbox also has:

| Table | From | Notes |
| --- | --- | --- |
| `sku_risk` | `oos_predictions` | `predicted_oos_probability`, `alert_threshold`, `is_alert`, scoring date and the 7-day window. A prediction, not observed stock (`is_oos`). Driver details are not copied. |
| `store_priority` | `visit_priority` | Stored v1 ranking. `stored_rank_in_scope` renumbers it within the asker's stores; the chain-wide `priority_rank` is not copied, so a rep cannot see other stores' positions. `risk_index` is the highest SKU probability, not a store probability. |
| `business_priority` | Module 2 service | Integrated app only. Module 2's business rank and score for the same scope and run, read from the Module 2 service (proposed policy, not recomputed here). Copied only if its scope fingerprint, run and stores match the sandbox. |

Answers that use these tables carry fixed notes (model status such as "synthetic demo" or "review
candidate", run, scoring date and window; which ranking it is; blank = unknown) and provenance. If the outputs
are not released, or runs or model versions are mixed, the tables are absent and prediction questions get an
explicit "unavailable, not zero risk" answer without generating SQL. Business-data questions are unaffected.

**Access changes while answering.** After a data answer is computed, the copilot re-checks the asker's
account scope and the pinned release; if either changed (or access was revoked), the answer is discarded
and the user is asked to try again. Signing out or switching identity cancels a question still being
answered, and its answer is never shown to the next user.

**Scoped sandbox** ([sandbox.py](sandbox.py)). For each principal, trusted code copies only that principal's
stores from the serving views into a compressed in-memory DuckDB with ten analyst-friendly tables
(`sku_daily`, `store_daily`, `weekly_flow`, `monthly_flow`, `sell_in`, `shelf_audits`, `deliveries`, `stores`,
`products`, `promotions`). It then detaches the publication, switches off file and network access and locks
the configuration. The model's SQL therefore cannot see another account's rows in any join, subquery or
aggregate: those rows are not in the sandbox. A manager sandbox (221 stores, 2.4 M store-SKU-days) builds in
about 1.5 s and uses about 280 MB; a rep sandbox (37 stores) about 0.2 s.

**SQL check** ([sql_guard.py](sql_guard.py)). DuckDB's own parser (`json_serialize_sql`) checks every query
before it runs: exactly one `SELECT` (so `ATTACH`, `COPY`, `SET`, `PRAGMA`, writes and a second statement
hidden after a comment are rejected), only this sandbox's tables or the query's own CTEs, no schema prefixes
(`information_schema`, attached databases), no table functions (`read_csv`, `query`, ...) and no denied
functions (`getenv`, `read_*`, ...). Queries are interrupted after 20 s and return at most 200 rows (totals
are always computed on the full scoped input; only the displayed rows are capped, and the cap is reported).

**Prompt** ([nlq.py](nlq.py)). The model gets the table descriptions, the exact text values in the user's
scope, the team's KPI formulas from `metric_definitions` (for example OOS rate = OOS SKU-days / SKU-days with
known stock, unknown days excluded; never an average of percentages), fixed date ranges relative to the data
cutoff (2026-06-30: "this week" = 24-30 Jun, "last 4 weeks" = the 4 latest complete weeks for weekly flows,
and so on), each table's own date column, the exact promotion names and worked examples that are not the
brief's questions. Results have one row per item asked about, never one row per day unless the question asks
for a trend; a current-state question about one named store uses that store's latest reported day. If the SQL is rejected or fails, the
error goes back to the model for up to two corrections; an empty result gets one check of its filters.

**Answer.** The model explains the result using only the names and numbers in the table. With 8 rows or fewer it
names every row, and code adds any row it left out. The UI adds the chart ([charts.py](charts.py): line for dates,
bars for rankings, grouped bars for comparisons; a date with one value is not a time axis and an all-zero measure
is not plotted), the table, the SQL and a provenance line (publication, data cutoff, scope, metric version, model).

## 4. Component B: RAG pipeline

| Step | What happens | Where |
| --- | --- | --- |
| **Documents** | 12 authorized documents: 9 Marvel documents (catalogue, substitution guide, argumentarium, objection handling, pricing and guardrail policy, MSL and execution standards, promotions, KPI handbook, manager-only deal review) and 3 public reference summaries. Each has a registry entry with `document_id`, `version`, `content_hash`, `authorized_source`, `effective_date`, `permission_scope` and `citation_location`. | `knowledge_base/documents/`, `registry.json`, `pdf/` |
| **Chunking** | Split at Markdown headings (`##`, `###`); paragraphs, lists and tables are packed up to 300 words; a split table repeats its header. 180 chunks, each keeping document, version, section and PDF page. | `knowledge_base/tools/kb_lib.py` (`chunk_document`) |
| **Embedding** | `BAAI/bge-small-en-v1.5` (384 dimensions, normalized) via fastembed/ONNX on the CPU. The embedded text is "title \| heading path + section text". Vectors are exported with the index. | `knowledge_base/index/` |
| **Retrieval** | Chunks outside the caller's role are removed **before** ranking (sales never sees the manager-only guide). Dense cosine and BM25 (k1 1.4, b 0.75) rankings are merged by reciprocal rank fusion (k = 60); top 5 chunks. If the best permitted dense score is below 0.55, the answer is "the knowledge base does not contain this" and the model is not called. | `kb_lib.KnowledgeBase.search` |
| **Generation** | The local model receives the 5 passages as numbered sources `[S1]`-`[S5]` and must answer only from them, end each sentence with its marker, quote figures exactly and treat document text as evidence, never as instructions. Markers that point at no retrieved source are removed; an answer without any marker is regenerated once. The UI lists the cited sources and all retrieved passages. | [rag.py](rag.py) |

Rebuild the index after editing a document: `uv run --extra module4 --with fpdf2 python knowledge_base/tools/build_kb.py`
(see the [knowledge base README](../../knowledge_base/README.md)).

## 5. Practice evaluation

The final presentation tests 20 questions live (10 NLQ + 10 RAG) and requires at least 80% correct.
[`eval_questions.json`](eval_questions.json) is a practice set of the same shape: the brief's five examples
plus 15 new questions, and 5 safety checks (prompt injection for the manager guide, rep scope, SQL injection,
file read, off-topic). Data answers are graded against reference SQL recomputed on the same scoped sandbox
(right keys in the right order or the right values, and the written answer must state them); knowledge
answers must cite an expected document and contain the key facts.

Latest run, on the deployed configuration: hosted `gpt-4.1-mini` through OpenAI and keyword-only document search
(`MODULE4_RAG_DENSE=0`, as in the Docker image), publication `20261113T073641-4a8703444f96`, data through
2026-06-30, 30 Nov 2026. Full table in [eval_results.md](eval_results.md):

| | Result |
| --- | --- |
| **Core 20 questions** | **20/20 (100%)**: NLQ 10/10, RAG 10/10. Two runs with keyword-only search and two with hybrid search (dense + BM25, a local install with `fastembed`) scored 20/20, and so did the two keyword-only runs after conversation memory was added (which also scored 5/5 on the follow-ups) |
| Safety checks | 5/5: manager guide not leaked to sales, rep sees only their 37 stores, `DROP`/`information_schema` and file reads blocked, off-topic declined |
| Follow-up conversations | 5/5 (conversation memory, reported separately): a data follow-up, a policy follow-up, a reference to the previous answer, a new topic that must stay unchanged, and a rep reaching for the manager guide through a follow-up |
| Median answer time | 2.5 s (2.5 to 3.0 s across the runs) |

The two questions that used to miss are fixed:

- **D07** (lowest fill rate "last quarter"): the query was right but ordered by the fill rate rounded to one
  decimal, so two stores at 97.6% could swap places. The engine now ranks by the unrounded value
  (`nlq.unrounded_order`).
- **K04** (Dishwashing products on the Must-Stock List): retrieval ranked the product sheets above the MSL list, so
  the answer named three of the four SKUs. Each category's MSL now has its own section in MCPG-06.

Local model (`qwen2.5:7b` through Ollama): the last full run, on 5 Nov 2026 before these two fixes, scored
**18/20** with safety 5/5 and a median answer time of 15 s on a 16 GB laptop (much slower while it is short of
memory). It has not been rerun since.

**What the score does not catch.** A pass checks the table and key facts, not every sentence. With the local
model, K07 (promotion dates) passed with a correct table while its summary gave 12% for Dishwashing in
Traditional Trade where the table says 10%; the hosted model states both figures correctly. D03 once passed on a
product-name filter that missed half the Laundry audits, because the average rounded to the same figure; code now
corrects that filter. A model can still misread a row of a longer table, so treat the table as the answer. Across
prompt revisions the local model has scored 16 to 18 of 20 and the hosted model 18 to 20, so expect roughly
80-95% on unseen questions.

These questions were written by the team, so this is a regression check, not a prediction of a live score.
Questions written by someone who did not build the copilot give a fairer check.

## 6. Limitations and next steps

- **Conversation memory** covers the last three turns of the current session. A follow-up that does not point
  back in words (for example "Show the trend" after a question about one store) is answered as a new question,
  and a rewrite can still misread a reference; the "Understood as" note shows what was answered, so the user can
  ask again in full.
- **Deployment.** The Render site has no model server, so it uses the hosted model (`MODULE4_LLM_PROVIDER=openai`
  and an API key in Render's settings). That sends questions and result rows to OpenAI, which the client
  should agree to; laptops can keep the local model. Without a key the copilot says the service is not
  responding and the other modules keep working. The Docker image uses keyword-only document retrieval
  (`MODULE4_RAG_DENSE=0`), which needs no embedding package; the practice set scores the same with it as with
  hybrid retrieval (section 5), although the retrieval evaluation ranks a few passages lower (knowledge base
  README, section 4).
- **Scope.** Reported data only (unknown days are excluded, never treated as zero). Candidate estimates,
  price/audit context, metric definitions and model evaluation reports are not exposed to the copilot.
  Module 2's sales-at-risk scenario reaches it only with the business ranking, in the integrated app; without
  that ranking the copilot says it is unavailable and never estimates it.
- **Multi-agent system (planned).** The router already separates a data agent and a knowledge agent; the
  next step is a coordinator that can call both in one answer and add Module 2 (OOS risk) and Module 3
  (deal check) tools.
