# Nexus-RAG Enterprise Assistant

A local Retrieval-Augmented Generation (RAG) system that combines a **Model Context Protocol (MCP) server**, a **ChromaDB vector database**, and a **Gemini AI model** to answer questions grounded in your private enterprise documentation — with no data leaving your infrastructure.

---

## How It Works

```
User Question
     │
     ▼
[Agent] ──► [MCP Server] ──► [ChromaDB Vector DB]
                                      │
                              Semantic similarity search
                                      │
                              Retrieved context chunks
                                      │
     ◄────────────────────────────────┘
     │
     ▼
[Gemini 2.5 Flash] ── grounded on context ──► Answer
```

1. **Ingest** — Your `.txt` documents are chunked, embedded locally using `all-MiniLM-L6-v2`, and stored in ChromaDB.
2. **Serve** — A FastMCP server exposes a `query_enterprise_knowledge` tool over HTTP.
3. **Query** — The agent calls the MCP tool to retrieve relevant context, then passes it to Gemini to generate a grounded answer.

---

## Project Structure

```
.
├── documents/                  # Place your enterprise .txt knowledge files here
│   ├── application_monitoring.txt
│   ├── auth_policy.txt
│   └── azure_devops_pipeline.txt
├── chroma_db/                  # Auto-generated vector database (after ingestion)
├── ingest.py                   # Step 1: Chunk & embed documents into ChromaDB
├── server.py                   # Step 2: MCP server exposing the vector search tool
├── agent.py                    # Step 3: Gemini AI agent that queries the MCP server
├── client_query.py             # Standalone MCP client for testing tool calls
├── test_server.py              # Direct function-level test for the MCP tool
├── main.py                     # Entry point placeholder
├── pyproject.toml              # Project metadata and dependencies
└── requirements.txt            # Pip-installable dependencies
```

---

## Prerequisites

- Python 3.13+
- A valid **Gemini API key** from [Google AI Studio](https://aistudio.google.com/)

---

## Setup

### 1. Clone and install dependencies

```bash
pip install -r requirements.txt
```

Or with `uv`:

```bash
uv sync
```

### 2. Configure your API key

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

### 3. Add your knowledge documents

Place any `.txt` files you want the assistant to know about into a `documents/` folder:

```bash
mkdir documents
cp your_policy_files/*.txt documents/
```

---

## Usage

Follow these three steps in order.

### Step 1 — Ingest documents

Scans the `documents/` folder, chunks all `.txt` files, generates embeddings locally, and saves them to ChromaDB.

```bash
python ingest.py
```

You only need to re-run this when your documents change.

### Step 2 — Start the MCP server

Launches the FastMCP gateway on `http://localhost:8000/mcp`.

```bash
python server.py
```

Keep this running in a separate terminal.

### Step 3 — Run the AI agent

In a new terminal, run the agent to ask a question:

```bash
python agent.py
```

The agent retrieves context from the MCP server and generates a grounded answer via Gemini.

---

## Testing

**Test the MCP tool directly** (no server required):

```bash
python test_server.py
```

**Test the full MCP client connection** (server must be running):

```bash
python client_query.py
```

---

## Key Components

| Component | Technology | Purpose |
|-----------|------------|---------|
| Embedding model | `all-MiniLM-L6-v2` (HuggingFace) | Runs 100% locally to generate text embeddings |
| Vector database | ChromaDB | Stores and retrieves document embeddings by semantic similarity |
| MCP server | FastMCP | Exposes the vector search as a callable tool over HTTP |
| AI model | Gemini 2.5 Flash | Generates answers grounded strictly in retrieved context |

---

## Enterprise Documents Included

| File | Document ID | Description |
|------|-------------|-------------|
| `application_monitoring.txt` | OBS-2026-008 | Azure Monitor, Application Insights, and alerting standards |
| `auth_policy.txt` | SEC-2026-099 | Microsoft Entra ID authentication and access policy |
| `azure_devops_pipeline.txt` | DEVOPS-2026-011 | CI/CD pipeline requirements and deployment rules |

---

## Security Notes

- All embeddings are generated **locally** using open-source models — no document content is sent to external APIs during ingestion.
- Only the final user question and retrieved context chunks are sent to the Gemini API.
- Store your `.env` file securely and never commit it to version control (it is listed in `.gitignore`).