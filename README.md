<div align="center">

# ⚡ Voltora AI
### Powering the Future of Intelligent Electricity Utilities

**Smart Billing · Predictive Intelligence · Agentic Automation**

![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python)
![FastAPI](https://img.shields.io/badge/API-FastAPI-009688?logo=fastapi)
![Streamlit](https://img.shields.io/badge/UI-Streamlit-FF4B4B?logo=streamlit)
![LangGraph](https://img.shields.io/badge/Agentic_AI-LangGraph-green)
![Gemini](https://img.shields.io/badge/LLM-Google_Gemini-blue?logo=google)
![ML](https://img.shields.io/badge/ML-scikit--learn-orange?logo=scikitlearn)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57?logo=sqlite)
![API](https://img.shields.io/badge/REST_Endpoints-12-teal)

[Business Pitch](#-the-pitch) · [Architecture](#-system-architecture) · [API Reference](#-api-reference) · [Setup](#-getting-started) · [Screenshots](#-output-screenshots)

</div>

## 🦈 The Pitch

Imagine a utility that receives thousands of meter readings, struggles to distinguish legitimate high consumption from meter faults, and spends valuable staff time resolving billing disputes. Every avoidable manual review costs money; every incorrect bill risks customer trust.

**Voltora AI turns electricity readings into actionable decisions.** It combines a deterministic tariff engine, predictive machine learning and a grounded AI assistant in one role-based workspace. Consumers receive billing support; inspectors receive prioritized investigation workflows and retain control of sensitive decisions.

**The vision:** help electricity distribution companies reduce avoidable operating costs, improve billing quality and scale customer support without scaling manual workload at the same rate.

## 🎯 Real-world problem and solution

| Problem | Voltora solution | Potential business impact |
|---|---|---|
| Incorrect or implausible readings | Validation and tariff-based billing | Less rework and fewer disputes |
| Manual exception triage | ML classification and queue routing | Better allocation of inspector time |
| Complex tariff documents | Retrieval-grounded AI assistant | Faster access to relevant policy |
| Sensitive allegations | Human review before release | Reduced risk of premature accusations |
| Fragmented workflows | Unified REST API and dashboard | Improved operational visibility |

## 📌 Overview

Voltora AI is an electricity utility decision-support prototype (internally named MeterMind). It supports domestic, commercial and agricultural billing, exception screening, complaint intelligence, tariff retrieval and human-in-the-loop assistance. It is not an autonomous enforcement or certified billing system; configured tariffs and decisions require utility validation.

## ✨ Key features

- **Smart billing:** category-specific slab calculations, fixed charges, duty, subsidies and reading validation.
- **Predictive ML:** five exception classes and investigation queue routing using trained artifacts.
- **Complaint intelligence:** category and urgency classification, message analysis and escalation support in the backend modules.
- **Agentic orchestration:** LangGraph workflow with Gemini and tool-based planning.
- **RAG knowledge base:** tariff PDF extraction, semantic retrieval and grounded answers.
- **Human-in-the-loop:** inspector case transitions and held assistant response release.
- **Role-based access:** consumer and inspector workspaces; JWT authentication and password hashing.
- **Persistence:** SQLite readings, assistant checkpoints and V3 account storage; case audit records.
- **Interactive dashboard:** reading management, billing, screening, chat, analytics and CSV export.
- **REST API:** twelve operations exposed through FastAPI and Swagger.

## 💼 Business model and growth strategy

Potential customers include electricity distribution companies, municipal utilities, metering service providers and utility software integrators.

| Proposed revenue stream | Commercial approach |
|---|---|
| SaaS subscription | Monthly fee per utility or active meter band |
| Enterprise licensing | Annual contract with integration and support |
| Implementation services | One-time onboarding, tariff configuration and training |
| Premium analytics | Optional monitoring and reporting modules |

**Go-to-market:** begin with a controlled pilot using sanitized historical data; compare billing corrections, review time and escalation quality against the existing process; expand to more divisions only after validation. Integrate with authorized billing and meter systems through APIs.

### Illustrative ROI (not actual revenue or measured savings)

Assume 100,000 readings/month, 5% requiring manual review, 40% of those reviews safely avoided, and ₹30 marginal cost per review. Estimated avoided review cost = 100,000 × 5% × 40% × ₹30 = **₹60,000/month**. At an assumed ₹25,000 monthly subscription and ₹10,000 additional operating cost, illustrative customer net savings = **₹25,000/month** or ₹3 lakh/year before taxes and one-time integration costs. Actual savings depend on validation, staffing and adoption; avoided reviews must not compromise safety or accuracy.

For the vendor, ten customers at the illustrative ₹25,000/month price would generate ₹2.5 lakh monthly recurring revenue (₹30 lakh annualized), before hosting, sales, support, taxes and other expenses. Revenue is not profit; no customers or commercial traction are claimed.

### Competitive positioning and success metrics

The proposed differentiation is a unified billing, ML and grounded-assistance workflow with human oversight, rather than a standalone chatbot. Pilot KPIs: billing correction rate, review minutes per case, false-positive/false-negative rates, resolution time, grounded answer quality, cost per reading and customer satisfaction. Commercial milestones: validated pilot → paid rollout → multi-division integration → recurring enterprise contracts.

## 🏗️ System architecture

```mermaid
flowchart TD
    A[Consumer and inspector] --> B[Streamlit dashboard]
    B <-->|REST and JWT| C[FastAPI service]
    C --> D[Reading validation and tariff engine]
    C --> E[ML exception screening]
    C --> F[LangGraph assistant]
    G[Tariff PDFs] --> H[Chunking and embeddings]
    H --> I[ChromaDB]
    I --> F
    J[Google Gemini] --> F
    K[Reading datasets] --> L[Feature engineering and trained models]
    L --> E
    E --> M[Investigation queues]
    F --> N[Inspector review and release]
    D --> O[SQLite and audit records]
    N --> O
    C <--> O
```

## 🤖 Machine learning and evaluation

The exception pipeline compares baseline, decision tree, random forest and support vector models. Its five labels are `genuine_high_usage`, `estimated_read`, `meter_fault`, `tamper_suspected` and `tariff_mismatch`. A suspected exception is not proof of wrongdoing.

| Recorded metric | Result | Source |
|---|---:|---|
| Baseline exception accuracy | 99.73% | `output/baseline_scores.json` |
| Baseline macro F1 | 0.9947 | Same report |
| Decision tree five-fold accuracy | 100% in recorded folds | `output/cross_validation.csv` |
| Random forest five-fold accuracy | 100% in recorded folds | Same report |
| Complaint category score | 1.000 | `output/complaint_scores.json` |
| Complaint urgency score | 0.892 | Same report |

These are supplied project report values, not independently reproduced results or real-world guarantees. Very high scores warrant leakage checks, independent utility datasets, temporal validation and drift monitoring before production use.

## 🧠 Agentic AI and RAG

Tariff documents are chunked, embedded using `all-MiniLM-L6-v2` and searched through ChromaDB. The assistant uses retrieved tariff context and tools within a LangGraph workflow. Sensitive outputs can be held for inspector review. The existing release API accepts a thread ID; the frontend does not imply an automatic pending-thread inbox or synchronized consumer notification.

## 🔌 API reference

Base URL: `http://127.0.0.1:8000/api/v1` · Swagger: `http://127.0.0.1:8000/docs`

| # | Method | Endpoint (relative to base) | Purpose and result | Workspace |
|---:|---|---|---|---|
| 1 | GET | `/health` | Check service availability | System health |
| 2 | POST | `/readings` | Submit reading; validate and calculate bill | Meter readings |
| 3 | GET | `/readings` | Paginated reading history and billing records | Overview |
| 4 | GET | `/readings/{reading_identifier}` | Retrieve individual reading and bill | Find reading |
| 5 | PUT | `/readings/{reading_identifier}` | Replace complete reading and recalculate | Inspector management |
| 6 | DELETE | `/readings/{reading_identifier}` | Remove a reading; success returns 204 | Inspector management |
| 7 | PATCH | `/readings/{reading_identifier}/status` | Validate and update investigation status | Inspector cases |
| 8 | POST | `/accounts` | Register consumer or authorized inspector | Signup |
| 9 | POST | `/accounts/login` | Verify credentials and return JWT and role | Sign in |
| 10 | POST | `/screening` | Predict exception and return routing information | ML screening |
| 11 | POST | `/assistant/questions` | Run assistant workflow and return answer or held state | AI assistant |
| 12 | POST | `/assistant/threads/{thread_id}/release` | Release a held response after authorized review | Inspector approvals |

Protected requests use `Authorization: Bearer <access_token>`. Consult Swagger for exact request schemas, required fields and response types. Common responses include 200 success, 201 creation, 204 deletion, 401 invalid credentials/token, 403 forbidden, 404 not found, 409 conflict and 422 validation error. The original backend does not enforce ownership on every reading route; UI role restrictions alone are not authorization.

## 🛠️ Technology stack

| Layer | Technologies |
|---|---|
| Language and data | Python, Pandas, NumPy |
| ML | scikit-learn, Joblib |
| Agentic AI | LangGraph, Google Gemini |
| Retrieval | ChromaDB, Sentence Transformers, PDF processing |
| API | FastAPI, Uvicorn, Pydantic, JWT |
| UI | Streamlit, Requests |
| Storage | SQLite, SQLAlchemy, checkpointing |
| Testing | Pytest |

## 📂 Project structure

```text
Voltora-AI/
├── app.py                     # Streamlit frontend (V3)
├── api_client.py
├── run_backend.py
├── requirements.txt
├── requirements-ui.txt
├── .streamlit/config.toml
├── config/constants.py
├── metermind/
│   ├── api/routers/           # Accounts, readings, screening, assistant
│   ├── assistant/
│   ├── core/
│   ├── data_access/
│   ├── exception_models/
│   ├── message_intelligence/
│   └── retrieval/
├── artifacts/                 # Approved trained model files
├── data/                      # Approved demo datasets and tariff documents
├── database/                  # Local runtime storage
├── processed_data/
├── output/                    # Operating rule and evaluation reports
├── pytest/tests.py
├── scripts/
├── screenshots/
├── .gitignore
└── README.md
```

## 🚀 Getting started

```bash
git clone https://github.com/yashpandey1234/Voltora-AI.git
cd Voltora-AI
python -m venv .venv
```

Windows PowerShell: `.\.venv\Scripts\Activate.ps1`  
Linux/macOS: `source .venv/bin/activate`

```bash
python -m pip install -r requirements.txt
python -m pip install -r requirements-ui.txt
```

Create a local `.env` (never commit it):

```dotenv
GEMINI_API_KEY=your_api_key
GEMINI_MODEL=your_supported_model
METERMIND_TOKEN_SECRET=your_long_random_secret
METERMIND_INSPECTOR_CODE=your_private_invitation_code
```

The setup assumes the V3 frontend/backend patch is applied and approved model artifacts, screening data, operating rule and tariff index are available. Runtime databases and sensitive datasets are excluded from Git; provision them locally using the original project pipeline and authorized demo inputs. A fresh clone is not guaranteed to be a complete runnable dataset distribution.

Terminal 1:

```bash
python -m uvicorn run_backend:app --host 127.0.0.1 --port 8000
```

Terminal 2 (same environment):

```bash
python -m streamlit run app.py
```

Dashboard: http://localhost:8501 · API docs: http://127.0.0.1:8000/docs

Register a demo consumer and an inspector using the private invitation code. Submit a reading, inspect the bill, run screening, ask a tariff question, then demonstrate case management and held-response release with the inspector account. Use disposable synthetic records for deletion tests.

## 🧪 Testing

```bash
python -m pytest pytest/tests.py -v
```

Verify the test suite against the current V3 changes, including account persistence across restarts, invalid credentials, invalid invitations, role enforcement, all twelve API operations and grounded assistant responses. No new end-to-end test run is claimed here.

## ☁️ Deployment strategy

For a lightweight hosted demo, separate Streamlit from the FastAPI service and configure `METERMIND_API_URL` with the backend HTTPS base URL. Benchmark model and embedding memory before choosing a host. Free-tier resources and persistent storage are not guaranteed. Use durable storage, secrets management and authorized demo data.

## 🔐 Security and responsible use

Use only sanitized and authorized data and documents. Never commit credentials, account databases, logs, chat caches or private customer records. Rotate any previously exposed credentials. Review backend ownership checks, CRUD authorization, JWT signing secrets, rate limiting and inspector provisioning before public deployment. Tariff and ML outputs require validation; human review must precede sensitive enforcement decisions.

## 🔮 Future enhancements

- Authorized smart-meter and enterprise billing integrations.
- Independent model validation, calibration and drift monitoring.
- Persistent cloud database and improved role/ownership enforcement.
- Inspector approval inbox and consumer notification synchronization.
- Containerization, CI/CD, observability and load testing.
- Multilingual consumer assistance and validated tariff updates.

## 👨‍💻 Repository

[Voltora AI on GitHub](https://github.com/yashpandey1234/Voltora-AI)

**Voltora AI — From meter readings to meaningful business decisions.**

## 📸 Output screenshots

Add your actual application captures under `screenshots/` using the filenames below. The links become visible images when the corresponding files are committed. No mockups are presented as actual output.

### 01. MeterMind AI – User Registration & Authentication UI

[![Login and role selection](screenshots/v1.png)](screenshots/v1.png)

### 02. Inspector signin

[![Consumer signup](screenshots/v2.png)](screenshots/v2.png)

### 03. MeterMind AI – Inspector Dashboard Overview

[![Inspector signup](screenshots/v3.png)](screenshots/v3.png)

### 04. MeterMind AI - All inspected list

[![Consumer dashboard](screenshots/v4.png)](screenshots/v4.png)

### 05. MeterMind AI – Meter Reading Submission UI

[![Meter reading submission and bill](screenshots/v5.png)](screenshots/v5.png)

### 06. MeterMind AI – Meter Reading Lookup UI

[![Reading history and search](screenshots/v6.png)](screenshots/v6.png)

### 07. MeterMind AI – Meter Reading Update Interface

[![Inspector dashboard](screenshots/v7.png)](screenshots/v7.png)

### 08. MeterMind AI – Meter Reading Deletion Interface

[![Replace reading](screenshots/v8.png)](screenshots/v8.png)

### 09. MeterMind AI – ML-Based Consumption Anomaly Detection

[![Delete reading](screenshots/v9.png)](screenshots/v9.png)

### 10. MeterMind AI – AI-Powered Electricity Billing Assistant

[![ML exception screening](screenshots/v10.png)](screenshots/v10.png)

### 11. MeterMind AI – Electricity Inspection Case Management

[![Case management](screenshots/v11.png)](screenshots/v11.png)

### 12. MeterMind AI – AI Assistant Response Approval UI

[![AI assistant](screenshots/v12.png)](screenshots/v12.png)

### 13. MeterMind AI – Swagger API Documentation Dashboard

[![Held response](screenshots/v13.png)](screenshots/v13.png)

### 14. MeterMind AI – Backend API Endpoints & Schema Documentation

[![Inspector release](screenshots/v14.png)](screenshots/v14.png)



