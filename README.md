# AI Customer Support Backend

> A stateful AI support backend with deterministic guardrails, FAQ shortcutting, and escalation handling.  
> Built with FastAPI and OpenRouter. Designed for extensibility into multi-tenant, production support systems.

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?style=flat&logo=fastapi&logoColor=white)
![OpenRouter](https://img.shields.io/badge/LLM-OpenRouter-6B46C1?style=flat)
![License](https://img.shields.io/badge/License-MIT-green?style=flat)

---

## Problem Statement

Most "AI chatbot" projects are thin wrappers around an LLM API call. They lack structure, produce unpredictable responses, and have no concept of support workflows — meaning they behave like a general assistant rather than a controlled support system.

This project solves that by introducing a **Support Logic Layer** between the API and the LLM. The result is a system that can be reasoned about, tested, extended, and deployed — not just demonstrated.

**Built as a portfolio MVP to demonstrate:**
- Backend architecture and service separation
- Practical LLM integration with guardrails
- Support system design: FAQ shortcuts, escalation, session state
- Production readiness: structured logging, error handling, clean API contracts

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                        CLIENT                               │
│              (Browser Chat UI / API Consumer)               │
└───────────────────────────┬─────────────────────────────────┘
                            │ POST /api/chat
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                      FASTAPI LAYER                          │
│                    routes/chat.py                           │
│         Request validation · Error handling · CORS          │
└───────────────────────────┬─────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                  SUPPORT LOGIC LAYER                        │
│                services/support_service.py                  │
│                                                             │
│   ┌─────────────┐   ┌──────────────┐   ┌───────────────┐  │
│   │ FAQ Matcher │   │  Escalation  │   │ Intent Tracker│  │
│   │ (shortcut)  │   │   Trigger    │   │ (session meta)│  │
│   └─────────────┘   └──────────────┘   └───────────────┘  │
└───────────────────────────┬─────────────────────────────────┘
                            │ (only if needed)
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                      LLM SERVICE                            │
│                    services/llm.py                          │
│         OpenRouter API · System prompt · Context window     │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    SESSION STORE                            │
│                  memory/session_store.py                    │
│       In-memory dict · Max history window · Metadata        │
└─────────────────────────────────────────────────────────────┘
```

**Key architectural decision:** The LLM is only called when the Support Logic Layer cannot resolve the query from the FAQ knowledge base. This reduces latency, cuts token cost, and produces more predictable responses for common queries.

---

## Project Structure

```
ai-support-chatbot/
├── app/
│   ├── main.py                   # FastAPI app, CORS, static file serving
│   ├── routes/
│   │   └── chat.py               # /chat and /reset endpoints
│   ├── services/
│   │   ├── llm.py                # Provider-agnostic LLM wrapper
│   │   └── support_service.py    # FAQ matching, escalation, core logic
│   ├── core/
│   │   ├── config.py             # Env vars and domain configuration
│   │   └── logger.py             # Structured logging setup
│   ├── memory/
│   │   └── session_store.py      # In-memory session history + metadata
│   └── models/
│       └── schemas.py            # Pydantic request/response contracts
├── frontend/
│   └── index.html                # Single-file chat UI (no framework)
├── tests/
│   └── test_support.py           # Unit tests for core logic
├── .env.example                  # Environment variable template
├── requirements.txt
└── README.md
```

---

## API Contract

### POST `/api/chat`
Send a user message and receive a support response.

**Request**
```json
{
  "session_id": "sess_abc123",
  "message": "Where is my order?"
}
```

**Response**
```json
{
  "reply": "You can track your order using the link in your confirmation email. Alternatively, share your order ID here and I'll pull up the latest status for you.",
  "status": "success",
  "escalation": false
}
```

**Escalation response** (triggered after repeated failed resolution attempts)
```json
{
  "reply": "I'm sorry I haven't been able to fully resolve this. Could you share your email so a human agent can follow up?",
  "status": "success",
  "escalation": true
}
```

**Error response**
```json
{
  "reply": "Something went wrong on our end. Please try again in a moment.",
  "status": "error",
  "escalation": true
}
```

---

### POST `/api/reset`
Clear all session history and metadata.

**Request**
```json
{ "session_id": "sess_abc123" }
```

**Response**
```json
{ "status": "session cleared", "session_id": "sess_abc123" }
```

---

### GET `/health`
System health check.

**Response**
```json
{ "status": "ok", "service": "AI Customer Support Backend", "version": "1.0.0" }
```

---

## Setup and Installation

### Prerequisites
- Python 3.11 or higher
- An [OpenRouter](https://openrouter.ai) API key (free tier available)

### 1. Clone the repository
```bash
git clone https://github.com/bmcouma/ai-support-chatbot.git
cd ai-support-chatbot
```

### 2. Create a virtual environment
```bash
python -m venv venv
source venv/bin/activate        # macOS/Linux
venv\Scripts\activate           # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment variables
```bash
cp .env.example .env
```

Open `.env` and add your OpenRouter API key:
```
OPENROUTER_API_KEY=your_key_here
LLM_MODEL=openai/gpt-3.5-turbo
COMPANY_NAME=ShopEase
SUPPORT_DOMAIN=ecommerce
```

### 5. Run the server
```bash
uvicorn app.main:app --reload --port 8000
```

### 6. Open the chat UI
Visit [http://localhost:8000](http://localhost:8000) in your browser.

The interactive API docs (Swagger UI) are available at [http://localhost:8000/docs](http://localhost:8000/docs).

---

## Running Tests

```bash
pytest tests/ -v
```

The test suite covers:
- FAQ keyword matching (positive, negative, case-insensitive)
- Escalation logic (threshold conditions, frustration signals)
- Session store operations (creation, append, clear, max history enforcement)

---

## Changing the LLM Provider

The LLM service is fully abstracted. To switch providers, update two values in `.env`:

| Provider | `LLM_BASE_URL` | `LLM_MODEL` |
|---|---|---|
| OpenRouter (default) | `https://openrouter.ai/api/v1/chat/completions` | `openai/gpt-3.5-turbo` |
| OpenAI direct | `https://api.openai.com/v1/chat/completions` | `gpt-3.5-turbo` |
| Anthropic | `https://api.anthropic.com/v1/messages` | `claude-haiku-4-5-20251001` |

No application code changes required.

---

## Changing the Support Domain

The system prompt, company name, and FAQ are all configurable. To deploy this for a different client:

1. Update `COMPANY_NAME` and `SUPPORT_DOMAIN` in `.env`
2. Edit the `FAQ` dictionary in `services/support_service.py`
3. The system prompt auto-injects the domain context from config

This is the foundation for a multi-tenant support backend where each client gets their own domain configuration.

---

## Design Decisions

**Why a Support Logic Layer instead of just calling the LLM?**  
A raw LLM call produces non-deterministic, uncontrolled responses. For a support system, predictability matters more than creativity. The support layer ensures common queries always get consistent answers, and the LLM is only used when the query falls outside the knowledge base.

**Why in-memory session store instead of a database?**  
For an MVP, in-memory state is sufficient and eliminates infrastructure dependencies. The session store interface is deliberately minimal so it can be swapped for Redis with a TTL strategy without changing the service layer.

**Why keyword-based FAQ matching instead of embeddings?**  
Embeddings require a model inference step, adding latency and cost. For a small, well-defined knowledge base, keyword matching is faster and more predictable. The `match_faq()` function signature is designed so the matching strategy can be upgraded without touching the caller.

**Why does the error path set `escalation: true`?**  
If the system fails, the correct posture is to route toward a human rather than silently recover. A failed support interaction should not leave the user stuck — it should trigger the same escalation path as an unresolved conversation.

**Why OpenRouter instead of OpenAI directly?**  
OpenRouter provides a single API contract for multiple LLM providers, including free and open-source models. This keeps the MVP cost near zero while the `generate_response()` function remains provider-agnostic.

---

## Tradeoffs and Limitations

| Limitation | Detail |
|---|---|
| Session persistence | In-memory only. Sessions are lost on server restart. |
| FAQ matching | Keyword-based, not semantic. Typos or paraphrasing may not match. |
| Authentication | No API key or user authentication in this version. |
| Rate limiting | No per-session rate limiting. Open to abuse in production. |
| LLM determinism | Responses are non-deterministic. System prompt guardrails reduce but do not eliminate variance. |
| Scalability | Single-process, single-node. Not horizontally scalable in current form. |

---

## What I Would Add Next

**Infrastructure**
- Redis-backed session store with TTL expiry
- PostgreSQL for persistent conversation history and audit trails
- Docker + docker-compose for reproducible local and deployment environments

**Features**
- Streaming responses via FastAPI `StreamingResponse` for a better UX
- Webhook integration to push escalated sessions into a CRM or ticketing system (Freshdesk, Zendesk)
- Rate limiting per session using `slowapi`
- API key authentication for multi-client access

**Intelligence**
- Embedding-based FAQ retrieval using `sentence-transformers` for semantic matching
- Confidence scoring on LLM responses to trigger fallbacks automatically
- Conversation summarization for long sessions (reduce token cost)

**Observability**
- Structured JSON logging for ingestion into log management tools
- Prometheus metrics endpoint for latency, error rate, and escalation rate tracking

---

## Live Demo

> Deployed on Render — [add your live URL here after deployment]

---

## Author

**Bravin Ouma**  
Founder, Teklini Technologies  
IT professional · Full-stack engineer · AI systems developer

- GitHub: [@bmcouma](https://github.com/bmcouma)
- LinkedIn: [linkedin.com/in/bravin-ouma](https://www.linkedin.com/in/bravin-ouma/)
- Portfolio: [linktr.ee/bmcouma](https://linktr.ee/bmcouma)

---

## License

MIT License. Free to use, modify, and deploy.
