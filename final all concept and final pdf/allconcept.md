
"Brain 2 is the Machine Learning layer of MeterMind. It learns patterns from historical readings, compares multiple models using cross-validation, creates derived features, selects Random Forest as the champion model, applies a cost-based operating rule, and predicts the most likely exception class with confidence, which is then used for queue assignment and screening.

====================================================================================================================================

ml model complete flow ==========================================

problem definition
data collection 
data validation
data preprocessing
eda 
feature engineering 
data spliting train data test data validation data 
model selection 
model training 
model evaluation 
saved the model 
deployment model 


                  PRODUCTION ML MODEL
                         |
            Electricity Bill Prediction
                         |
        ┌────────────────┼────────────────┐
        ↓                ↓                ↓

   DATA DRIFT       CONCEPT DRIFT      MODEL DRIFT

   X changes          X → Y changes    Performance drops

   Customer           Tariff rule      Accuracy
   behavior           changes          94% → 75%
   changes

      ↓                   ↓                ↓

250 → 400 kWh      500 kWh → ₹4000    Predictions become
                   changes to          less accurate
                   500 kWh → ₹5500


                 OFFLINE / INDEXING PIPELINE

=====================================RAG complete flow================================================
Data Sources
(PDF, Word, Website, Database, API)
          ↓
Document Loader
          ↓
Cleaning / Preprocessing
          ↓
Chunking
          ↓
Embedding Model
          ↓
Vector Database
          ↓
Stored Knowledge Base


                 ONLINE / QUERY PIPELINE

User Question
     ↓
Query Preprocessing / Rewriting
     ↓
Query Embedding
     ↓
Retriever
     ↓
Vector DB / Keyword Search
     ↓
Top-K Relevant Chunks
     ↓
Optional Reranker
     ↓
Prompt Construction
(User Query + Retrieved Context)
     ↓
LLM
     ↓
Guardrails / Validation
     ↓
Final Answer + Citations (citation tells the user where the information in the generated answer came from.)

Embedding model Often used when sentence-transformers/all-MiniLM-L6-v2Small/local projects, learning, prototypesOpenAI text-embedding-3-smallHosted production RAG

Vector storeGood fitChromaDBLocal RAG, prototypes, small/medium projectsFAISSFast local vector search libraryPineconeFully managed/serverless production vector DB

rag evaluation techniques 
retrival evaluation precision@k== 5 chunks retrieved
3 are relevant
2 are irrelevant
recall@k===Total relevant chunks = 4
Retrieved relevant chunks = 3
generation evaluation==faithfullness, correctness

Yes. In simple terms, an AI Agent = LLM + Tools + decision-making loop.
A tool is a function/API that the LLM is allowed to use.
LLM = Brain 🧠
 Tools = Hands 🛠️
 Agent = Brain deciding how and when to use the hands to complete a task.
 
FAISS primarily provides high-performance vector indexing and similarity-search algorithms.
 ChromaDB is a vector database that provides higher-level storage, metadata and collection management features.
=======================================================================================================================================



second brain of this metermind project  which is ml model whole flow 

1. first why we use ml model if we have fixed rule why we use ml model 

because of some cases where rule is not possible to write that partcular case  like 

units=500
load=5 kw 
arrears=0
previous history=high 
neighbourhood average=low 

so prediction like meter fault, tamper, genuine high usage, tariff mismatch so it is not easy to predict  so we use ml model to prdict the which one is happen so we 

first use Baseline model which is logistic regression  

so exact flow of ml model is 

11111111111111111111111111111111111111

Clean DATA====================================

we have 30,000 rows we reject 1979 rows of the data and kept 28021 rows of data 

22222222222222222222222222222222222222222222

Train/test split of data ================================

we do stratified split  we have 5 exeception classes=== we use stratified split because of each exception class maintains similar distribution in both training and testing datasets.

genuine_high_usage
estimated_read 
meter_fault 
tamper_suspected 
traiff_mismatch 

3333333333333333333333333333333333333333333333333333333

Feature Pipeline =========================================

