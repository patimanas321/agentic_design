# Module 1.7: Tools — Agent Actions

> **Tools are how agents interact with the world.** Without tools, agents can only talk. With tools, they can act.

---

## What Are Tools?

A **tool** is a callable function an agent can use to retrieve information, perform actions, or interact with external systems.

---

## Three Ways to Write Tools

### 1. Local Tools (In-Process)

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

### 2. Stdio MCP (Local Services)

**Use for**: Local development, single machine, low-latency server

**Characteristics**: Server runs as subprocess, communicates via stdin/stdout

**Example**:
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

---

### 3. HTTP MCP (Remote Services)

**Use for**: Distributed systems, cloud services, shared tooling

**Characteristics**: Server runs on network, communicates over HTTP

**Example**:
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

## Toolboxes: Centralized Tool Management (Production Recommended)

**For scalable systems, use Azure AI Foundry Toolboxes to manage your MCP servers (Stdio + HTTP) with Tool Search:**

A **Toolbox** is a managed collection of MCP servers exposed through a single endpoint. It enables:
- **One central hub** for all Stdio and HTTP MCP servers
- **Tool Search enabled** – Model dynamically discovers tools by capability
- **Dynamic scaling** – Add/remove tools without redeploy
- **Centralized governance** – Versioning, audit, credential management

**Key Point**: Toolboxes manage **MCP servers (Stdio + HTTP) only**. Local Python functions stay in your agent code.

---

### Architecture: Where Tools Live

| Tool Type | Location | Managed By |
|-----------|----------|-----------|
| **Local Tools** | Agent code (in-memory Python functions) | Your agent code |
| **Stdio MCP** | Subprocess (stdin/stdout) | Toolbox endpoint |
| **HTTP MCP** | Remote server | Toolbox endpoint |

---

### Step 1: Configure Your Toolbox in Foundry

Create a toolbox with Tool Search enabled. This example includes Stdio (local subprocess) and HTTP (remote) servers:

```python
# Azure Foundry Toolbox Configuration (JSON)
{
  "name": "contoso-support-toolbox",
  "description": "Tools for customer support",
  "tools": [
    {
      "type": "toolbox_search"  # Enable tool search
    },
    {
      "type": "mcp_server",
      "name": "order_service",
      "transport": "stdio",  # Local subprocess
      "command": "python -m tools.order_service",
      "tool_configs": {
        "search_orders": {
          "pin": true,  # Always visible (core tool)
          "additional_search_text": "lookup order status tracking shipment"
        },
        "get_order_history": {
          "additional_search_text": "past orders purchase history customer orders"
        }
      }
    },
    {
      "type": "mcp_server",
      "name": "billing_service",
      "transport": "http",  # Remote server
      "uri": "https://api.contoso.com/mcp/billing",
      "tool_configs": {
        "process_refund": {
          "additional_search_text": "refund money reimbursement payment return"
        },
        "check_invoice": {
          "additional_search_text": "invoice bill charges account balance"
        }
      }
    }
  ]
}
```

