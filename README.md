# Desktop Agent

A Python FastAPI service that acts as an AI agent, connecting to an MCP tool server and executing tasks using a LangGraph ReAct agent powered by OpenAI. Packaged as a standalone Windows executable via PyInstaller.

---

## Project Structure

```
demo-desktop-agent/
├── main.py                     # FastAPI app — /health and /run endpoints
├── desktop_agent_runner.py     # LangGraph ReAct agent logic
├── .env                        # Environment variables (not committed)
└── dist/
    └── desktop_agent/          # PyInstaller output
        ├── desktop_agent.exe
        ├── .env                # Must be copied here manually
        └── agent.log           # Runtime log file
```

---

## Endpoints

### `GET /health`
Returns `{"status": "ok"}`. Used by the registry for health checks.

### `POST /run`
Runs an agent task.

**Request:**
```json
{ "task": "Open notepad and type Hello World" }
```

**Response:**
```json
{
  "result": "done",
  "screenshot_base64": "<base64 PNG string or null>"
}
```

---

## Agent Behaviour

- Connects to the MCP tool server at `MCP_URL`
- Loads available tools via MCP `tools/list`
- Creates a LangGraph ReAct agent with OpenAI
- Executes the task using the tools
- Extracts any base64 screenshot from `ToolMessage` results
- Returns result text + screenshot

System prompt: `"After executing a tool successfully, respond with only the word 'done'. Do not describe or summarize the output."`

---

## Environment Variables (`.env`)

```env
OPENAI_API_KEY=sk-...
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4o
MCP_URL=http://localhost:5001
```

> `.env` is loaded from the same directory as the executable.

---

## CLI Arguments

| Argument | Default | Description |
|---|---|---|
| `--port` | `8001` | Port to run the FastAPI server on |
| `--mcp-url` | `MCP_URL` env or `http://localhost:5001` | MCP server URL |

---

## Build

```bash
cd D:\VisualStudioCodeWrkSpce\LLMs\demo-desktop-agent

.venv\Scripts\pyinstaller --onedir --name desktop_agent main.py ^
  --hidden-import desktop_agent_runner ^
  --hidden-import langchain_mcp_adapters ^
  --hidden-import langchain_openai ^
  --hidden-import langgraph ^
  --hidden-import dotenv ^
  --add-binary "C:\Users\PreetPragyan\AppData\Local\Programs\Python\Python312\python312.dll;_internal"
```

Output: `dist\desktop_agent\desktop_agent.exe`

> After build, copy `.env` to `dist\desktop_agent\` for local testing.

---

## Run (Standalone)

```bash
cd D:\VisualStudioCodeWrkSpce\LLMs\demo-desktop-agent\dist\desktop_agent

# Run on port 8001 connecting to MCP on port 5001
.\desktop_agent.exe --port 8001 --mcp-url http://localhost:5001
```

Logs are written to `agent.log` in the same directory.

---

## Run via Registry

The registry launches this automatically. No need to run manually in production.

---

## Deploy to Server

Copy entire `dist\desktop_agent\` folder to:
```
C:\agents\desktop_agent\
```

Ensure `.env` is present at `C:\agents\desktop_agent\.env`.

The registry will launch agents automatically with correct `--port` and `--mcp-url` arguments per slot.
