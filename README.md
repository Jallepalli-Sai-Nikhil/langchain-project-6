# Order Helper AI (`langchain-project-6`)

A production-structured, context-aware AI order support backend built with **FastAPI**, **LangChain**, **Google Gemini**, and **LangSmith**.

Most customer-support bots fail in production for predictable reasons: they hallucinate tracking numbers, promise refunds they cannot execute, break when a primary model throttles, or ship hardcoded prompts with no observability. **Order Helper AI** addresses these gaps with strict order-data grounding, explicit abstention and human-handoff signaling, automatic model fallback, versioned LangSmith prompt management, and end-to-end run tracing behind a clean repository/service architecture.

---

## Key Features

- **Grounded Order Q&A:** Answers customer questions strictly from live order records (`orders.json`) injected per request.
- **Explicit Abstention & Human Escalation:** Refuses ungrounded claims (never invents delivery dates, tracking IDs, cancellations, or refunds), redirects off-topic queries, and returns a structured `needs_human_support` flag when human intervention is required.
- **Primary + Fallback Model Resilience:** Automatically fails over from `PRIMARY_MODEL` to `FALLBACK_MODEL` if the primary Gemini chain errors or times out.
- **Multi-Turn In-Memory Conversation History:** Tracks per-session `HumanMessage` and `AIMessage` history via `session_id` with dedicated history inspection and reset endpoints.
- **LangSmith Prompt Registry & Prompt Versioning:** Pulls prompts dynamically from LangSmith Prompt Hub pinned by tag or commit hash (`<name>:<version>`), with safe local fallback and a CLI helper to push and tag prompt versions.
- **Full LangSmith Observability:** Traces each interaction via `@traceable` and propagates `RunnableConfig` metadata (`session_id`, `order_id`, `prompt_source`, `prompt_name`, `prompt_version`) and tags across nested chain invocations.
- **Configurable Guardrails & Stop Sequences:** Enforces Pydantic input/output schemas, low temperature (`0.2`), token caps (`MAX_OUTPUT_TOKENS`), and optional `STOP_SEQUENCES`.
- **Lightweight Interactive UI:** Includes a minimal built-in web interface served at `/` for manual testing.

---

## Techniques Used

| Area | Technique & Implementation |
| :--- | :--- |
| **Structured Output** | `model.with_structured_output(OrderAssistantOutput)` enforces typed fields (`answer`, `status`, `needs_human_support`) mapped to `ChatResponse`. |
| **Grounding & Abstention** | System prompt constraints prohibit inventing missing fields (`expected_delivery`, `tracking_id`), claiming order mutations, or answering off-topic requests, triggering `needs_human_support=True`. |
| **Model Fallback** | `RunnableLambda(invoke_with_fallback)` in `llm/chain.py` catches primary chain failures and retries with the fallback model while preserving `RunnableConfig`. |
| **Stop Sequences** | Optional comma-separated `STOP_SEQUENCES` parsed in `Settings.stop_sequences_list` and bound to the structured model's LLM step via `.bind(stop=...)`. |
| **Prompt Registry & Versioning** | `services/langsmith_service.py` wraps a cached `langsmith.Client` to pull `<LANGSMITH_PROMPT_NAME>:<LANGSMITH_PROMPT_VERSION>` or push/tag local prompts with `commit_tags`. |
| **Conversation Memory** | `ConversationRepository` stores `dict[str, list[BaseMessage]]` in memory and injects prior turns into `ChatPromptTemplate` via `MessagesPlaceholder(variable_name="history")`. |
| **Tracing & Telemetry** | `ResponseService.answer` uses `@traceable` and attaches run metadata and version tags propagated through `invoke_with_fallback`. |
| **Layered Architecture** | Clean separation across API routes, Pydantic schemas, domain exceptions, repositories, services, and LLM factories, with lazy chain initialization and `lru_cache` singletons. |

---

## Folder Structure

