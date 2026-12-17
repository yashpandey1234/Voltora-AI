
  "domestic": 100.0,
    "commercial": 0.0,
    "agricultural": 3000.0, teen category 

ml model predict 5 things

meter fault
tamper suspected 
traiff mismatch
genuine high usage
estimated read



"The MeterMind API is the interface that exposes the whole MeterMind platform to users and other applications."
" It is built using FastAPI. It validates request data using Pydantic, authenticates users using JWT, checks user roles, applies CORS and rate limiting, logs requests,"
" and then routes the request to "
"the correct business logic such as the billing engine, database, ML screening model, or LangGraph assistant. The important design point is that the API does not duplicate domain logic. "
"For example, it never calculates a bill itself; it calls the existing billing engine, so every part of the platform returns the same result."


“CORS stands for Cross-Origin Resource Sharing. In MeterMind, it is used to control which frontend origins are allowed to access the FastAPI backend from a browser. 
Instead of allowing every website, we use an allow-list of trusted origins.”



Run application_factory.py
          ↓
build_application()
          ↓
Create FastAPI app
          ↓
Create /health route
          ↓
Choose repository
     ↙              ↘
Database path       No path
    ↓                  ↓
SQLRepository      InMemoryRepository
          ↓
Attach routers
          ↓
 ┌──────────────────────┐
 │ Readings             │
 │ User Accounts        │
 │ ML Screening         │
 │ AI Assistant         │
 └──────────────────────┘
          ↓
Add middleware
          ↓
Logging + Rate limit + CORS
          ↓
Return complete app
          ↓
Uvicorn
          ↓
Port 8000
          ↓
MeterMind API running

"application_factory.py is the central application builder for MeterMind. build_application() creates the FastAPI app, adds the health endpoint, chooses either the SQL or in-memory reading repository, attaches the readings, account, screening, and assistant routers, adds request logging, rate limiting, and CORS, and returns the complete application. When the file runs directly, Uvicorn starts that application on port 8000. The key design point is that this file assembles the service but does not duplicate billing, ML, or assistant business logic."



"middleware.py provides common request-level controls for the MeterMind API. It logs incoming requests and their results, applies a fixed-window rate limit to prevent excessive calls, and configures CORS so only approved browser origins can access the API. Instead of repeating these checks in every endpoint, middleware applies them centrally across the FastAPI application."

access_control.py
Creates and checks  login   tokens  (JWT),  and defines the security    rules   for "must   be  logged  in" and "must   be  an  inspector"


"routers/user_accounts.py handles user registration and login for MeterMind. It creates accounts, verifies passwords, and issues JWT tokens containing the user's identity and role. Other routes then use that token to check whether the user is simply signed in or has a privileged role such as inspector. It does not perform billing or ML; its job is account and authentication management."



            FastAPI Application
                    ↓
     ┌──────────────┼──────────────┐
     ↓              ↓              ↓
 readings       screening      assistant
 router           router         router
     ↓              ↓              ↓
 Billing            ML           LangGraph

ROUTERS
= individual API sections

application_factory.py
= joins all routers together

“Routers organize MeterMind's API endpoints. Each router handles one area, such as readings, accounts, ML screening, or the AI assistant. The router receives the HTTP request, validates or authorizes it as needed, calls the appropriate business logic, and returns the HTTP response. The application factory then combines all these routers into one FastAPI application.”


*****************************************************************************************************************
metermind/exception_models/ package.folder

Clean meter-reading data
        ↓
Prepare features
        ↓
Train different ML models
        ↓
Compare them
        ↓
Choose the best model
        ↓
Apply cost-based safety rules
        ↓
Predict 1 of 5 reading classes
        ↓
Send reading to the correct team/queue

********************************************************************************************************************

1. genuine_high_usage
2. estimated_read
3. meter_fault
4. tamper_suspected
5. tariff_mismatch

*********************************************************************************************************

MODELLING_NUMBER_COLUMNS = (
    "sanctioned_load_kw",
    "cycle_days",
    "units_consumed",
    "twelve_month_average_units",
    "same_month_last_year_units",
    "consecutive_estimated_reads",
    "days_since_actual_read",
    "neighbourhood_average_units",
    "arrears_inr",
    "payment_defaults_last_year",
)

