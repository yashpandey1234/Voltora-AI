
Bijali Vibhag 

25000 low tension connections ko five divisions mein bill karti hai 

Prompt 3: A separate flow for each of the three brains
Using the attached MeterMind project document, explain the project through its THREE "BRAINS", each with its own separate flow. The output must be in English.
- Brain 1: FIXED RULES (deterministic Python code)
- Brain 2: MACHINE LEARNING (trained, measured models)
- Brain 3: LLM (Gemini, always guarded by code)

DELIVERABLE 1: DIAGRAMS (one full-detail PNG per brain, plus a 4th combined diagram; all 4 also in one PDF)

Brain 1 – Rules:
Billing chain: units consumed (rollover via physical maximum) → telescopic (domestic) / non-telescopic (commercial) slab charge → fixed charge (kW, or HP for agricultural) → electricity duty (% of energy only) → means-tested rebate → net bill floored at 0 → arrears + surcharge → amount payable. Show worked numbers (467 units: energy 2575.70 + fixed 150 + duty 128.78 = 2854.48; payable 3201.28; commercial 4812.66; agricultural 0.0; proration 14/16 days → 2675.33; rollover 99500→300 = 800 units).
Also show the other rule-based parts: refusal_reasons, validators, decorators, cleaning rules (REJECTION_REASONS order), case ladder (ALLOWED_TRANSITIONS, 409), password hashing, JWT, rate limiter, order_in_force, check_citations, run_tools allow-list, approval_gate, graph routers.

Brain 2 – Machine Learning:
Clean book → stratified split (seed) → shared feature pipeline → baseline 0.7991 → decision tree 0.8676 / random forest 0.884 → class weighting & per-class recall → 4 families × 5-fold CV (baseline 0.7236, tree 0.8602, forest 0.8924, SVM 0.7943) → 3 derived features (narrow 0.885 → widened 0.9137, lift 0.0287) → SVM excluded (no confidence) → asymmetric cost matrix → operating rule search (argmax cost 0.3129 → rule cost 0.3083) → 5 queues → /screening → per-class precision/recall + confusion matrix.
Also show the text ML: complaint cleaning → TF-IDF → category 0.938 / urgency 0.815; the attention maths (softmax, scaled dot-product) used for extractive summaries; and sentence embeddings for retrieval.

Brain 3 – LLM:
llm_client (load_settings, SHA-256 cache_key, cache read/write, ask_model, read_answer, ask_model_with_retry with growing waits, ModelNotConfigured never retried, no default answers) → tone reading for escalation → grounded tariff answers (build_answer_prompt, unanswerable reply, citations checked twice, UngroundedAnswer) → 4 agents: Planner (TOOL_CATALOGUE read from the tools), Resolver (tool results only), Critic (veto only, never rewrites), Responder (plain words, finishes the run) → guarded by code: allow-list, approval gate, inspector release.

Every brain diagram must include a box titled "When to use this brain / when NOT to".

4th diagram – How the three brains work together on ONE assistant question: which brain does each node, which brain checks which (e.g. code checks LLM citations, ML precision is reported to the LLM, the code gate overrides the LLM draft).

DELIVERABLE 2: EXPLANATION PDF (clear, simple English), one chapter per brain:
  1. What this brain is, and where it is used (with week/day references)
  2. A step-by-step walkthrough of its flow, with the WHY and WHEN for each step
  3. What can go wrong, and the exact safeguard the project uses
  4. "Why this brain and not another?" (e.g. why the bill is not computed by the LLM, why SVM is not the champion, why the operating rule is chosen on cost rather than accuracy, why the filter is applied inside ChromaDB, why the critic may not rewrite, why the gate never reads the draft wording)
  5. 6–8 likely interview questions, with ready answers
End with:
  - A comparison table: Brain | Job | Input | Output | Guarantee / accuracy | Main risk | Safeguard
  - A one-paragraph "golden rule" summary to open the interview with

RULES: Use only facts, names and numbers from the attached document. Do not invent anything. If something is not in the document, say "not specified".










Prompt 2: Project runtime flow
Using the attached MeterMind project document, create the PROJECT RUNTIME FLOW. This means how data and requests move through the FINISHED platform at runtime, NOT the week-by-week build order. The output must be in English.

DELIVERABLE 1: DIAGRAM (high-resolution PNG + PDF, full detail), drawn as separate swim-lanes:

LANE A: Offline data and model pipeline
reading_book_train.csv (30,000) → cleaning_pipeline (8 rejection reasons, first broken rule wins) → readings_clean.csv (28,021) / readings_rejected.csv (1,979) → SQLite metermind.sqlite + 3 SQL reports → feature_pipeline (impute, scale, one-hot, handle_unknown) → widen_readings (+3 derived columns) → 4 families × 5-fold CV → champion random forest → cost matrix + operating rule (tamper floor 0.6, fault floor 0.0) → exception_report.csv → reading_book_predict.csv (5,000) → 5 queue files (no_action, meter_reading, metering, vigilance, billing)

LANE B: Complaint pipeline
complaint_messages.csv → text cleaning (quoted reply, greeting/sign-off, signature, reference, whitespace) → TF-IDF category + urgency classifiers → reference extraction vs connection_register (unknown account vs serial on another account, 1,116 faults) → LLM tone (calm/frustrated/angry) → escalation (needs multiple signals: age, urgency, tone) → escalations.csv; and message_threads.csv → attention-based extractive summary → thread_summaries.csv

LANE C: Tariff knowledge pipeline
12 tariff PDFs + manifest → document_loader → chunking (overlap, section carry-forward) → 84 chunks → embeddings → ChromaDB (stated distance measure) → order_in_force(category, billing_period) → filtered search INSIDE the store → grounded answer → citation check (twice) / NoOrderInForce refusal

LANE D: Live API request
Client → CORS → FixedWindowRateLimiter (429) → RequestLogMiddleware → route → Pydantic schema (422) → require_signed_in (401) / require_inspector (403) → handler → domain/model/store → reply. Show every route: /health, /readings (POST/GET/PUT/DELETE/list), /readings/{id}/status (case ladder, 409, audit trail), /accounts, /accounts/login, /screening (503 if no champion), /assistant/questions, /assistant/threads/{id}/release.

LANE E: Assistant graph
triage → plan → tools → draft → critique → gate → respond. Show the 4 conditional early exits (after triage, tools, critique, gate), the 4 tools and which earlier module each wraps, the SQLite checkpointer (assistant_threads.sqlite), the interrupt before respond, the held reply, and the inspector release.

- Mark every box as RULES / ML / LLM with colour coding and a legend.
- Draw every data store (CSV, SQLite, joblib, JSON cache, ChromaDB) as a cylinder, with read/write arrows.
- Show every error/refusal path as a red dashed arrow labelled with its status code or exception name.

DELIVERABLE 2: EXPLANATION PDF (clear, simple English)
- A step-by-step walkthrough of each lane: input → what happens → output → why it matters
- Two end-to-end traces using the document's real examples:
  (1) The domestic 3 kW, 467-unit reading through POST /readings (→ Rs 2854.48), then screening
  (2) An assistant question for RDG20000011 (passes the gate) versus RDG20000034 (tamper_suspected → held → inspector release)
- A failure-case table: Situation | Status code / exception | Why that code
- A one-page "Life of one request" summary
- 10 likely client questions about the runtime architecture, with short answers

RULES: Use only facts, names and numbers from the attached document. Do not invent anything. If something is not in the document, say "not specified".











