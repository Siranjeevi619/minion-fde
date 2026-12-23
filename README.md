# minion-fde

A LangChain SQL agent that answers natural-language questions about a PostgreSQL business database.

The project ships with an 8-table demo schema (departments, employees, customers, products, orders, order items, payments, support tickets) plus realistic seed data, so you can run aggregation, join, subquery and date-filter queries straight away.

## Features

- **PostgreSQL demo database** — 8 related tables with foreign keys, constraints and seed data
- **SQL agent** (`db_agent`) — LangChain `create_sql_agent` with `SQLDatabaseToolkit`, powered by Groq (`ChatGroq`)
- **Supervisor agent** — routes requests across database, RAG policy and operations agents
- **Web search** — DuckDuckGo (`ddgs`) MCP tools exposed through the operations agent, with capped results and output size
- **Human-in-the-loop ticket creation** — approval required before `create_support_ticket` runs
- **Typed DB access** — SQLAlchemy 2.x engine built from environment variables
- **Streamlit UI** — chat interface with agent trace, role selector and in-chat approve/reject buttons for support ticket operations
- **Interactive CLI** — ask questions in natural language, type `exit` to quit

## Tech stack

| Layer | Tool |
|---|---|
| Language | Python 3.12+ |
| Package manager | [uv](https://docs.astral.sh/uv/) |
| LLM | Groq via `langchain-groq` |
| Agent | `langchain-classic`, `langchain-community` |
| Database | PostgreSQL 19 |
| DB access | SQLAlchemy + `psycopg` |
| UI | Streamlit |

## Project structure

```
minion/
├── db/
│   ├── schema.sql            # DDL for all 8 tables + indexes
│   └── seed.sql              # Sample data (re-runnable)
├── src/
│   ├── config/
│   │   ├── db.py             # SQLAlchemy engine from env vars
│   │   └── env_loader.py     # dotenv loader
│   ├── llm/
│   │   └── llm.py            # ChatGroq model
│   └── minion/
│       ├── __init__.py
│       └── agents/
│           └── db_agent/
│               ├── db_agent.py   # SQL agent + interactive loop
│               └── main.py       # Connection smoke test
├── streamlit_app.py          # Streamlit chat UI
├── .streamlit/config.toml    # UI theme
├── main.py
├── pyproject.toml
└── uv.lock
```

## Database schema

| Table | Purpose | Key relationships |
|---|---|---|
| `departments` | Company departments | referenced by `employees` |
| `employees` | Staff details | `department_id` → `departments`, self-referencing `manager_id` |
| `customers` | Customer information | referenced by `orders`, `support_tickets` |
| `products` | Product catalogue & inventory | referenced by `order_items` |
| `orders` | Customer orders | `customer_id` → `customers`, `employee_id` → `employees` |
| `order_items` | Products in each order | `order_id` → `orders`, `product_id` → `products` |
| `payments` | Payment transactions | `order_id` → `orders` |
| `support_tickets` | Customer support requests | `customer_id` → `customers`, `assigned_employee_id` → `employees` |

Seed data highlights:

- 5 departments, 13 employees (manager hierarchy), 10 customers
- 13 products across 5 categories (one inactive / out of stock)
- 20 orders spanning Sep–Dec 2026, 46 order items, 20 payments
- 8 support tickets (open and resolved)

## Setup

### 1. Prerequisites

- Python 3.12+
- [uv](https://docs.astral.sh/uv/getting-started/installation/)
- PostgreSQL running locally (e.g. port 5432)

### 2. Install dependencies

```bash
uv sync
```

### 3. Create the database tables and seed data

```bash
psql -U postgres -d postgres -f db/schema.sql
psql -U postgres -d postgres -f db/seed.sql
```

> `schema.sql` drops and recreates the tables; `seed.sql` truncates and reloads the data, so both are safe to re-run.

### 4. Configure `.env`

Create a `.env` in the project root (it is git-ignored):

```env
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=postgres

GROQ_MODEL_NAME=llama-3.3-70b-versatile
GROQ_MODEL_API=your_groq_api_key
```

Get a Groq API key at https://console.groq.com/keys.

## Running

### Test the database connection

```bash
uv run python -m src.minion.agents.db_agent.main
```

Expected output:

```
1
database connected successfully
```

### Run the SQL agent

```bash
uv run python -m src.minion.agents.db_agent.db_agent
```

Then ask questions, for example:

```
you : Which customers placed the most orders?
you : What is total revenue per department excluding cancelled orders?
you : List products that have never been ordered.
you : Show open high-priority support tickets with customer names.
you : exit
```

> Run the agent with `-m` from the project root. Running the file by path will fail because top-level imports like `from config import db` resolve through the editable install of `src/`.

### Run the Streamlit UI

```bash
uv run streamlit run streamlit_app.py
```

The UI opens at http://localhost:8501 and provides:

- **Chat** with the supervisor agent and conversation history
- **Agent trace** showing which specialist agents were routed and what they returned
- **Role selector** in the sidebar (`employee`, `support_staff`, `admin`) — sets `USER_ROLE` for the session
- **Approval flow** — when the operations agent wants to create a support ticket, the chat shows the tool and arguments with **Approve** / **Reject** buttons before anything runs
- **New conversation** to start a fresh thread

> Start the UI from the project root so relative paths such as `./chroma_db` resolve correctly. Build the RAG vector store first if you plan to ask policy questions.

### Run the supervisor agent

Build the RAG vector store first if you haven't already:

```bash
uv run python -m src.minion.agents.rag_agent.persist_db
```

Then start the supervisor, which routes each request to the database,
policy or operations agent:

```bash
uv run python -m src.minion.agents.supervisor_agent.supervisor_agent
```

Examples:

```
You: How many customers are there?
You: What is the annual leave policy?
You: What are the latest developments in artificial intelligence?
You: Create a support ticket for customer 1 about a late delivery
```

Web searches run through the operations agent using `search_text`, `search_news`
and related DDGS tools. Operations such as creating a ticket ask for human
approval before running and require the `support_staff` or `admin` role.

## Example queries worth trying

- Revenue by sales rep (join `orders`, `order_items`, `employees`)
- Orders per month (date filtering on `order_date`)
- Customers with no orders (LEFT JOIN / anti-join)
- Average order value (`SUM(quantity * unit_price)` by order)
- Payment status vs order status (find refunds, pending payments)
- Employees earning more than their manager (self-join)
- Open tickets per support agent

## Notes

- `.env` is ignored by git — never commit credentials.
- The agent runs an interactive input loop at module level, so import it only as a script for now.
