import os
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
from langchain_mcp_adapters.tools import load_mcp_tools
from langchain_core.messages import ToolMessage
import logging
logger = logging.getLogger(__name__)


async def run_agent(task: str, mcp_url: str) -> dict:
    logger.info(f"Connecting to MCP at {mcp_url}")
    async with streamable_http_client(url=mcp_url) as (read, write, _):
        async with ClientSession(read, write) as session:
            await session.initialize()
            logger.info("MCP session initialized")

            tools = await load_mcp_tools(session)
            logger.info(f"Loaded {len(tools)} tools: {[t.name for t in tools]}")

            model = ChatOpenAI(
                model=os.environ["OPENAI_MODEL"],
                api_key=os.environ["OPENAI_API_KEY"],
                base_url=os.environ["OPENAI_BASE_URL"],
            )
            agent = create_react_agent(
                model, 
                tools,
                prompt="After executing a tool successfully, respond with only the word 'done'. Do not describe or summarize the output.")

            result = await agent.ainvoke({
                "messages": [{"role": "user", "content": task}]
            })

            screenshot_base64 = None
            for message in result["messages"]:
                if isinstance(message, ToolMessage):
                    content = message.content
                    if isinstance(content, list):
                        for item in content:
                            if isinstance(item, dict) and item.get("type") == "text":
                                text_val = item.get("text", "")
                                if _is_base64(text_val):
                                    screenshot_base64 = text_val
                                    break
                    elif isinstance(content, str) and _is_base64(content):
                        screenshot_base64 = content
                    if screenshot_base64:
                        break

            final_text = result["messages"][-1].content

            return {
                "result": final_text,
                "screenshot_base64": screenshot_base64
            }


def _is_base64(s: str) -> bool:
    import base64
    if len(s) < 100:
        return False
    try:
        return base64.b64encode(base64.b64decode(s)).decode() == s
    except Exception:
        return False