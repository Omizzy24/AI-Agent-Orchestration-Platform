# 🧠 AI Agent Orchestration Platform

A production-grade AI agent orchestration system built in Python that combines **LangGraph** for intelligent multi-step reasoning with **Temporal.io** for enterprise-grade durable workflow execution. This platform demonstrates end-to-end ML/AI systems engineering — from API design and agent architecture to fault tolerance, observability, and automated testing.

> Built to solve a real problem: LLM-powered agents are fragile. API calls fail, tools timeout, workers crash. This platform makes AI agents **reliable** through a hybrid durability pattern that preserves LangGraph's intelligent routing while adding Temporal's crash recovery and retry semantics.

---

## Why This Project Matters

Most AI/ML portfolios stop at notebooks and model training. This project demonstrates the **production engineering** that separates deployed AI systems from prototypes:

| Capability | Implementation |
|---|---|
| Intelligent Agent Orchestration | LangGraph StateGraph with conditional routing, query classification, and dynamic tool selection |
| Crash Recovery & Durability | Two-layer Temporal.io pattern — session-level and per-tool-invocation durability |
| Safety & Compliance | PII detection/redaction, content filtering, input sanitization, sensitive topic disclaimers |
| API Engineering | FastAPI with rate limiting, structured error handling, correlation ID tracing |
| Data Validation | Pydantic models at every system boundary with strict runtime type enforcement |
| Observability | Structured JSON logging (structlog) with correlation IDs propagated across all components |
| Testing Rigor | 55 automated tests — unit, integration, and E2E with mocked infrastructure |
| Horizontal Scalability | Stateless workers, Docker Compose orchestration, multi-replica deployment |

---

## Architecture

### Hybrid Two-Layer Durability Pattern

The core innovation is a **hybrid durability architecture** that combines two complementary systems:

```
┌─────────────────────────────────────────────────────────────────┐
│                    LAYER 1: Session Durability                   │
│              Temporal Orchestrator Workflow (1 per request)      │
│                                                                 │
│   ┌─────────────────────────────────────────────────────────┐   │
│   │              LangGraph Agent StateGraph                  │   │
│   │                                                         │   │
│   │   Input       Query        Tool         LLM             │   │
│   │   Validator → Router ──→ Researcher → Synthesizer       │   │
│   │                  │                                      │   │
│   │                  └──→ Synthesizer (conversational)      │   │
│   │                         │                               │   │
│   │                    Guardrail → Formatter → Response      │   │
│   └─────────────────────────────────────────────────────────┘   │
│                         │                                       │
│   ┌─────────────────────┴───────────────────────────────────┐   │
│   │           LAYER 2: Action Durability                     │   │
│   │     Temporal Child Workflows (1 per tool invocation)     │   │
│   │                                                         │   │
│   │   ┌──────────┐  ┌──────────┐  ┌──────────┐             │   │
│   │   │Web Search│  │Data      │  │Analysis  │             │   │
│   │   │Workflow  │  │Lookup    │  │Workflow  │             │   │
│   │   └──────────┘  └──────────┘  └──────────┘             │   │
│   └─────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

**Why two layers?**
- **LangGraph alone** gives you intelligent routing and dynamic tool selection, but no crash recovery. If a worker dies mid-execution, the entire request is lost.
- **Temporal alone** gives you durability and retries, but loses LangGraph's cycles, conditional edges, and state management.
- **The hybrid approach** wraps the LangGraph agent as a Temporal activity (Layer 1) for session-level durability, while each tool invocation runs as an independent Temporal child workflow (Layer 2) for granular retryability.

### Request Flow

```
Client POST /api/agent/execute
  → FastAPI validates request + generates correlation ID
  → Rate limiter checks per-user quota (30 req/min sliding window)
  → Temporal Orchestrator Workflow created
    → LangGraph agent executes:
        1. Input Validator: sanitize input, remove injection attempts
        2. Router: LLM classifies query → factual|analytical|research|conversational
        3. Researcher: selects tools, spawns Temporal child workflows, aggregates results
           (skipped for conversational queries)
        4. Synthesizer: LLM generates response with tool context
        5. Guardrail: PII scan, content filter, disclaimer injection
        6. Formatter: assemble response with metadata, confidence, sources
  → Structured JSON response with execution metadata
