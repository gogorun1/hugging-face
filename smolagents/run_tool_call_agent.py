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

# OpenInference instrumentation disabled for ToolCallingAgent due to serialization issues
# os.environ["OTEL_EXPORTER_OTLP_ENDPOINT"] = "https://cloud.langfuse.com/api/public/otel" # EU data region
# os.environ["OTEL_EXPORTER_OTLP_HEADERS"] = f"Authorization=Basic {LANGFUSE_AUTH}"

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


def _extract_json_blob_from_text(text: str) -> str | None:
    """Find the first JSON object in `text` by balancing braces and return it.
    Returns None if no balanced JSON object is found.
    """
    start = text.find("{")
    if start == -1:
        return None
    depth = 0
    for i in range(start, len(text)):
        ch = text[i]
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return text[start : i + 1]
    return None


def run_with_fallback(agent, prompt: str):
    """Run the agent; on JSON parse / tool-call failure try to extract the JSON action
    from the error output and execute the tool directly as a fallback.
    """
    try:
        return agent.run(prompt)
    except Exception as e:
        # Try to extract JSON blob from exception text
        err_text = str(e)
        json_blob = _extract_json_blob_from_text(err_text)
        if not json_blob:
            raise

        import json

        try:
            action = json.loads(json_blob)
        except Exception:
            # If JSON still fails, re-raise original exception
            raise

        # Map tool name -> callable available in this script
        tools_map = {
            "web_search": WebSearchTool(),
        }

        name = action.get("name")
        arguments = action.get("arguments") or {}

        tool_callable = tools_map.get(name)
        if not tool_callable:
            raise RuntimeError(f"No fallback tool available for: {name}")

        # Call the tool and return its output
        return tool_callable(**arguments)


if __name__ == "__main__":
    result = run_with_fallback(agent, "Search for the 3 best music recommendations for a party at the Wayne's mansion.")
    print(result)


