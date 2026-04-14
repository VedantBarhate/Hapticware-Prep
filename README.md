# Agent Monitor API

A REST API for registering, monitoring, and tracking the health of AI agents — built with **FastAPI**, **PostgreSQL**, and an **LLM-powered health summary** via OpenRouter.

---

## What does this project do?

At its core, this is an agent registry. You can register an AI agent (give it a name and a type), and then log its status over time — things like `running`, `error`, `stopped`, `sleep`, etc. The API keeps a full history of every status change. When you fetch an agent, it looks at its recent status history and asks an LLM to generate a one-line health summary like:

> *"Agent had a failure but recovered and is currently running."*

Everything is protected behind a Bearer token so only authorized callers can use it.

---

## Project Structure

```
├── app/
│   ├── main.py              # FastAPI app entry point, router registration
│   ├── db.py                # SQLAlchemy engine + session setup
│   ├── models.py            # ORM models: Agent, AgentStatusLog
│   ├── schemas.py           # Pydantic schemas for request/response validation
│   ├── routes/
│   │   └── agents.py        # All /agents endpoints
│   └── services/
│       ├── auth.py          # Bearer token verification
│       └── llm.py           # LLM health summary generation via OpenRouter
├── utils/
│   └── db_init.py           # One-time DB + table creation script
├── db_config.py             # Loads DB credentials from .env
├── run.py                   # Starts the uvicorn server
├── test.py                  # Manual end-to-end test script
├── requirments.txt          # Python dependencies
└── .env                     # All secrets and config (not committed)
```

---

## Prerequisites

- Python 3.12+
- PostgreSQL running locally (default port `5432`)
- An [OpenRouter](https://openrouter.ai) account and API key

---

## Setup

### 1. Clone and install dependencies

```bash
pip install -r requirments.txt
```

### 2. Configure your environment

Create a `.env` file in the project root (copy the structure below):

```env
# PostgreSQL
DB_HOST=localhost
DB_PORT=5432
DB_NAME=agent_db
DB_USER=postgres
DB_PASSWORD=your_password

# OpenRouter (LLM)
OPENROUTER_API_KEY=your_openrouter_key
OPENROUTER_MODEL=meta-llama/llama-3-8b-instruct
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1

# API auth
API_TOKEN=your_secret_token

# How many recent status logs to feed the LLM for summary
MAX_LOGS_FOR_SUMMARY=10

# Server
IP_ADDRESS=127.0.0.1
PORT=8080
```

### 3. Initialize the database

Run this once to create the `agent_db` database and set up the tables:

```bash
python -c "from utils.db_init import main; main()"
```

This creates two tables:
- `agents` — stores agent identity (name, type, timestamps)
- `agent_status_logs` — stores every status change with a timestamp, linked to an agent

### 4. Start the server

```bash
python run.py
```

The API will be live at `http://127.0.0.1:8080`. With `reload=True`, it auto-restarts on code changes.

---

## Authentication

Every request must include a Bearer token in the `Authorization` header:

```
Authorization: Bearer your_secret_token
```

Requests without a valid token get a `401 Unauthorized` response.

---

## API Endpoints

All endpoints are prefixed with `/agents`.

### `POST /agents/`
Register a new agent with an initial status.

**Request body:**
```json
{
  "name": "AgentX",
  "type": "retriever",
  "status": "running"
}
```

**Response:** The created agent with its `id`, timestamps, `current_status`, and `summary`.

---

### `GET /agents/`
List all registered agents with their latest status. Summary is `null` on list view (only computed on individual fetch).

---

### `GET /agents/{agent_id}`
Fetch a single agent by its UUID. This is where the LLM health summary kicks in — it pulls the last `MAX_LOGS_FOR_SUMMARY` status logs, feeds them to the model in chronological order, and returns a one-line health summary.

**Example response:**
```json
{
  "id": "...",
  "name": "AgentX",
  "type": "retriever",
  "current_status": "running",
  "summary": "Agent had a failure but recovered and is currently running.",
  "created_at": "...",
  "last_updated": "..."
}
```

---

### `PATCH /agents/{agent_id}/status`
Log a new status for an existing agent.

**Request body:**
```json
{
  "status": "error"
}
```

---

### `GET /agents/{agent_id}/logs`
Get the full chronological status log history for an agent.

**Example response:**
```json
[
  { "status": "running", "timestamp": "..." },
  { "status": "error",   "timestamp": "..." },
  { "status": "running", "timestamp": "..." }
]
```

---

### `DELETE /agents/{agent_id}`
Delete an agent and all its status logs (cascades automatically).

---

## How the LLM Summary Works

When you `GET /agents/{agent_id}`, the API:

1. Fetches the last `MAX_LOGS_FOR_SUMMARY` status entries (default: 10), ordered most recent first, then reverses them for chronological order.
2. Joins them into a string like `running -> error -> running`.
3. Sends that to the configured OpenRouter model with a tight system prompt — one line, max 20 words, mention current state, flag instability.
4. Returns the model's output as the `summary` field.

If the LLM call fails for any reason, it gracefully returns `"Health summary unavailable."`.

---

## Running the Test Script

`test.py` is a manual end-to-end script that hits the live server:

```bash
python test.py
```

It will:
1. Create a new agent
2. Push it through a few status changes (`running → error → running`)
3. Fetch the agent (and print the LLM summary)
4. List all agents
5. Delete the agent
6. Verify the deletion returns `404`

Make sure the server is running before executing the test.

---

## Database Schema

```sql
-- Agents table
CREATE TABLE agents (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name        VARCHAR(255) NOT NULL,
    type        VARCHAR(100) NOT NULL,
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Status log table (append-only history)
CREATE TABLE agent_status_logs (
    id        SERIAL PRIMARY KEY,
    agent_id  UUID REFERENCES agents(id) ON DELETE CASCADE,
    status    VARCHAR(50) NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

Indexes exist on `agent_id` and `timestamp` for fast lookups.

---

## Dependencies

```
fastapi
uvicorn
sqlalchemy
psycopg2-binary
python-dotenv
openai
```