model does not understand raw data so we convert numerical columns--missing valuescategorical columns--- 

DOMESTIC,COMMERICAL, AGRICULTURAL 
 category into one hot encoding 


 44444444444444444444444444444444444444444444444444444

BASE LINE MODEL 

LOGISTIC MODEL  accuracy is 0.7991 
 that is bechmark of


then we train the data into another model 

5555555555555555555555555555555555555555555555555555
advanced model 

DEcision tree accuracy is 0.867
random forest=0.884


666666666666666666666666666666666666666666666666666666666
Cross Validation ===========================

why we use cross validation because train once test once give lucky score so i use 5 fold Cross Validation 

where each model train 5 times 
then we come to that  conclusion like 


Random Forest=0.8924 
Decision tree =0.8602 
BaseLine=0.7236 
Svm=0.7943 


so random forest model is winner 

7777777777777777777777777777777777777777777777777777777

Feature Engineering ===================================

Feature 1. 

consumption Ratio = current usage / average usage 

Feature 2. 

Load Factor 

units consumed / Maximum Possible Units  if load factor is greater then 1 so it is physically impossible

Feature 3.

Meter Age =Cycle end date - Instalation date 

Feature Engineering improved model performance from 0.885 to 0.9137 

Step 8888888888888888888888888888888888888888888888888

chamion model selection =============================

then champion Model  a chamion model is that model which win from all the other models  

Random forest is winner model because of it provide confidence based rule and we not use svm model because it does not apply confidence based rule 

step 9 Cost Based Rule ------------------------------

reduce the business cost 

Step 10  Tamper Floor ===========================

tamper _confidence >=0.6  then it tamper suspected 

Step 11 queue generation  ===========================

model take 5000 new readings asign category to each  team 

Step 12 --------=====================================

Screening api 

reading 

featuring enginnering 

champion model 

operating rule 

confidence 

queue 

560 Unit Reading
        │
        ▼
 Cleaned Dataset
        │
        ▼
 Feature Engineering
 ├─ Consumption Ratio = 3.11
 ├─ Load Factor = 0.77
 └─ Meter Age = 6 Years
        │
        ▼
 Random Forest Champion
        │
        ▼
 Predict Class
        │
        ▼
 Confidence Score
        │
        ▼
 Cost Rule Check
 (Tamper Floor = 0.6)
        │
        ▼
 Final Class
 Genuine High Usage
        │
        ▼
 Queue Assignment
 queue_no_action.csv



Queue Assignment kya hai?

Yahan sabse important concept hai.

Model sirf prediction nahi karta.

Prediction ko sahi team ke paas bhejta bhi hai.

"Brain 2 first converts the meter reading into meaningful features, then the Random Forest model predicts the most likely exception category with a confidence score. Business rules validate the prediction, and finally the case is routed to the appropriate operational queue such as metering, vigilance, or no-action for further processing."










Brain 3  



 layer 3 part A 












Step 1 — Clean the complaint text

What it does: Takes a messy raw complaint email and strips away everything that isn't the actual complaint — greetings, sign-offs, signatures, quoted old replies, and even the complaint's own reference number (removed on purpose, so the system learns from real words, not an ID). Extra spacing is also tidied up.

Important keywords: clean_message(), 6 regex patterns — QUOTED_REPLY_PATTERN, GREETING_PATTERN, SIGN_OFF_PATTERN, SIGNATURE_PATTERN, COMPLAINT_REFERENCE_PATTERN, WHITESPACE_PATTERN. Result: shortest cleaned message = 93 characters (nothing emptied out).

Step 2 — Classify topic and urgency

What it does: Looks at the cleaned text and decides two things: what the complaint is about (category) and how urgent it is. Cleaning is built in as the pipeline's first step, so live customer messages get treated exactly like training data.

Important keywords: build_text_pipeline(), category classifier, urgency classifier, weighted words/word-pairs, stratified split. Result: category accuracy 0.938, urgency accuracy 0.815.

Step 3 — Check account/meter numbers against records

