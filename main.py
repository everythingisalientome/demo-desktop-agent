import os
import sys
import logging
import traceback
import uvicorn
import argparse
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
from desktop_agent_runner import run_agent

# Resolve base directory — works for both exe and script
if getattr(sys, 'frozen', False):
    base_dir = os.path.dirname(sys.executable)
else:
    base_dir = os.path.dirname(os.path.abspath(__file__))

# Load .env from same directory as exe
from dotenv import load_dotenv
load_dotenv(os.path.join(base_dir, '.env'))

# Write logs to file so we can see errors from background exe
log_file = os.path.join(base_dir, 'agent.log')
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s %(levelname)s %(name)s: %(message)s',
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler(sys.stdout),
    ]
)

parser = argparse.ArgumentParser()
parser.add_argument("--port", type=int, default=8001)
parser.add_argument("--mcp-url", type=str, default=None)
args = parser.parse_args()

MCP_URL = args.mcp_url or os.environ.get("MCP_URL", "http://localhost:5001")


logger = logging.getLogger(__name__)
logger.info(f"Starting agent from {base_dir}")
logger.info(f"MCP_URL={os.environ.get('MCP_URL')}")
logger.info(f"OPENAI_BASE_URL={os.environ.get('OPENAI_BASE_URL')}")
logger.info(f"OPENAI_MODEL={os.environ.get('OPENAI_MODEL')}")
logger.info(f"OPENAI_API_KEY={'set' if os.environ.get('OPENAI_API_KEY') else 'NOT SET'}")



app = FastAPI()


class TaskRequest(BaseModel):
    task: str


class TaskResponse(BaseModel):
    result: str
    screenshot_base64: Optional[str] = None


#MCP_URL = os.environ.get("MCP_URL", "http://localhost:5001/mcp")


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/run")
async def run_task(request: TaskRequest) -> TaskResponse:
    try:
        logger.info(f"Received task: {request.task}")
        response = await run_agent(task=request.task, mcp_url=MCP_URL)
        logger.info("Task completed successfully")
        return TaskResponse(
            result=response["result"],
            screenshot_base64=response.get("screenshot_base64")
        )
    except Exception as e:
        error_detail = traceback.format_exc()
        logger.error(f"Task failed:\n{error_detail}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    #parser = argparse.ArgumentParser()
    #parser.add_argument("--port", type=int, default=8001)
    #args = parser.parse_args()

    uvicorn.run(app, host="0.0.0.0", port=args.port)