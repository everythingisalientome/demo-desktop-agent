# Install deps
pip install -r requirements.txt

# Run — MCP_URL tells agent where the .NET MCP server is
MCP_URL=http://localhost:5001/sse python main.py --port 8001



How master agent calls it:
bashPOST http://localhost:8001/run
{"task": "Search for latest AI news"}


Start MCP tool (Terminal 1):
bashcd C:\agents\GoogleSearchMcp
GoogleSearchMcp.exe --urls http://localhost:5001
Start agent (Terminal 2):
bashcd C:\agents\desktop_agent
pip install -r requirements.txt
python main.py --port 8001
Test it (Terminal 3):
bashcurl -X POST http://localhost:8001/run ^
  -H "Content-Type: application/json" ^
  -d "{\"task\": \"search for latest AI news\"}"
```

Or if you prefer a tool like Postman:
```
POST http://localhost:8001/run
Body: { "task": "search for latest AI news" }