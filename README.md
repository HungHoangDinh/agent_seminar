# AI Agent Seminar

A hands-on teaching project demonstrating how to build AI Agents using **LangChain** and **LangGraph** with **Google Gemini** as the LLM provider. Structured as a two-session workshop covering basic tool-augmented agents and multi-step graph-based workflows.

## Project Structure

```
seminar/
├── ai_agent_and_tool/              # Module 1: Basic AI Agent with Tools
│   ├── agent.py                    # Agent definition with tools + memory
│   ├── config.py                   # Pydantic settings from .env
│   ├── prompt.py                   # System prompt for CRM assistant
│   ├── main.py                     # Streamlit chat UI
│   ├── main.ipynb                  # Step-by-step teaching notebook
│   └── datas/
│       └── user.json               # Mock user database
│
├── langgraph_and_agent_orchestration/  # Module 2: LangGraph Workflow Agent
│   ├── agent.py                    # Graph builder with routing logic
│   ├── config.py                   # Pydantic settings from .env
│   ├── state.py                    # State schema + Pydantic models
│   ├── nodes.py                    # All graph node functions
│   ├── main.py                     # Streamlit chat UI with interrupt/resume
│   ├── main.ipynb                  # Step-by-step teaching notebook
│   └── data/
│       └── datas.json              # Mock flight data (20 flights)
│
├── .env_example                    # Environment variable template
├── pyproject.toml                  # Dependencies (uv-managed)
└── README.md
```

## Modules

### Module 1: AI Agent with Tools (`ai_agent_and_tool/`)

Builds a **Seminar CRM Assistant** that can:
- Look up customer information by email or name
- Update customer profiles
- Send notification emails via Gmail SMTP
- Maintain conversation memory across messages

**Key concepts covered:**
- LLM limitations (hallucination, no real-time data, no memory)
- Tool creation with LangChain `@tool` decorator
- Structured output with Pydantic models
- ReAct agent loop with `create_agent()`
- Short-term memory with `InMemorySaver`

### Module 2: LangGraph Workflow (`langgraph_and_agent_orchestration/`)

Builds a **Flight Search Assistant** with a controlled multi-step workflow:
1. **Validate** — LLM checks if input is flight-related
2. **Parse** — Extract structured info (origin, destination, date)
3. **Check Missing** — Identify required fields that are missing
4. **Ask User** — Human-in-the-loop interrupt to collect missing info
5. **Search** — Query mock flight database
6. **Select Best** — LLM recommends the best flight
7. **Response** — Generate natural Vietnamese response

**Key concepts covered:**
- StateGraph with nodes and conditional edges
- State management with `TypedDict`
- Structured LLM output with Pydantic
- Human-in-the-loop with `interrupt()` and `Command(resume=...)`
- Checkpointing and thread-based persistence

## Getting Started

### Prerequisites

- Python 3.13+
- [uv](https://docs.astral.sh/uv/) package manager

### Setup

1. Clone the repository
2. Install dependencies:
   ```bash
   uv sync
   ```
3. Copy `.env_example` to `.env` and fill in your credentials:
   ```env
   LLM_API_KEY=your_google_gemini_api_key
   LLM_CHAT_MODEL=gemini-3-flash-preview
   LLM_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai/
   LLM_EMBEDDING_MODEL=gemini-embedding-001
   EMAIL_PASSWORD=your_gmail_app_password
   ```

### Run

**Module 1 — CRM Assistant:**
```bash
uv run streamlit run ai_agent_and_tool/main.py
```

**Module 2 — Flight Search Agent:**
```bash
uv run streamlit run langgraph_and_agent_orchestration/main.py
```


## Dependencies

| Package | Purpose |
|---|---|
| `langchain` | Core LLM framework |
| `langchain-google-genai` | Google Gemini integration |
| `langgraph` | Graph-based agent orchestration |
| `pydantic-settings` | Environment variable management |
| `streamlit` | Web chat interface |
| `ipykernel` | Jupyter notebook support |

## Workflow Diagram (Module 2)

```
START → validate_node
  ├─ invalid → response_node → END
  └─ valid → parse_node → check_missing_info_node
               ├─ missing info → ask_user_node → parse_node (loop)
               └─ all info → search_flight_node
                              ├─ no results → response_node → END
                              └─ results → select_best_flight_node → response_node → END
```