MODELLING_CATEGORY_COLUMNS = (
    "consumer_category",
    "division",
    "read_type",
    "seal_check_result",
    "meter_make",
)


Creates 3 extra useful features:

consumption_ratio_to_average
load_factor
meter_age_years

investigation.py

genuine_high_usage
        ↓
queue_no_action

estimated_read
        ↓
queue_meter_reading

meter_fault
        ↓
queue_metering

tamper_suspected
        ↓
queue_vigilance

tariff_mismatch
        ↓
queue_billing

“The exception_models package is the Machine Learning part of MeterMind. It prepares the reading features, trains and compares different models, performs cross-validation, adds engineered features, selects the champion Random Forest, applies the cost-based operating rule such as the 0.6 tamper confidence floor, and then classifies each reading into one of five exception classes. Finally, those predictions are turned into work queues for the appropriate operations team.”

*****************************************************************************************************************

The message_intelligence/ folder belongs mainly to Layer 3: Smart Reading.

Its purpose is to understand customer complaints and conversations so the grievance team does not have to manually read every message.


“The message_intelligence folder mainly belongs to Layer 3, Smart Reading. Its job is to process customer complaints. It cleans raw messages, classifies their category and urgency, extracts and checks account and meter references, uses attention for extractive thread summarisation, uses the LLM to read tone, processes messages safely in batches, and combines age, urgency and tone to decide escalation. Some reusable parts, especially the complaint classifiers and LLM client, are later reused by the Layer 4 AI Assistant.”



metermind/message_intelligence/
attention.py

"I implemented scaled dot-product attention from scratch using NumPy. First, I calculate query-key similarity using QKᵀ. I scale those scores by the square root of the key dimension to prevent very large dot products from making softmax too sharp. Then I apply a numerically stable row-wise softmax to get attention weights that sum to one. Finally, I multiply those weights by the values to get the attention output. In MeterMind, this mechanism is reused to score sentences for extractive complaint-thread summarization, so important original sentences can be selected without asking an LLM to generate a new summary."

text_cleaning.py
Strips  the junk    out of  a   raw complaint   message —   quoted  replies,    "Dear   Sir"    greetings,  sign-offs,  signatures  —   leaving just    the real
complaint.


complaint_classifier.py
Trains  two ML  models  on  the cleaned text:   one guesses what    the complaint   is  about,  one guesses how urgent  it  is.


thread_summary.py
Picks   out the most    important   sentences   from    a   long    back-and-forth  conversation    thread, to  make    a   short   summary —   without inventing
anything.

batchpipeline.py

"run_batch() makes batch processing fault-tolerant. It processes every message independently, catches individual failures, records them as MessageFailure objects and writes them to a failure CSV, so one bad complaint never stops the rest of the corpus from being processed."

escalation.py 

Customer Complaint
       ↓
Calculate complaint age
       ↓
Predict urgency using ML model
       ↓
Read tone using LLM
       ↓
Check 3 escalation signals
       │
       ├── Complaint waiting too long? age
       ├── Urgency is high enough? urgency 
       └── Tone is serious enough? tone angry/calm/frusted
       ↓
How many signals fired?
       ↓
Enough signals?
    ↙       ↘
  YES        NO
   ↓          ↓
Escalate    Normal handling

This file combines rule-based complaint age, ML-predicted urgency, and LLM-read tone to decide whether a complaint needs escalation, and it requires the configured number of signals instead of escalating on one signal alone.
*******************************************************
Customer complaint
       ↓
message_intelligence/
       ↓
Clean the text
       ↓
Understand category + urgency
       ↓
Check account / meter references
       ↓
Read tone
       ↓
Decide escalation
       ↓
Summarise long conversations
       ↓
Useful information for grievance team

***********************************************************************************************************
traiff rag part 

The manifest tells MeterMind:

Document: FY2024-25-LT1
Category: domestic
Effective from: 2024-04
Effective to: 2025-03
The tariff order manifest is the catalogue of the tariff documents. It stores metadata such as the tariff order, connection category, and effective date range. MeterMind uses this metadata through order_in_force() to select the exact tariff order that was valid for a customer's category and billing period. Only after that does semantic search and RAG happen. If no order covers that period, the system refuses instead of answering from an outdated document.”



grounded answer.py

