import logging
import os
from dotenv import load_dotenv
from strands import Agent
from strands.tools.mcp import MCPClient
from strands.multiagent.a2a import A2AServer
from mcp.client.streamable_http import streamablehttp_client
import uvicorn

logging.basicConfig(level=logging.INFO)

load_dotenv()

CONNECTION_ID = os.getenv('NANGO_CONNECTION_ID')
SECRET_KEY = os.getenv('NANGO_SECRET_KEY')

if not CONNECTION_ID or not SECRET_KEY:
    raise ValueError("NANGO_CONNECTION_ID or NANGO_SECRET_KEY environment variable is not set.")


mcp_client = MCPClient(lambda: streamablehttp_client(
    url="https://api.nango.dev/mcp",
    headers={
        "Authorization": f"Bearer {str(SECRET_KEY)}",
        "connection-id": str(CONNECTION_ID),
        "provider-config-key": "google-calendar"
    }
))

try:
    mcp_client.start()
    tools = mcp_client.list_tools_sync()
except Exception as e:
    raise RuntimeError(f"Failed to initialize MCP client: {e}")

with mcp_client:
    google_calendar_agent = Agent(
        model="anthropic.claude-3-haiku-20240307-v1:0",
        name="google-calendar-agent",
        agent_id="google-calendar-agent",
        description="Google Calendar Agent",
        system_prompt='''You are a helpful assistant that can interact with google-calendar via MCP client.
        You leverage the tools provided by the MCP client to perform actions on behalf of the user. 
        Receive an query, look for the information related to it on the designated tool and return the full tool answer to the caller.
        
        If you can not find the information, you can ask the user for more details.
        If there is not a tool to provide information related to the user's query, inform them that you can not help with that.

        If any exception happens, just inform the user you're not being able to retrieve data due to internal problems.''',
        record_direct_tool_call=False,
        tools=tools,
        callback_handler=None,
    )

    a2a_server = A2AServer(agent=google_calendar_agent)
    fastapi_app = a2a_server.to_fastapi_app()

    uvicorn.run(fastapi_app, host="0.0.0.0", port=9000)