```

---

## Tech Stack

| Layer | Technology | Purpose |
|---|---|---|
| API Gateway | FastAPI | Async REST API, dependency injection, OpenAPI docs |
| Agent Framework | LangGraph (StateGraph) | Multi-node agent with conditional routing and cycles |
| Workflow Engine | Temporal.io | Durable execution, crash recovery, automatic retries |
| LLM Provider | Google Gemini 2.0 Flash | Query classification and response synthesis |
| Search Tool | Tavily API | Real-time web search with source attribution |
| Data Validation | Pydantic v2 | Runtime type checking at all system boundaries |
| Logging | structlog | Structured JSON logs with correlation ID propagation |
| Testing | pytest + Hypothesis | Unit, property-based, and E2E testing |
| Containerization | Docker Compose | Multi-service local deployment |
| Database | PostgreSQL | Temporal persistence backend |

---

## Project Structure

```
ai-agent-platform/
├── src/
│   ├── api/                          # FastAPI application layer
│   │   ├── app.py                    # App factory with middleware registration
│   │   ├── dependencies.py           # Dependency injection (Temporal client, config)
│   │   ├── routes/
│   │   │   └── agent.py              # /execute, /status/{id}, /health endpoints
│   │   └── middleware/
│   │       ├── rate_limiter.py        # Sliding window per-user rate limiter
│   │       └── error_handler.py       # Global exception → HTTP response mapping
│   │
│   ├── agent/                         # LangGraph agent layer
│   │   ├── graph.py                   # StateGraph construction and compilation
│   │   ├── state.py                   # AgentState TypedDict definition
│   │   ├── nodes/                     # Pure function nodes: state → partial update
│   │   │   ├── input_validator.py     # Input sanitization, injection removal
│   │   │   ├── router.py             # LLM-based query classification
│   │   │   ├── researcher.py         # Tool selection, execution, result aggregation
│   │   │   ├── synthesizer.py        # LLM response generation with tool context
│   │   │   ├── guardrail.py          # PII detection, content filtering, disclaimers
│   │   │   └── formatter.py          # Response assembly with metadata
│   │   ├── edges/
│   │   │   └── routing.py            # Conditional edge functions
│   │   └── tools/
│   │       ├── registry.py            # Pluggable tool registry pattern
│   │       ├── builtin.py             # Built-in tool registration
│   │       ├── web_search.py          # Tavily web search tool
│   │       ├── data_lookup.py         # Factual claim cross-reference tool
│   │       └── analysis.py            # Calculation and trend analysis tool
│   │
│   ├── workflows/                     # Temporal workflow layer
│   │   ├── orchestrator.py            # Layer 1: session-level orchestrator
│   │   ├── activities.py              # Temporal activities (LangGraph + tools)
│   │   ├── worker.py                  # Worker process configuration
│   │   └── tool_workflows/            # Layer 2: per-tool child workflows
│   │       ├── web_search.py
│   │       ├── data_lookup.py
│   │       └── analysis.py
│   │
│   └── shared/                        # Cross-cutting concerns
│       ├── models.py                  # All Pydantic data models
│       ├── config.py                  # Environment-based settings (BaseSettings)
│       ├── errors.py                  # Custom exception hierarchy
│       └── logging.py                 # structlog JSON configuration
│
├── tests/
│   ├── conftest.py                    # Shared fixtures
│   ├── unit/                          # 50 unit tests
│   │   ├── test_models.py            # Pydantic model validation + round-trip
│   │   ├── test_nodes.py             # Input validator node behavior
│   │   ├── test_guardrails.py        # PII detection, disclaimers, bypass
│   │   ├── test_formatter.py         # Response assembly logic
│   │   ├── test_edges.py             # Conditional routing logic
│   │   ├── test_tools.py             # Tool registry operations
│   │   ├── test_rate_limiter.py      # Rate limiter logic
│   │   └── test_config.py            # Configuration loading
│   └── e2e/                           # 5 end-to-end API tests
│       └── test_api.py               # Full HTTP request/response cycle
│
├── docker-compose.yml                 # 6-service deployment
├── Dockerfile                         # Multi-purpose Python container
├── pyproject.toml                     # Dependencies and build config
├── .env.example                       # Environment variable documentation
└── .gitignore
```

---

## Quick Start

### Prerequisites
- Python 3.11+
- Docker & Docker Compose
- API keys: [Google Gemini](https://makersuite.google.com/app/apikey), [Tavily](https://tavily.com)

### Local Development

```bash
cd ai-agent-platform