This module is the grounding and citation-validation layer of my RAG pipeline. It retrieves tariff chunks from ChromaDB, builds a prompt containing only those extracts, asks the LLM to answer using them, and then validates every citation against the chunks that were actually provided. If nothing was retrieved, the extracts don't answer the question, the LLM fails, or it cites a chunk it was never given, the system refuses the answer instead of hallucinating.”

filtered search.py

“This module makes the RAG system time-aware and category-aware. order_in_force() first uses the manifest, consumer category and billing period to identify the exact tariff order that governed the bill. filtered_search() then applies that order ID as a metadata filter inside ChromaDB before semantic search. The retrieved chunks go to the grounded-answer module, and the LLM answers only from those chunks. If no tariff order applies, the system raises NoOrderInForce instead of guessing from an old document.”



**************************************************************************************************************

metermind/assistant/
**********************
state.py

"state.py defines the assistant's LangGraph state as a TypedDict. Each node returns only the keys it changes. Most channels are overwritten with their latest value, but steps and tool_calls are annotated with operator.add as a reducer, so they accumulate into an audit trail instead of being replaced. new_assistant_state() creates a clean, unfinished starting state with every channel declared, because LangGraph discards keys that aren't in the schema."
**************
tools.py 

                Customer question
                       ↓
                    Planner
                       ↓
               Which tool do I need?
                       ↓
     ┌─────────────────┼──────────────────┐
     ↓                 ↓                  ↓
Look up reading   Calculate bill    Predict exception
     │                 │                  │
 Database          Layer 1            Layer 2
                                         │
                       +-----------------+
                       ↓
                Search tariff order
                       ↓
                 Layer 3 RAG

Normal Python function
        ↓
@tool
        ↓
LangChain Tool
        ↓
Planner can see:
- tool name
- description
- arguments
- validation schema



The docstring tells the Planner exactly that:

use this when a question refers to a reading that has already been submitted or billed and its reading ID is known.

The docstring is important because the Planner sees it when deciding which tool to call.

================================

This is the allow-list/catalogue of tools available to your Layer 4 assistant.

