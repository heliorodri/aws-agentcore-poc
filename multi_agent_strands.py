import json
from strands import Agent
from strands.models.bedrock import BedrockModel
from strands_tools.a2a_client import A2AClientToolProvider


model_id = "claude-3-5-haiku-latest"
model = BedrockModel(model_id=model_id)

a2a_provider = A2AClientToolProvider(known_agent_urls=["http://0.0.0.0:9000"])

for tool in a2a_provider.tools:
    print(f"Tool: {tool.tool_name}")


qna_bot = Agent(
    system_prompt="You are a Q&A bot. Answer questions based on the provided context and available tools. You can use the tools to find agents that can help you",
    tools=a2a_provider.tools,
    record_direct_tool_call=True
)

resp = qna_bot(
    prompt="What were my meetings today?"
)

for trace in resp.metrics.traces:
    with open(f"logs/trace_{trace.id}.json", "w") as f:
        json.dump(trace.to_dict(), f, indent=4)

print(resp)

