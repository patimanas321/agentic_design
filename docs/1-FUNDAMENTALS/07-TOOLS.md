# Module 1.7: Tools — Agent Actions

> **Tools are how agents interact with the world.** Without tools, agents can only talk. With tools, they can act.

---

## What Are Tools?

A **tool** is a callable function an agent can use to retrieve information, perform actions, or interact with external systems.

---

## Two Ways to Write Tools

**Local Tools** – Python functions registered directly with agent (simple, in-process)

**Stdio MCP** – Server process that exposes tools via standard input/output (local services)

**HTTP MCP** – Server over HTTP (remote services, production-ready)

---

## Local Tools (In-Process)

**Example**:
```python
def get_weather(location: str) -> str:
    """Get current weather for a location."""
    return f"Sunny, 72°F in {location}"

def send_email(to: str, subject: str, body: str) -> bool:
    """Send an email."""
    print(f"Email sent to {to}")
    return True
```

**Register with agent**:
```python
from agent_framework import Agent, Tool

tools = [
    Tool(name="get_weather", description="Get weather", func=get_weather),
    Tool(name="send_email", description="Send email", func=send_email),
]

agent = Agent(client=client, tools=tools)
```

---

## Stdio MCP (Local Services)

Use when tools need to run as separate local processes (low latency, same machine).

**Server definition**:
```python
from fastmcp import FastMCP

mcp = FastMCP("weather-service")

@mcp.tool()
def get_weather(location: str) -> str:
    """Get current weather for a location.
    
    Args:
        location: City name (e.g., "NYC", "London")
    """
    return f"Sunny, 72°F in {location}"

@mcp.tool()
def get_forecast(location: str, days: int = 7) -> str:
    """Get weather forecast for N days ahead.
    
    Args:
        location: City name
        days: Number of days to forecast (1-14)
    """
    return f"{days}-day forecast for {location}"

if __name__ == "__main__":
    mcp.run(transport="stdio")
```

**Agent connects**:
```python
from agent_framework.mcp import StdioMcpServer

weather_mcp = StdioMcpServer(
    command=["python", "weather_service.py"],
    name="weather_service"
)

agent = Agent(client=client, mcp_servers=[weather_mcp])
```

---

## HTTP MCP (Remote Services)

Use when tools need to scale independently, shared across agents, or deployed to cloud.

**Server definition**:
```python
from fastmcp import FastMCP

mcp = FastMCP("weather-service")

@mcp.tool()
def search_weather(location: str, units: str = "celsius") -> str:
    """Search weather data for a location.
    
    Args:
        location: City name or coordinates
        units: Temperature units (celsius or fahrenheit)
    """
    return f"Weather in {location}: Sunny, 72°F"

@mcp.tool()
def get_forecast(location: str, days: int = 7) -> str:
    """Get weather forecast for multiple days.
    
    Args:
        location: City name
        days: Number of days (1-14)
    """
    return f"{days}-day forecast for {location}"

if __name__ == "__main__":
    mcp.run(transport="http", port=8000)
```

**Agent connects**:
```python
from agent_framework.mcp import FastMcpServer

weather_mcp = FastMcpServer(
    base_url="http://localhost:8000",
    name="weather_service"
)

agent = Agent(client=client, mcp_servers=[weather_mcp])
```

---

## Tool Discovery & Toolboxes

As your toolbox grows, exposing all tools upfront becomes expensive (tokens) and confusing (model struggles to pick the right tool).

**Azure AI Foundry Toolbox** solves this with **Tool Search**:
- One managed endpoint exposing all your tools
- Model sees only: `tool_search` meta-tool + pinned core tools
- Model calls: `tool_search("capability I need")` → Finds matching tools
- Model then calls: `call_tool(tool_name, args)` to execute

**When to enable Tool Search:**
- ✅ Toolbox has 15+ tools
- ✅ Tool definitions total >10K tokens
- ✅ Accuracy is poor with all tools visible
- ❌ Skip it for <10 tools (unnecessary latency)

**Tool descriptions are the search corpus** (BM25 indexes name + description + parameters). Write descriptions with user vocabulary: capabilities, domains, verbs.

```python
# ✅ Good for search discovery
@mcp.tool()
def search_documentation(query: str) -> str:
    """Search product documentation by keyword.
    
    Use when: Customer asks how to use product, needs setup guide
    Not for: Billing questions (use search_billing)
    
    Args:
        query: Search query (e.g., "how to integrate API")
    
    Returns:
        Documentation snippets
    
    Searchable keywords: guide, tutorial, setup, howto, documentation
    """
    pass
```

**See [Module 1.8: Prompt Engineering](./08-PROMPT-ENGINEERING.md)** for system prompts when Tool Search is enabled.

---

## Related

- [Module 1.7a: Production-Ready MCP Servers](./07a-PRODUCTION-MCP.md) — Deep dive on Stdio & HTTP MCP servers
- [Module 1.8: Prompt Engineering for Agents](./08-PROMPT-ENGINEERING.md) — Tool discovery & descriptions
- [Module 1.9: Context Engineering for Agents](./09-CONTEXT-ENGINEERING.md) — Tool outputs enter context

---

**Official Docs**: [Azure AI Foundry Tools & MCP](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to)