READING_TOOLS = [
    look_up_reading,
    calculate_bill,
    predict_reading_exception,
    search_tariff_order
]
=====================================
What is the role of the docstrings?
Use this to answer "how much would this cost"..."""

That isn't only documentation for humans.

The Planner's TOOL_CATALOGUE is built from these tool definitions, so descriptions help the LLM decide:

"When should I use this tool?"

"tools.py is the controlled bridge between the LangGraph assistant and the earlier MeterMind layers. It exposes exactly four LangChain tools, each with a Pydantic argument schema and a description the Planner can use. look_up_reading reads a stored reading; calculate_bill delegates to Layer 1's exact billing function; predict_reading_exception runs the Layer 2 champion model under its saved operating rule and returns the final class plus historical precision; and search_tariff_order calls Layer 3's order-in-force filtered ChromaDB search. Expensive resources such as the database, champion model, report, embedder, vector collection and manifest are lazily opened once and cached. The READING_TOOLS list is also the allow-list, so a Planner cannot execute capabilities that were never explicitly exposed."

“In my implementation, LangGraph controls the workflow but does not itself choose the business tool. The Planner LLM is shown a catalogue generated from the four permitted tools, including their names, descriptions and argument schemas. The Planner returns a structured plan containing tool names and arguments. LangGraph then routes that state to the run_tools node. run_tools first validates the complete plan against the READING_TOOLS allow-list, so if even one tool name is unknown, nothing executes. For a valid plan, it finds the corresponding LangChain tool and calls tool.invoke(arguments). Pydantic validates the arguments before the underlying Python function runs. The tool then delegates to the existing Layer 1, 2 or 3 logic. The result, arguments and tool name are saved in the accumulating tool_calls state. The Resolver drafts only from those results, and the code-based approval gate can still hold the run based on the facts returned by the tools. So the LLM decides what capability it needs, but trusted Python code controls whether and how that capability actually executes.”


================================
Triage understands the question. Planner chooses the action.
The tool is selected dynamically by the Planner LLM, not by LangGraph itself.
============================

             CUSTOMER QUESTION
                    ↓
              LangGraph
                    ↓
        ┌─────────────────────┐
        │      agents.py      │
        │                     │
        │    plan_tools()     │
        │         ↓           │
        │    Planner LLM      │
        │         ↓           │
        │   Tool decide karta │
        └─────────┬───────────┘
                  ↓
             state["plan"]
                  ↓
        ┌─────────────────────┐
        │      nodes.py       │
        │                     │
        │    run_tools()      │
        │         ↓           │
        │ Check allowed tool  │
        └─────────┬───────────┘
                  ↓
        ┌─────────────────────┐
        │      tools.py       │
        │                     │
        │ look_up_reading     │
        │ calculate_bill      │
        │ predict_exception   │
        │ search_tariff_order │
        └─────────┬───────────┘
                  ↓
            tool.invoke()
                  ↓
          ACTUAL TOOL RUNS


TOOL_CATALOGUE basically it extracts 
Tool name
+
What the tool does
+
What arguments it needs


Planner LLM selects the tool dynamically from the question and tool descriptions.

"agents.py contains the four LLM reasoning roles in my assistant. First, it dynamically builds a tool catalogue from the actual LangChain tools. plan_tools sends the customer's question, triage information, consumer context and the catalogue to the Planner LLM, which returns a structured tool plan. After the tools are executed by another node, draft_answer acts as the Resolver and writes a draft using only the tool results. critique_draft acts as a fact-checking Critic and can only veto unsupported claims, never rewrite them. After the deterministic approval gate passes, write_response acts as the Responder and rewrites the approved draft in customer-friendly language without changing any fact or figure. All four roles use the same guarded llm_client and return state updates back to LangGraph."

Resolver creates draft
        ↓
Critic checks draft against tool results
        ↓
Is every fact supported?
     ↙          ↘
   YES           NO
    ↓             ↓
veto = false   veto = true
    ↓             ↓
Continue        HOLD
                  ↓
            Human review

            Suppose the final system includes:

mvp of metermind project

Electricity bill calculation
Suspicious meter-reading detection
RAG-based tariff assistant
Complaint analysis
AI chatbot
Monitoring
Advanced dashboards

nodes.py

"nodes.py contains the deterministic execution nodes of my LangGraph assistant. triage_the_question reuses the complaint category and urgency classifiers to understand the incoming question and exits early if it is empty. run_tools receives the structured plan from the Planner, validates the entire plan against the four allowed READING_TOOLS, then executes each valid tool through tool.invoke() while recording its arguments and results; individual execution failures are captured as data instead of crashing the graph. Finally, approval_gate is a non-LLM safety node. It holds the response if the Critic vetoed it, if any tool returned a legally serious exception class, or if the draft is empty. Only when all three checks pass does the graph continue to the final Responder."



graph.py

                  START
                    ↓
              ┌──────────┐
              │ TRIAGE   │
              └────┬─────┘
                   ↓
             worth_answering
               ↙          ↘
             END        carry_on
                          ↓
                     ┌────────┐
                     │ PLAN   │
                     └───┬────┘
                         ↓
                    still_going
                     ↙       ↘
                   END     carry_on
                              ↓
                         ┌────────┐
                         │ TOOLS  │
                         └───┬────┘
                             ↓
                        still_going
                         ↙       ↘
                       END     carry_on
                                  ↓
                             ┌────────┐
                             │ DRAFT  │
                             └───┬────┘
                                 ↓
                           ┌──────────┐
                           │ CRITIQUE │
                           └────┬─────┘
                                ↓
                            ┌──────┐
                            │ GATE │
                            └───┬──┘
                                ↓
                         ┌────────────┐
                         │ RESPONDER  │
                         └─────┬──────┘
                               ↓
                              END

"graph.py is the orchestration layer of my LangGraph assistant. It creates a StateGraph over AssistantState, registers the seven nodes, makes triage the entry point, and defines the edges between them. After triage, plan, and tools it uses conditional routing so a state that is already finished or refused goes directly to END; otherwise it continues. Draft then flows to critique, critique to the deterministic approval gate, gate to responder, and responder to END. The file does not contain the business or LLM logic itself; it only wires those functions into one controlled workflow."

workflow.py

state.py
   ↓
WHAT information moves?

graph.py
   ↓
WHERE does it move?

workflow.py
   ↓
HOW is the run executed,
saved, paused and resumed?
workflow.py = driver + save system  