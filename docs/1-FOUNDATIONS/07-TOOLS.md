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

## Understanding Tool Search

**Tool Search** is a mechanism that lets models dynamically discover and select tools instead of seeing all tools upfront. This is essential for scalable systems with many tools.

### The Problem It Solves

**Without Tool Search** (all tools visible):
- Agent sees 50+ tools in context from the start
- Uses up thousands of tokens listing all tool names, descriptions, parameters
- Model gets distracted ("Should I use tool_A or tool_B?")
- Slower → larger context = slower responses, higher costs

**With Tool Search** (deferred discovery):
- Agent sees: `tool_search` meta-tool + a few pinned core tools
- When agent needs something, it calls: `tool_search("what I need")`
- Foundry searches across all tools and returns only matches
- Agent then calls the specific tool it needs
- Smaller context → faster, cheaper, more accurate

### How Tool Search Works

**Step 1: Indexing**
When you create a toolbox, Foundry indexes each tool:
- Tool name: `process_refund`
- Description: `Process a refund for a customer order`
- Keywords: `refund, money back, reimbursement, return payment`
- Using **BM25 algorithm** (same as search engines)

**Step 2: Agent Calls tool_search**
```
Agent: "I need to give the customer their money back"
Calls: tool_search("I need to give the customer their money back")
```

**Step 3: Search & Match**
Foundry runs BM25 search:
- Tokenizes query: `["give", "customer", "money", "back"]`
- Searches index across all tools
- Finds match: `process_refund` (has keyword "money back")
- Returns: `[{"name": "process_refund", "description": "...", "params": {...}}]`

**Step 4: Agent Uses Discovered Tool**
```
Agent: "Here's the tool I need"
Calls: call_tool("process_refund", {"order_id": "ORD-00123", "amount": 99.99})
Result: {"status": "approved", "txn_id": "TXN-5678"}
```

### Example: Tool Search in Action

**Scenario**: Support agent with 20+ tools in toolbox

```
User: "My customer wants their money back"

1. Tool Search (deferred loading)
   Agent calls: tool_search("customer wants money back")
   
   Foundry searches and returns:
   - process_refund (high score: matches "money back")
   - escalate_to_manager (medium score: handles escalations)
   
   (20 other tools not shown - saves tokens!)

2. Agent selects: process_refund
   Agent calls: call_tool("process_refund", args)
   
3. Tool executes in its MCP server (Stdio or HTTP)
   
4. Result back to agent
```

### Context Token Savings

| Scenario | Tools Visible | Context Used | Query Speed |
|----------|---------------|--------------|-------------|
| **No Tool Search** (20 tools) | All 20 | ~8K tokens | Slow |
| **With Tool Search** (20 tools) | 2 (search + pinned) | ~500 tokens | Fast ✅ |

**Result**: Search returns only 2–3 matching tools instead of showing all 20 upfront.

### Tool Description Quality Matters

Since BM25 search indexes tool descriptions, you must write them with **user vocabulary**:

```python
# ❌ Bad: Vague, not searchable
def cancel_order(order_id: str) -> dict:
    """Cancel an order."""
    pass

# ✅ Good: User words, searchable keywords
def cancel_order(order_id: str) -> dict:
    """Cancel a customer order and issue refund.
    
    Use when: Customer requests cancellation, wants to cancel order, 
    unsatisfied with purchase
    
    Args:
        order_id: Order ID (e.g., ORD-00123)
    
    Returns:
        Cancellation confirmation with refund status
    
    Keywords: cancel, refund, undo order, money back
    """
    pass
```

When agent searches `"customer wants their money back"`, the second version matches because:
- Description has: "refund"
- Keywords has: "money back"

---

## Configuring Toolboxes with Tool Search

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

### Step 2: Tools in Toolbox Must Follow MCP Protocol

Each tool in the toolbox runs as an MCP server (Stdio or HTTP). See **[Section 2: Stdio MCP](#2-stdio-mcp-local-services)** and **[Section 3: HTTP MCP](#3-http-mcp-remote-services)** above for how to implement them with FastMCP.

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

**See [Module 1.10: Prompt Engineering](./10-PROMPT-ENGINEERING.md)** for system prompts when Tool Search is enabled.

---

## Traditional Approaches (Legacy)

## Related

- [Module 1.10: Prompt Engineering for Agents](./10-PROMPT-ENGINEERING.md) — Tool discovery & descriptions
- [Module 1.11: Context Engineering for Agents](./11-CONTEXT-ENGINEERING.md) — Tool outputs enter context

---

**Official Docs**: 
- [Azure AI Foundry Tools & MCP](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to)
- [FastMCP Python](https://github.com/jlouis/fastmcp) — For Stdio/HTTP MCP server details
