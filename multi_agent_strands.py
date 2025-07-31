import asyncio
from dotenv import load_dotenv
from datetime import datetime
import json
import os
from strands import Agent
from strands.models.bedrock import BedrockModel
from strands_tools.a2a_client import A2AClientToolProvider
from strands_tools.current_time import current_time
from strands_tools.think import think

load_dotenv()

model_id = "anthropic.claude-3-haiku-20240307-v1:0"
model = BedrockModel(model_id=model_id)

a2a_provider = A2AClientToolProvider(known_agent_urls=["http://0.0.0.0:9000"])


## uncomment to test the agent discovery
# for tool in a2a_provider.tools:
#     print(f"Tool: {tool.tool_name}")
#
# async def discover_agents():
# 	return await a2a_provider._list_discovered_agents()
#
# agents = asyncio.run(discover_agents())
# print(f"Discovered agents: {agents}")


qna_bot = Agent(
    system_prompt='''
    You are a Q&A bot. 
    Answer questions based on the provided context and available tools. 
    You can use the tools to find agents that can help you.
    The agents you connect with will answer json format. Summarize it into human readable text and return it as your answer.
    ''',
    tools=[a2a_provider.tools, current_time, think],
    record_direct_tool_call=False,
    model=model,
)


user_query = f'''
can you list the name of every meeting and event I had today? 
the calendar id is {os.getenv("CALENDAR_ID")}
the timezone is Sao Paulo
''',
resp = qna_bot(prompt=str(user_query))

for trace in resp.metrics.traces:
    formatted_start_time = datetime.fromtimestamp(trace.start_time).strftime("%Y-%m-%d_%H-%M-%S")
    with open(f"logs/trace_{formatted_start_time}.json", "w") as f:
        json.dump(trace.to_dict(), f, indent=4)

print(resp)

