# SBI Nudge — Hyper-Personalisation Engine

> 🚀 **Live Demo:** [sbi-nudge.streamlit.app](https://sbi-nudge.streamlit.app/)

An AI-powered financial nudge engine built for the SBI Hackathon. SBI Nudge analyses customer behavioural signals and transaction history to generate hyper-personalised product recommendations, delivered as realistic mobile push notifications.

---

## Overview

SBI Nudge is a Streamlit application that simulates an intelligent nudge pipeline for a bank. Given a customer profile, it runs a three-stage LangGraph agent — profile extraction, RAG-based product matching, and LLM-powered message synthesis — to produce a tailored recommendation shown in a live phone notification preview.

---

## Live Demo

**[Link](https://sbi-nudge.streamlit.app/)**

Select a customer, click **Generate Personalised Nudge**, and watch the three-stage pipeline animate in real time before previewing the generated push notification on a phone mockup.

---

## Features

- **Three-stage agentic pipeline** — Profile Extractor → Vector Matcher → Message Synthesiser, visualised step by step
- **Behavioural analysis** — Flags like `LOW_DIGITAL_ADOPTION`, `HIGH_IDLE_BALANCE`, and `LOW_SAVINGS_RATE` derived from live transaction data
- **RAG product matching** — ChromaDB + Sentence Transformers retrieve the most relevant SBI product from the knowledge base
- **LLM nudge generation** — LangGraph orchestrates a Groq (Llama 3.1) call to write a segment-aware, CTA-driven push notification
- **Phone notification preview** — Output rendered inside a pixel-accurate phone mockup
- **SQLite-backed mock data** — Realistic customer profiles and 25+ transactions per user, seeded automatically on first run

---

## Tech Stack

| Layer | Technology |
|---|---|
| UI | Streamlit |
| Agent orchestration | LangGraph + LangChain |
| LLM inference | Groq — `llama-3.1-8b-instant` |
| Vector store | ChromaDB (persistent) |
| Embeddings | Sentence Transformers (`all-MiniLM-L6-v2`) |
| Database | SQLite via `sqlite3` + Pandas |
| Language | Python 3.10+ |

---

## Project Structure

```
sbi-hackathon/
├── app.py                        # Streamlit UI + pipeline trigger
├── src/
│   ├── nudge_graph.py            # LangGraph state machine (main pipeline)
│   ├── database.py               # SQLite init, get_user_profile, get_user_transactions
│   ├── __init__.py
│   └── agents/
│       ├── behavior_agent.py     # BehaviorAnalysisAgent — flags & spending summary
│       └── knowledge_agent.py    # KnowledgeAgent — ChromaDB RAG wrapper
├── data/
│   ├── sbi_mock_data.db          # Auto-generated SQLite database
│   └── chroma_db/                # Auto-generated ChromaDB vector store
├── knowledge_base/
│   └── sbi_faqs.txt              # SBI product rules indexed into ChromaDB
├── requirements.txt
└── requirements.lock
```

---

## Getting Started

### Prerequisites

- Python 3.10 or higher
- A [Groq API key](https://console.groq.com/) (free tier available)

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/Ronakkkkkkk/sbi-hackathon.git
cd sbi-hackathon

# 2. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt
```

### Environment Variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key_here
```

### Initialise the Database (first run only)

```bash
python src/database.py
```

This creates `data/sbi_mock_data.db` with three demo users and ~75 transactions.

### Run the App

```bash
streamlit run app.py
```

The app will open at `http://localhost:8501`.

---

## How It Works

### Pipeline

```
User selects customer
        │
        ▼
[Node 1] Profile Extractor
   └─ Reads user profile from SQLite (name, age, occupation, digital_adoption_score)
   └─ Derives behavioral flags (e.g. LOW_DIGITAL_ADOPTION)
        │
        ▼
[Node 2] Vector Matcher
   └─ Embeds customer context with Sentence Transformers
   └─ Queries ChromaDB for the closest SBI product rule from sbi_faqs.txt
        │
        ▼
[Node 3] Message Synthesiser
   └─ Sends profile + RAG context to Groq (Llama 3.1 8B)
   └─ Prompt enforces segment-aware messaging (e.g. no senior rates for students)
   └─ Returns a single, CTA-driven push notification string
        │
        ▼
Phone notification preview rendered in Streamlit
```

### Behavioural Flags

| Flag | Trigger Condition |
|---|---|
| `LOW_DIGITAL_ADOPTION` | `digital_adoption_score` ≤ 3 |
| `HIGH_DIGITAL_ADOPTION` | `digital_adoption_score` > 4 |
| `HIGH_IDLE_BALANCE` | `avg_balance` > ₹5,00,000 |
| `LOW_SAVINGS_RATE` | Savings rate < 15% (non-students) |

---

## Demo Customers

| ID | Name | Segment | Avg Balance | Digital Score | Target Product |
|---|---|---|---|---|---|
| 101 | Aarav Sharma | Student | ₹4,500 | 3 | Amrit Kalash FD |
| 102 | Priya Nair | HNI – Software Engineer | ₹1,85,000 | 9 | Nudge Wealth |
| 103 | Rohan Das | Senior Citizen – Retiree | ₹12,00,000 | 2 | Senior Citizen FD |

---

## Dependencies

```
streamlit>=1.35.0
numpy>=2.1.0
pandas>=2.2.2
plotly>=5.22.0
langgraph>=0.0.30
langchain>=0.1.20
langchain-groq>=0.1.3
chromadb>=0.5.0
python-dotenv>=1.0.1
sentence-transformers>=3.0.0
torchvision
protobuf==4.25.3
```

---

## Author

**Ronakkkkkkk** — [@Ronakkkkkkk](https://github.com/Ronakkkkkkk)

---

## Built For

SBI Hackathon — exploring generative AI and agentic pipelines for hyper-personalised customer engagement in banking.
