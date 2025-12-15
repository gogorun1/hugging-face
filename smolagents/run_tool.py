"""
Smolagents - Groq API Example
=============================
Uses LiteLLMModel with Groq's fast inference API.

Requires: GROQ_API_KEY environment variable
Get your key at: https://console.groq.com
"""

import os
import base64

LANGFUSE_PUBLIC_KEY=os.environ.get("LANGFUSE_PUBLIC_KEY")
LANGFUSE_SECRET_KEY=os.environ.get("LANGFUSE_SECRET_KEY")
LANGFUSE_AUTH=base64.b64encode(f"{LANGFUSE_PUBLIC_KEY}:{LANGFUSE_SECRET_KEY}".encode()).decode()

# Check required environment variable
if not os.environ.get("GROQ_API_KEY"):
    raise EnvironmentError("GROQ_API_KEY is not set. Get your key at: https://console.groq.com")

from smolagents import ToolCallingAgent, WebSearchTool, LiteLLMModel

# Use current Groq model with tool choice configuration
model = LiteLLMModel(
    "groq/llama-3.1-8b-instant",
    tool_choice="auto"
)
agent = ToolCallingAgent(tools=[WebSearchTool()], model=model)
# ________________________________

from smolagents import CodeAgent, InferenceClientModel, tool

# Let's pretend we have a function that fetches the highest-rated catering services.
@tool
def catering_service_tool(query: str) -> str:
    """
    This tool returns the highest-rated catering service in Gotham City.

    Args:
        query: A search term for finding catering services.
    """
    # Example list of catering services and their ratings
    services = {
        "Gotham Catering Co.": 4.9,
        "Wayne Manor Catering": 4.8,
        "Gotham City Events": 4.7,
    }

    # Find the highest rated catering service (simulating search query filtering)
    best_service = max(services, key=services.get)

    return best_service


agent = CodeAgent(tools=[catering_service_tool], model=InferenceClientModel())

# Run the agent to find the best catering service
result = agent.run(
    "Can you give me the name of the highest-rated catering service in Gotham City?"
)

print(result)   # Output: Gotham Catering Co.


