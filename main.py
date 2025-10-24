from agent_framework import ChatAgent
from dotenv import load_dotenv
from agent_framework.devui import serve
from azure_client import chat_client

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

# print(await agent.run("Write a haiku about Microsoft Agent Framework."))
serve([agent, agent2], entities_dir="agents", auto_open=True)
