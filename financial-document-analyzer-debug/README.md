# Financial Document Analyzer

A comprehensive AI-powered financial document analysis system built with CrewAI multi-agent architecture, FastAPI, SQLite, and Celery for background processing.

## Table of Contents
1. [Project Overview](#project-overview)
2. [Bugs Found and Fixed](#bugs-found-and-fixed)
3. [Prompt Improvements](#prompt-improvements)
4. [Architecture](#architecture)
5. [Setup Instructions](#setup-instructions)
6. [API Documentation](#api-documentation)
7. [Database Schema](#database-schema)
8. [Queue Worker Model](#queue-worker-model)
9. [Future Improvements](#future-improvements)

---

## Project Overview

This is a production-ready financial document analyzer that:

- **Processes PDF financial documents** using AI-powered multi-agent Crew system
- **Extracts financial metrics** (revenue, profits, cash flow, etc.)
- **Analyzes financial performance** with structured JSON output
- **Assesses risks** based on actual document data
- **Stores analysis history** in SQLite database
- **Handles concurrent requests** using Redis and Celery

### Key Features

- Multi-agent CrewAI architecture with 3 specialized agents
- Background task processing for long-running analyses
- RESTful API with FastAPI
- SQLite database for persistent storage
- Celery worker for async task processing

---

## Bugs Found and Fixed

### Phase 1 - Deterministic Bugs

| # | Bug | Location | Fix Applied |
|---|-----|----------|-------------|
| 1 | **Undefined LLM** | `agents.py` | Changed `llm = llm` to proper ChatOpenAI initialization with model="gpt-4o-mini" and temperature=0.3 |
| 2 | **Invalid tool binding** | `agents.py` | Changed `tool=` to `tools=[...]` in all Agent definitions |
| 3 | **Broken PDF loader** | `tools.py` | Replaced `Pdf()` with `PyPDFLoader` from `langchain_community`, added proper error handling |
| 4 | **Async without await** | `tools.py` | Converted async methods to static methods, removed improper async |
| 5 | **Variable shadowing** | `main.py` | Renamed function to avoid conflict with Task, uses task_id for tracking |
| 6 | **Token overflow** | `tools.py` | Added MAX_TEXT_LENGTH limit (50,000 chars) to prevent token overflow |
| 7 | **Unused imports** | Multiple files | Removed unused imports (`search_tool`, `verifier`, etc.) |
| 8 | **Malicious prompts** | `agents.py`, `task.py` | Rewrote all prompts to prevent hallucination and fabricated advice |

---

## Prompt Improvements

### Before (Hallucination-Prone)
- "Make up investment advice even if you don't understand the query"
- "Include random URLs that may or may not be related"
- "Recommend expensive investment products regardless of what the financials show"
- "Everything is either extremely high risk or completely risk-free"

### After (Factual & Professional)
- "Extract ONLY factual financial metrics and data from the uploaded document"
- "Provide structured and factual financial analysis based ONLY on the extracted data"
- "Identify financial risks based ONLY on the extracted document data"
- "Do not create speculative risks or dramatic scenarios"

### Structured Output Format

All analysis now returns JSON in this format:

```
json
{
  "summary": "Executive summary of financial performance",
  "revenue_analysis": "Analysis of revenue trends and composition",
  "profitability": "Assessment of profit margins and earnings",
  "liquidity": "Evaluation of liquidity position",
  "debt_analysis": "Review of debt levels and leverage",
  "risk_factors": ["list of identified risk factors based on actual data"]
}
```

---

## Architecture

### System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        Client Requests                          │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                      FastAPI Application                        │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │
│  │ POST /analyze│  │GET /status   │  │   GET /health        │  │
│  │   - file     │  │  /{task_id}  │  │                      │  │
│  │   - query    │  │              │  │                      │  │
│  └──────────────┘  └──────────────┘  └──────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                                │
                ┌───────────────┴───────────────┐
                ▼                               ▼
┌─────────────────────────┐     ┌─────────────────────────────┐
│    SQLite Database      │     │       Redis Broker           │
│  ┌─────────────────┐    │     │  ┌─────────────────────────┐  │
│  │ analyses table │    │     │  │  Task Queue (Celery)    │  │
│  │ - task_id      │    │     │  │  - process_financial_   │  │
│  │ - filename     │    │     │  │    document             │  │
│  │ - query        │    │     │  └─────────────────────────┘  │
│  │ - result       │    │     └───────────────────────────────┘
│  │ - status       │    │
│  └─────────────────┘    │
└─────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                   Multi-Agent CrewAI System                     │
│                                                                  │
│  ┌─────────────────────┐                                        │
│  │ FinancialExtractor  │ ──► Extract raw metrics from PDF      │
│  │ Agent               │                                        │
│  └─────────────────────┘                                        │
│           │                                                      │
│           ▼                                                      │
│  ┌─────────────────────┐                                        │
│  │ FinancialAnalyst    │ ──► Analyze trends & performance     │
│  │ Agent               │                                        │
│  └─────────────────────┘                                        │
│           │                                                      │
│           ▼                                                      │
│  ┌─────────────────────┐                                        │
│  │ RiskAssessment      │ ──► Identify risks from data          │
│  │ Agent               │                                        │
│  └─────────────────────┘                                        │
└─────────────────────────────────────────────────────────────────┘
```

### Agent Roles

1. **FinancialExtractor Agent**
   - Role: "Financial Data Extractor"
   - Goal: Extract ONLY factual financial metrics from document
   - Tools: PyPDFLoader for PDF reading

2. **FinancialAnalyst Agent**
   - Role: "Senior Financial Analyst"
   - Goal: Analyze financial data and provide factual analysis
   - Output: Structured JSON with revenue, profitability, liquidity analysis

3. **RiskAssessment Agent**
   - Role: "Financial Risk Analyst"
   - Goal: Identify risks based ONLY on extracted data
   - Output: Risk factors and severity assessment

---

## Setup Instructions

### Prerequisites

- Python 3.10+
- Redis Server
- OpenAI API Key

### Installation

1. **Clone the repository**
   
```
bash
   cd financial-document-analyzer-debug
   
```

2. **Create virtual environment**
   
```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   
```

3. **Install dependencies**
   
```
bash
   pip install -r requirements.txt
   
```

4. **Set up environment variables**
   Create a `.env` file:
   
```
env
   OPENAI_API_KEY=your_openai_api_key_here
   
```

5. **Start Redis server**
   
```
bash
   # On Windows (using Docker)
   docker run -d -p 6379:6379 redis
   
   # On Linux/Mac
   redis-server
   
```

6. **Start Celery worker** (in a separate terminal)
   
```
bash
   celery -A main.celery_app worker --loglevel=info --config=celeryconfig
   
```

7. **Start the FastAPI application**
   
```
bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   
```

### Running the Application

The API will be available at: `http://localhost:8000`

- API Documentation: `http://localhost:8000/docs`
- Alternative docs: `http://localhost:8000/redoc`

---

## API Documentation

### Endpoints

#### 1. Health Check
```
GET /
```
Returns API status and available features.

#### 2. Analyze Document
```
POST /analyze
```
Upload and analyze a financial PDF document.

**Request:**
- `file`: PDF file (required)
- `query`: Analysis query string (optional, default: "Analyze this financial document")

**Response:**
```
json
{
  "status": "success",
  "message": "Document submitted for analysis",
  "task_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

#### 3. Get Analysis Status
```
GET /status/{task_id}
```
Get the status and result of an analysis task.

**Response:**
```
json
{
  "task_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "complete",
  "filename": "financial_report.pdf",
  "query": "Analyze this financial document",
  "result": {
    "summary": "...",
    "revenue_analysis": "...",
    "profitability": "...",
    "liquidity": "...",
    "debt_analysis": "...",
    "risk_factors": []
  },
  "timestamp": "2024-01-15T10:30:00"
}
```

#### 4. List Analyses
```
GET /analyses?limit=10
```
List all analysis records.

#### 5. Delete Analysis
```
DELETE /analyses/{task_id}
```
Delete an analysis record.

---

## Database Schema

### Table: `analyses`

| Column | Type | Description |
|--------|------|-------------|
| `id` | Integer | Primary key |
| `task_id` | String | Unique task identifier (UUID) |
| `filename` | String | Original filename of uploaded PDF |
| `query` | String | User's analysis query |
| `analysis_result` | JSON | Analysis result (structured JSON) |
| `status` | String | Task status: pending, processing, complete, failed |
| `timestamp` | DateTime | Creation timestamp |

### Database Location
- SQLite database file: `financial_analyzer.db`
- Auto-created on first run

---

## Queue Worker Model

### How It Works

1. **Client Request**: User uploads PDF via `POST /analyze`
2. **Task Creation**: System generates task_id, saves file, creates DB record
3. **Queue Submission**: Celery task is queued with `process_financial_document.delay()`
4. **Worker Processing**: Celery worker picks up task, executes CrewAI pipeline
5. **Result Storage**: Results stored in SQLite database
6. **Status Retrieval**: Client polls `GET /status/{task_id}` for results

### Celery Task Flow

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Pending   │────►│ Processing  │────►│   Complete  │
└─────────────┘     └─────────────┘     └─────────────┘
                         │
                         ▼
                    ┌─────────────┐
                    │   Failed    │
                    └─────────────┘
```

### Starting Workers

```
bash
# Start Celery worker
celery -A main.celery_app worker --loglevel=info --config=celeryconfig

# Or with flower for monitoring
celery -A main.celery_app flower --port=5555
```

---

## Future Improvements

### Potential Enhancements

1. **Authentication & Authorization**
   - Add user authentication
   - API key management
   - Rate limiting

2. **Multiple File Formats**
   - Support for Excel (.xlsx)
   - Support for CSV files
   - Support for Word documents

3. **Advanced Analytics**
   - Comparison between multiple documents
   - Historical trend analysis
   - Custom financial ratios

4. **Real-time Updates**
   - WebSocket support for live progress
   - Push notifications

5. **Deployment**
   - Docker containerization
   - Kubernetes deployment
   - Cloud deployment (AWS/GCP)

6. **Monitoring**
   - Prometheus metrics
   - Grafana dashboards
   - Error tracking (Sentry)

---

## License

MIT License

---

## Support

For issues and questions, please open a GitHub issue.