What it does: Pulls out any account number or meter serial number the customer mentioned, and checks it against the company's connection register (read once, not repeatedly). Flags two kinds of problems: an account number that doesn't exist (likely a typo), or a meter serial registered to someone else's account (more serious — possible wiring error or theft).

Important keywords: check_against_connection_register(), unknown_account, serial_on_another_account, connection_register. Result: 1,116 faults found out of 5,000 messages.

Step 4 — Read the tone (first use of AI)

What it does: Asks the Gemini AI model to judge the emotional tone of the complaint — calm, frustrated, or angry — and requires it to quote the exact words as proof. No fallback guessing; a badly formatted AI answer raises an error instead.

Important keywords: read_tone(), Gemini / LLM, evidence-based output, no keyword fallback.

Step 5 — Decide whether to escalate

What it does: Combines three separate signals — how old the complaint is, how urgent its category is, and its tone — and only escalates the complaint to a supervisor if two or more of these signals are true at once. A single signal alone is never enough.

Important keywords: decide_escalation(), age signal, urgency signal, tone signal, multi-signal rule (≥2 of 3). Result: 20 complaints checked, 3 escalated.

Step 6 — Summarise long conversations (no AI involved)

What it does: Breaks a long complaint thread into sentences, drops tiny fragments (like a bare "Thanks"), scores each sentence's importance using a self-built attention technique, then picks the top sentences and shows them back in their original order — so nothing is reworded or invented.

Important keywords: split_sentences(), sentence_matrix(), score_sentences(), attention mechanism (softmax_rows, attention_weights, scaled_dot_product_attention), extractive summary. Result: 600/600 threads summarised.




"Attention mechanism decide karta hai ki ek lambi conversation mein kaunsa sentence sabse zyada 'important' hai, doosre sentences ke context ko dekh kar — jaise ek sentence baar-baar doosre sentences se related ho to uska score high hoga. Maine ise scratch se likha, taaki mechanism (softmax, scaling, weighted combination) poori tarah samajh sake, aur use extractive summarization ke liye reuse kiya — koi AI/LLM involve kiye bina, taaki summary mein kuch bhi invent na ho."









 layer 3 part B












tep 1 — Load only the valid tariff documents

What it does: Reads the 12 tariff order PDFs, but only the ones listed in a manifest file (which also tells the system the exact date range each document was valid for). If a PDF can't be read properly (for example, a scanned image with no real text), the system raises an error instead of quietly storing a blank document.

Important keywords: load_tariff_orders(), manifest, effective_from / effective_to, UnreadableOrder.

Step 2 — Cut each document into chunks

What it does: Breaks each tariff document into smaller overlapping pieces (chunks), so that a rate and its related condition don't get accidentally split apart at a cut point. Each chunk is also tagged with which document, which category, which date range, and which section heading it belongs to — and if a chunk doesn't have its own heading, it borrows the heading from the chunk before it.

Important keywords: split_into_chunks(), overlap, chunk_metadata(), section heading carry-forward. Result: 12 documents → 84 chunks, none left without a section.

Step 3 — Turn chunks into searchable vectors

What it does: Converts each text chunk into a list of numbers (an embedding) using an embedding model, and stores all 84 of them in a vector database. The same embedding model must always be used both to build this store and to search it later — otherwise the numbers wouldn't mean the same thing.

Important keywords: load_embedder(), build_tariff_store(), ChromaDB, embeddings, distance measure. Note: without any extra filtering, a single question can pull in chunks from 5 different documents, 3 of which belong to the wrong category — this is the exact problem Step 4 fixes.

Step 4 — Decide which ONE document actually applies

What it does: Given a customer's category and billing month, this step works out exactly which one tariff document was legally in force at that time — because the 12 documents' date ranges are designed to cover the calendar with no gaps and no overlaps. If no document covers that period at all, the question is refused rather than answered from an outdated document.

Important keywords: order_in_force(), category + billing_period, NoOrderInForce. Example: domestic category + September 2024 → only one specific document qualifies; domestic + January 2019 → no document covers it, so it's refused.

Step 5 — Search only inside the correct document