```text
langchain-project-6/
├── .env.example
├── .python-version
├── LANGSMITH_AND_PROJECT_GUIDE.txt
├── pyproject.toml
├── README.md
├── requirements.txt
├── uv.lock
└── src/
    └── langchain_project_6/
        ├── __init__.py                         # Package entry point (`main` -> uvicorn)
        ├── main.py                             # FastAPI app, routers, health & home routes
        ├── api/
        │   └── routes/
        │       ├── chat.py                     # POST /api/chat
        │       ├── orders.py                   # GET /api/orders, GET /api/orders/{order_id}
        │       └── sessions.py                 # GET & DELETE /api/sessions/{session_id}
        ├── core/
        │   ├── config.py                       # Pydantic settings & LangSmith env sync
        │   └── exceptions.py                   # Domain exceptions (`OrderNotFoundError`)
        ├── data/
        │   └── orders.json                     # Sample order dataset
        ├── llm/
        │   ├── chain.py                        # Structured output, stop sequences, fallback chain
        │   └── model_factory.py                # Cached ChatGoogleGenerativeAI primary/fallback builders
        ├── repositories/
        │   ├── conversation_repository.py      # In-memory session message store
        │   └── order_repository.py             # JSON-backed order lookup
        ├── schemas/
        │   ├── chat.py                         # `ChatRequest` (message length 1..2000)
        │   ├── order.py                        # `Order` schema
        │   └── response.py                     # `ChatResponse` schema
        ├── services/
        │   ├── conversation_service.py         # Session history operations
        │   ├── langsmith_service.py            # LangSmith Client, versioned prompt pull/push CLI
        │   ├── order_service.py                # Order business logic & 404 handling
        │   ├── prompt_service.py               # Local prompt & LangSmith registry resolution
        │   ├── response_service.py             # Traced orchestration of prompt, chain, and memory
        │   └── state.py                        # Shared conversation service instance
        ├── static/                             # Built-in test UI assets (`css/style.css`, `js/app.js`)
        └── templates/                          # Built-in test UI template (`index.html`)
```

---

## Quick Start

### 1. Install dependencies
```powershell
uv sync
```

### 2. Configure environment
Copy `.env.example` to `.env` and set your keys:
```env
GOOGLE_API_KEY=your_google_api_key
PRIMARY_MODEL=gemini-2.5-flash
FALLBACK_MODEL=gemini-2.5-flash-lite
TEMPERATURE=0.2
MAX_OUTPUT_TOKENS=500
STOP_SEQUENCES=

LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your_langsmith_api_key
LANGSMITH_PROJECT=order-helper-ai
LANGSMITH_PROMPT_ENABLED=false
LANGSMITH_PROMPT_NAME=order-helper-prompt
LANGSMITH_PROMPT_VERSION=
```

*(Optional)* Push and tag the local prompt to LangSmith Prompt Hub, then set `LANGSMITH_PROMPT_ENABLED=true` and `LANGSMITH_PROMPT_VERSION=v1`:
```powershell
.venv\Scripts\python.exe -m langchain_project_6.services.langsmith_service --tag v1
```

### 3. Run the API server
```powershell
.venv\Scripts\python.exe -m uvicorn langchain_project_6.main:app --reload
```

- Swagger UI: `http://127.0.0.1:8000/docs`
- Health check: `GET http://127.0.0.1:8000/health`

---

## API Endpoints

| Method | Path | Description |
| :--- | :--- | :--- |
| `GET` | `/health` | Service health check |
| `GET` | `/api/orders` | List all available orders |
| `GET` | `/api/orders/{order_id}` | Fetch a single order (`404` if missing) |
| `POST` | `/api/chat` | Ask a grounded question for an `order_id` and `session_id` |
| `GET` | `/api/sessions/{session_id}` | Retrieve in-memory conversation history for a session |
| `DELETE` | `/api/sessions/{session_id}` | Clear conversation history for a session |