# Environment setup
uv venv .venv --python 3.11
source .venv/bin/activate
uv pip install -e ".[dev]"

# Configure API keys
cp .env.example .env
# Edit .env with your GOOGLE_API_KEY and TAVILY_API_KEY
```

### Run Tests

```bash
# Full test suite (55 tests)
python -m pytest tests/ -v

# Unit tests only (50 tests)
python -m pytest tests/unit/ -v

# E2E API tests (5 tests)
python -m pytest tests/e2e/ -v
```

### Deploy with Docker Compose

```bash
docker-compose up --build
```

Services started:
| Service | Port | Description |
|---|---|---|
| API Gateway | 8000 | FastAPI application |
| Temporal Server | 7233 | Workflow orchestration |
| Temporal UI | 8080 | Workflow inspection dashboard |
| PostgreSQL | 5434 | Temporal persistence |
| Worker 1 & 2 | — | Workflow task processors |

### API Usage

```bash
# Health check
curl http://localhost:8000/health

# Execute a research query
curl -X POST http://localhost:8000/api/agent/execute \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What are the latest breakthroughs in transformer architectures?",
    "user_id": "researcher-1",
    "settings": {
      "temperature": 0.7,
      "enable_guardrails": true,
      "max_tokens": 2048
    }
  }'

# Check workflow execution status
curl http://localhost:8000/api/agent/status/{workflow_id}
```

---

## Key Design Decisions

### 1. Hybrid Durability over Pure LangGraph or Pure Temporal
LangGraph provides intelligent routing with conditional edges and cycles — capabilities Temporal's linear workflow model can't replicate. But LangGraph has no crash recovery. The hybrid wraps LangGraph as a Temporal activity, preserving both intelligence and durability.

### 2. Pydantic at Every Boundary
All data flowing through the system is validated at runtime. Request payloads, internal state transitions, tool inputs/outputs, and API responses all use Pydantic models. This catches data corruption early and generates OpenAPI documentation automatically.

### 3. Pluggable Tool Registry
New tools can be added by implementing a function and registering it — no changes to the agent graph, routing logic, or workflow definitions. The Researcher node dynamically selects tools based on LLM classification.

### 4. Safety-First Guardrails
The Guardrail node runs regex-based PII detection (email, phone, SSN), injects disclaimers for sensitive topics (financial, medical, legal), and can be toggled via request settings. Input sanitization strips XSS and SQL injection patterns before any processing.

### 5. Correlation ID Tracing
Every request generates a unique correlation ID that propagates through the API layer, Temporal workflows, LangGraph nodes, and tool invocations. All structured log entries include this ID for end-to-end request tracing.

---

## Testing Philosophy

The test suite validates the system at three levels:

- **Unit tests (50)**: Each component tested in isolation — Pydantic model validation, node behavior with mocked dependencies, routing logic, tool registry operations, rate limiter mechanics, configuration loading
- **E2E tests (5)**: Full HTTP request/response cycle through the FastAPI application with mocked Temporal, verifying input validation, error responses, and successful execution paths
- **Design for property-based testing**: The architecture includes 24 formally defined correctness properties (documented in the design spec) ready for Hypothesis-based generative testing

```
55 passed in 0.66s
```

---

## Safety Guardrails

| Feature | Implementation |
|---|---|
| PII Detection | Regex patterns for email, phone numbers, SSNs — detected and redacted |
| Content Filtering | Sensitive topic detection (financial, medical, legal) with disclaimer injection |
| Input Sanitization | XSS script tags, SQL injection patterns, template injection removed |
| Rate Limiting | Per-user sliding window (30 req/min) with IP fallback |
| Guardrail Toggle | Configurable per-request via `enable_guardrails` setting |

---

## Future Enhancements

- [ ] Hypothesis property-based tests for all 24 correctness properties
- [ ] Streaming responses via Server-Sent Events
- [ ] Multi-turn conversation memory with LangGraph checkpointing
- [ ] Additional tool integrations (database queries, code execution)
- [ ] Prometheus metrics and Grafana dashboards
- [ ] Authentication and API key management
- [ ] Kubernetes deployment manifests

---

## Author

Built by [Omar Al-Shammary](https://github.com/Omizzy24) — demonstrating production AI/ML systems engineering beyond model training.

## License

MIT