What it does: Runs the actual similarity search for the question, but applies the "which document is valid" filter inside the vector database search itself — not as an afterthought on the results. This matters because filtering after pulling the top results could leave zero matching chunks from the right document.

Important keywords: search_with_filter(), filter-inside-the-store (not after).

Step 6 — Let the AI draft an answer, but only from what was retrieved

What it does: Hands the AI model every retrieved chunk, along with its source document name, section, and date range, and asks it to answer using only that information. If nothing relevant was retrieved at all, the AI is never even asked — the system immediately returns a "cannot answer" response instead of risking an invented one.

Important keywords: build_answer_prompt(), grounded answer, UngroundedAnswer (when nothing is retrieved).

Step 7 — Double-check every source the AI mentions

What it does: Verifies that every citation the AI's answer refers to — both inside the answer text and in a separate citation list — actually matches one of the chunks that was really handed to it. If the AI names a source that wasn't actually given to it (a hallucinated citation), the answer is rejected.

Important keywords: check_citations(), double verification (text + citation field), UngroundedAnswer. Result: 5 questions asked, 5 answered, 0 refused.

















Layer 4: The AI Assistant — step by step

When a customer asks a question, it goes through 7 steps (a LangGraph workflow), using 4 tools that connect back to Layers 1, 2 and 3.

Step 0 — Security checks before anything starts What it does: Before the question even reaches the assistant, it passes through several checks: only approved websites can call it, there's a limit on how many requests come in per minute, the customer must be logged in with a valid token, and the question's format is validated. If the AI model itself isn't reachable, the system says so clearly rather than failing silently.

Important keywords: CORS, rate limit (429), login token / JWT (401), input validation (422), model unavailable (503).

Step 1 — Triage What it does: Reads the customer's question and works out its topic and urgency, using the same classifiers built in Layer 3. If the question is empty, it's politely refused right here, and nothing further runs.

Important keywords: triage, category + urgency (from Layer 3), early exit on empty question.

Step 2 — Plan What it does: The AI decides which of the 4 available tools it needs to answer the question, and what information (arguments) to pass to each one. It only knows about tools that are properly listed and described — it can't invent a tool that doesn't exist.

Important keywords: Planner, tool catalogue, 4 tools: look_up_reading, calculate_bill, predict_reading_exception, search_tariff_order.

Step 3 — Run the tools What it does: Actually calls the tools the AI planned to use. Each tool wraps a part of the system already built in earlier layers: looking up a reading from the database, calculating a bill exactly as Layer 1 would, checking if a reading looks suspicious (Layer 2), or searching the correct tariff document (Layer 3). If the AI's plan names a tool that doesn't exist, nothing runs at all — it's blocked immediately rather than guessed at.

Important keywords: tool execution, allow-list, "unknown tool → nothing runs", errors recorded but the process continues.

Step 4 — Draft an answer What it does: The AI writes a first draft of the reply, but strictly using only the results that came back from the tools — it cannot add outside information or guesses.

Important keywords: Resolver, draft answer, tool-results-only.

Step 5 — Critique the draft What it does: A second AI check reviews the draft. It is only allowed to say "this is not okay" (veto) — it is never allowed to rewrite or improve the answer itself.

Important keywords: Critic, veto-only, no rewriting.

Step 6 — The approval gate (plain code, not AI) What it does: Before anything is sent to the customer, a code-based safety check decides whether the reply can go out. It blocks the reply if the tool found a legally serious issue (like suspected tampering), if the critic vetoed the draft, or if the draft came back empty. Importantly, this check never reads the actual wording of the reply — it only looks at the facts the process already established.

Important keywords: approval gate, held reply, "never reads the wording", legally serious cases.

Step 7 — Final response (or hold for a human) What it does: If the gate passes everything, the AI writes the final reply in plain, simple words. If the gate blocked it, the conversation is saved and paused, and the customer gets a polite "this is being reviewed" message. Only an inspector can approve it — and when they do, the conversation continues from exactly where it stopped, instead of starting over (which could give a different answer than the one approved).

Important keywords: Responder, saved/paused conversation, inspector-only release, continues (doesn't restart).