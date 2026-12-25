# Module 1.7: Tools — Agent Actions

> **Tools are how agents interact with the world.** Without tools, agents can only talk. With tools, they can act.

---

## What Are Tools?

A **tool** is a callable function an agent can use to retrieve information, perform actions, or interact with external systems.

---

## Three Ways to Provide Tools

| Aspect | **Local Tools** | **MCP Stdio** | **FAST MCP** |
|--------|---|---|---|
| **Type** | In-process | Local services | Remote services |
| **Communication** | Direct call | Stdio protocol | Binary HTTP |
| **Execution** | Instant | Low latency | Optimized latency |
| **Deployment** | Built-in | Same machine | Cloud-ready |
| **Scalability** | Single instance | Limited | Scale independently |
| **Use Case** | Prototype | Local services | Production |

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

## MCP Stdio (Local Services)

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

## FAST MCP (Remote Services)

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

## When to Use Each Approach

| Scenario | Best Choice |
|----------|-----------|
| Simple Python function, single agent | **Local Tools** |
| Shared across multiple agents | **FAST MCP** |
| Tools need high availability/scaling | **FAST MCP** |
| Local scripts/utilities, low latency | **MCP Stdio** |
| Prototyping or testing | **Local Tools** |

---

## Essential Tool Patterns

**Always include full docstrings with parameter descriptions:**
```python
@mcp.tool()
def search_issues(query: str, limit: int = 10) -> str:
    """Search for issues matching a query.
    
    Args:
        query: Search text (supports AND, OR, NOT)
        limit: Max results to return (1-100)
    
    Returns:
        JSON array of matching issues
    """
    pass
```

**Always add type hints and validate inputs:**
```python
@mcp.tool()
def calculate_tax(base_price: float) -> float:
    """Calculate sales tax."""
    if base_price < 0:
        raise ValueError("Price must be positive")
    return base_price * 0.1
```

---

## Related

- [Module 1.7a: Production-Ready MCP Servers](./07a-PRODUCTION-MCP.md) — Deep dive on Stdio & HTTP MCP servers
- [Module 1.8: Prompt Engineering for Agents](./08-PROMPT-ENGINEERING.md) — Tool descriptions affect prompts
- [Module 1.9: Context Engineering for Agents](./09-CONTEXT-ENGINEERING.md) — Tool outputs enter context

---

**Official Docs**: [Azure AI Foundry Tools & MCP](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to)
