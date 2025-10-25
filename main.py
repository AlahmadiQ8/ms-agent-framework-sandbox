import asyncio
from agent_framework import ChatAgent
from dotenv import load_dotenv
from agent_framework.devui import serve
from agents_async.workflow_with_agents_writer import build_workflow
from infra.azure_client import chat_client

load_dotenv()

agent = chat_client.create_agent(
    name="HaikuBot",
    instructions="You are an upbeat assistant that writes beautifully.",
)

agent2 = ChatAgent(
    chat_client=chat_client,
    name="Tutor",
    instructions="You are an upbeat assistant that writes beautifully.",
)

# Build the workflow synchronously at module level
# This creates a workflow object that DevUI can discover
def _build_workflow_sync():
    """Create the workflow in a new event loop"""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(build_workflow())
    finally:
        loop.close()

# Create the workflow object that DevUI expects
write_reviewer_workflow = _build_workflow_sync()

def main():
    # Pass the pre-built workflow to serve
    serve([agent, agent2, write_reviewer_workflow], entities_dir="agents", auto_open=True)

if __name__ == "__main__":
    main()