**Key configuration options:**
- `pin: true` – Tool always visible (don't require search)
- `additional_search_text` – Keywords for BM25 search (user vocabulary)
- Stdio tools run as subprocesses; HTTP tools call remote endpoints

---

### Step 2: Tools in Your Toolbox Must Be MCP Servers

Each tool in the toolbox must follow MCP protocol. Example Stdio MCP server:

```python
# tools/order_service.py — MCP server via Stdio
from fastmcp import FastMCP

mcp = FastMCP("order-service")

@mcp.tool()
def search_orders(customer_id: str, status: str = None) -> dict:
    """Search for customer orders.
    
    Args:
        customer_id: Customer ID (e.g., CUST-12345)
        status: Filter by status (shipped, pending, delivered)
    
    Returns:
        List of orders with IDs, dates, status
    """
    orders = [
        {"id": "ORD-00123", "status": "shipped", "date": "2025-01-10"},
        {"id": "ORD-00124", "status": "pending", "date": "2025-01-15"}
    ]
    return [o for o in orders if status is None or o["status"] == status]

@mcp.tool()
def get_order_history(customer_id: str, limit: int = 10) -> dict:
    """Get order history for a customer."""
    return {"customer_id": customer_id, "orders": []}

if __name__ == "__main__":
    mcp.run(transport="stdio")
```

---

### Step 3: Use the Toolbox in Your Agent

Connect your agent to the toolbox endpoint:

```python
import asyncio
from azure.identity import DefaultAzureCredential
from agent_framework import ChatAgent
from agent_framework.foundry import FoundryToolbox

async def main():
    # Reference the toolbox by name
    toolbox = FoundryToolbox(
        name="contoso-support-toolbox",
        credential=DefaultAzureCredential()
    )
    
    # Create agent with toolbox
    agent = ChatAgent(
        name="support-agent",
        instructions="""ROLE: Customer support agent.

PROCESS:
1. Understand what the customer needs
2. SEARCH FOR TOOLS: Call tool_search("what you need") to discover tools
3. Use discovered tools with call_tool(tool_name, args)
4. Provide answer or escalate

TOOL SEARCH TIPS:
- Describe capabilities naturally: "Find order status", "Process refund"
- If tool_search returns nothing, try rephrasing
""",
        toolbox=toolbox,  # Use the toolbox endpoint
        temperature=0.3,
    )
    
    # Agent now has access to all tools in the toolbox
    response = await agent.run("Where's my order ORD-00123?")
    print(response)

asyncio.run(main())
```

**How it works:**
1. Agent calls `tool_search("order status lookup")` 
2. Foundry searches across all tools in toolbox (name + description + search text)
3. Returns matching tools: `search_orders`, `get_order_history`
4. Agent calls discovered tool: `call_tool("search_orders", {"customer_id": "CUST-123"})`
5. Tool executes in its MCP server (Stdio subprocess or HTTP call)
6. Result returned to agent

---

### Step 4: Writing Discoverable Tool Descriptions

Tool descriptions are your search corpus. Write with **user intent vocabulary**:

```python
@mcp.tool()
def process_refund(order_id: str, amount: float) -> dict:
    """Process a refund for a customer order.
    
    Use when: Customer requests refund, wants money back, dissatisfied
    Not for: Partial credits, discounts (use apply_credit instead)
    
    Args:
        order_id: Order ID (e.g., ORD-00123)
        amount: Refund amount in USD
    
    Returns:
        Refund confirmation with transaction ID
    
    Example:
        Input: order_id="ORD-00123", amount=99.99
        Output: {"status": "approved", "txn_id": "TXN-5678"}
    
    Searchable keywords: refund, money back, reimbursement, return payment
    """
    return {"status": "approved", "txn_id": "TXN-5678"}
```

**BM25 search will index:**
- Tool name: `process_refund`
- Description: `Process a refund for a customer order`
- Keywords from docstring: `refund, money back, reimbursement, return payment`

**When agent calls** `tool_search("I need to give them their money back")`, it matches on these keywords.

---

### Benefits of Toolboxes + Tool Search

- ✅ **Scales to 50+ tools** without overwhelming model context
- ✅ **Saves tokens** – Only matched tools shown, not all 50
- ✅ **Faster caching** – Smaller initial context = better prompt caching
- ✅ **Easy evolution** – Add/remove tools without redeploy
- ✅ **Centralized governance** – Foundry handles versioning, audit, RBAC
- ✅ **Credentials managed** – Entra ID, OAuth secrets stored centrally
- ✅ **Multi-agent** – Many agents share one toolbox

---

### When to Enable Tool Search

- ✅ **Always for production** (recommended best practice)
- ✅ Toolbox has 10+ tools
- ✅ Tool definitions total >5K tokens
- ✅ Shared across multiple agents

**See [Module 1.8: Prompt Engineering](./08-PROMPT-ENGINEERING.md)** for system prompts when Tool Search is enabled.

---

## Traditional Approaches (Legacy)

## Related

- [Module 1.8: Prompt Engineering for Agents](./08-PROMPT-ENGINEERING.md) — Tool discovery & descriptions
- [Module 1.9: Context Engineering for Agents](./09-CONTEXT-ENGINEERING.md) — Tool outputs enter context

---

**Official Docs**: 
- [Azure AI Foundry Tools & MCP](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to)
- [FastMCP Python](https://github.com/jlouis/fastmcp) — For Stdio/HTTP MCP server details
