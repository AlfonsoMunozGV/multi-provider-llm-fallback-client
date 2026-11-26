from dotenv import load_dotenv
from langchain.agents import create_agent

load_dotenv()

agent = create_agent(
    model="openai:gpt-4.1-mini",
    tools=[],
)

result = agent.invoke(
    {"messages": 
        [
            {"role": "user", "content": "What's the weather in San Francisco?"}
        ]
    }
)
print(result["messages"][-1].content_blocks)