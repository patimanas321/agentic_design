# Module 1.7: Tools — Agent Actions

> **Tools are how agents interact with the world.** Without tools, agents can only talk. With tools, they can act.

---

## What Are Tools?

A **tool** is a callable function an agent can use to retrieve information, perform actions, or interact with external systems.

---

## Two Ways to Write Tools

**Local Tools** – Python functions registered directly with agent (prototyping only, doesn't scale)

**Stdio MCP** – Server process via stdin/stdout (local services, low latency)

**HTTP MCP** – Server over HTTP (remote services)

**→ For production: Use toolboxes + tool search** (recommended scalable architecture)

---

## Local Tools (In-Process)

**Use only for**: Prototyping, testing, single-agent development

**Limitations**: Single instance, no reuse across agents, can't scale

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

## Tool Discovery & Toolboxes (Production Recommended)

**For scalable systems, always use Azure AI Foundry Toolbox with Tool Search:**

- **One managed endpoint** exposing all your tools centrally
- **Tool Search enabled** – Model calls `tool_search("capability")` to find tools dynamically
- **Benefits:**
  - ✅ Scales to 50+ tools without overwhelming the model
  - ✅ Saves tokens (only visible tools show up in context)
  - ✅ Easier to add/update tools (no agent redeploy needed)
  - ✅ Versioning & promotion built-in
  - ✅ Governance & audit through Foundry
  - ✅ Credentials centralized (Entra ID, OAuth)

**When Tool Search is ENABLED:**
- Model sees only: `tool_search` meta-tool + pinned core tools
- Model calls: `tool_search("lookup order status")` → Returns matching tools
- Model then calls: `call_tool(tool_name, args)` to execute

**When to enable:**
- ✅ **Always for production** (best practice)
- ✅ Toolbox has 15+ tools
- ✅ Tool definitions total >10K tokens
- ✅ Shared across multiple agents

**Tool descriptions are your search corpus** (BM25 indexes name + description + parameters). Write with user vocabulary.

```python
# ✅ Production-ready: Clear, searchable
@mcp.tool()
def search_documentation(query: str) -> str:
    """Search product documentation by keyword.
    
    Use when: Customer asks how to use product, needs setup guide
    Not for: Billing questions (use search_billing)
    
    Args:
        query: Search query (e.g., "how to integrate API")
    
    Returns:
        Documentation snippets
    
    Searchable keywords: guide, tutorial, setup, howto, integration
    """
    pass
```

**See [Module 1.8: Prompt Engineering](./08-PROMPT-ENGINEERING.md)** for system prompts when Tool Search is enabled.

---

## Traditional Approaches (Legacy)

**Stdio MCP** – Local services, low latency, doesn't scale beyond one machine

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

if __name__ == "__main__":
    mcp.run(transport="stdio")
```

**HTTP MCP** – Remote services, but without Foundry's toolbox management

```python
from fastmcp import FastMCP

mcp = FastMCP("weather-service")

@mcp.tool()
def search_weather(location: str, units: str = "celsius") -> str:
    """Search weather data for a location."""
    return f"Weather in {location}: Sunny, 72°F"

if __name__ == "__main__":
    mcp.run(transport="http", port=8000)
```

---

## Related

- [Module 1.7a: Production-Ready MCP Servers](./07a-PRODUCTION-MCP.md) — Deep dive on Stdio & HTTP MCP servers
- [Module 1.8: Prompt Engineering for Agents](./08-PROMPT-ENGINEERING.md) — Tool discovery & descriptions
- [Module 1.9: Context Engineering for Agents](./09-CONTEXT-ENGINEERING.md) — Tool outputs enter context

---

**Official Docs**: [Azure AI Foundry Tools & MCP](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to)
