import logging
import os
from dotenv import load_dotenv
from strands import Agent
from strands.tools.mcp import MCPClient
from strands.multiagent.a2a import A2AServer
from mcp.client.streamable_http import streamablehttp_client

load_dotenv()

CONNECTION_ID = os.getenv('NANGO_CONNECTION_ID')
SECRET_KEY = os.getenv('NANGO_SECRET_KEY')

if not CONNECTION_ID or not SECRET_KEY:
    raise ValueError("NANGO_CONNECTION_ID or NANGO_SECRET_KEY environment variable is not set.")

logging.basicConfig(level=logging.INFO)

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
    logging.error(f"Failed to initialize MCP client: {e}")
    tools = []

google_calendar_agent = Agent(
    model="anthropic.claude-3-haiku-20240307-v1:0",
    description="Google Calendar Agent",
    system_prompt='''You are a helpful assistant that can interact with google-calendar via MCP client.
    You can use the tools provided by the MCP client to perform actions on behalf of the user. 
    Always ensure to use the correct integration context when making requests.
    The required fields are:
    - connection ID.
    - Secret Key.
    - provider config key.
    
    The only information that you need to receive from the caller is connectionId. Secret Key and Provider Config Key are already set.''',
    tools=tools
)

a2a_server = A2AServer(
    agent=google_calendar_agent,
    port=9000,
    host="0.0.0.0"
)

a2a_server.serve()
