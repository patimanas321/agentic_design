# Module 1.7: Tools — Agent Actions

> **Tools are how agents interact with the world.** Without tools, agents can only talk. With tools, they can act.

---

## 🛠️ What Are Tools?

A **tool** is a callable function an agent can use to:
- Retrieve information (search, query APIs)
- Perform actions (send email, create files)
- Interact with external systems

| Without Tools | With Tools |
|---|---|
| ❌ Agent: "I would create a file..." | ✅ Agent: Calls `create_file()` → Creates it |
| ❌ Agent: "To get weather, I'd call..." | ✅ Agent: Calls `get_weather()` → Returns real data |

---

## 🎯 Three Ways to Provide Tools

| Aspect | **Local Tools** | **MCP Stdio** | **MCP HTTP** |
|--------|---|---|---|
| **Type** | In-process | Local services | Remote services |
| **Communication** | Direct call | Stdio protocol | REST API |
| **Execution** | Instant | Low latency | Network latency |
| **Deployment** | Built-in | Same machine | Cloud-ready |
| **Scalability** | Single instance | Limited | Scale independently |
| **Use Case** | Prototype | Local services | Production |

---

## 🏠 Local Tools (In-Process)

**Pros**: Instant execution, full control, easy debugging  
**Cons**: Only Python, single instance, crashes agent if tool crashes

**Example**:
```python
def calculate_sum(a: int, b: int) -> int:
    """Add two numbers together."""
    return a + b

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
    Tool(name="calculate_sum", description="Add two numbers", func=calculate_sum),
    Tool(name="get_weather", description="Get weather", func=get_weather),
    Tool(name="send_email", description="Send email", func=send_email),
]

agent = Agent(
    client=client,
    tools=tools,
    instructions="Use tools to assist users"
)
```

---

## 🌐 MCP Servers (Model Context Protocol)

**MCP = standardized way to connect agents to external tools & services**

Pros: Language-agnostic, decouple tools, scale independently, reuse across agents  
Cons: More complex setup, network overhead

### Stdio Protocol (Local Services)

Tools communicate via standard input/output streams.

**Using decorator** (recommended):
```python
# weather_service.py (runs as separate process)
from mcp.server import Server

server = Server("weather-service")

@server.tool()
def get_weather(location: str) -> str:
    """
    Get current weather for a location.
    
    Args:
        location: City name (e.g., "NYC", "London")
    
    Returns:
        Weather description (e.g., "Sunny, 72°F")
    """
    return f"Sunny, 72°F in {location}"

@server.tool()
def get_forecast(location: str, days: int) -> str:
    """
    Get weather forecast for N days.
    
    Args:
        location: City name
        days: Number of days (1-7)
    
    Returns:
        Forecast summary
    """
    return f"{days}-day forecast for {location}"

if __name__ == "__main__":
    server.run()  # Starts stdio MCP server
```

**Agent connects**:
```python
from agent_framework.mcp import StdioMcpServer

weather_mcp = StdioMcpServer(
    command=["python", "weather_service.py"],
    name="weather_service"
)

agent = Agent(
    client=client,
    mcp_servers=[weather_mcp],
    instructions="You have weather tools"
)
```

**Use Stdio when:**
- Tools are on same machine
- Low latency needed
- Tools are scripts/services

---

### HTTP Protocol (Remote Services)

Tools communicate via REST API.

**Tool service** (Flask/FastAPI):
```python
from fastapi import FastAPI

app = FastAPI()

@app.post("/tools/get_weather")
async def get_weather(location: str) -> dict:
    """Get weather for location."""
    return {"weather": f"Sunny in {location}"}

@app.post("/tools/get_forecast")
async def get_forecast(location: str, days: int) -> dict:
    """Get N-day forecast."""
    return {"forecast": f"{days}-day forecast for {location}"}

# Run with: uvicorn app:app --port 8000
```

**Agent connects**:
```python
from agent_framework.mcp import HttpMcpServer

weather_mcp = HttpMcpServer(
    base_url="http://localhost:8000",
    api_key="secret-key",  # Optional
    name="weather_service"
)

agent = Agent(
    client=client,
    mcp_servers=[weather_mcp],
    instructions="You have weather tools"
)
```

**Use HTTP when:**
- Tools are remote/cloud
- Scale tools independently
- Different teams manage tools
- Reuse across many agents

---

### FAST MCP (Performance-Optimized)

**FAST MCP** = Lightweight version for high-performance scenarios

Optimizations:
- Binary protocol (not JSON)
- Connection pooling
- Lower latency

```python
from agent_framework.mcp import FastMcpServer

tools_mcp = FastMcpServer(
    endpoints=["http://tools-service-1:9000", "http://tools-service-2:9000"],
    name="high_performance_tools",
    protocol="binary",
    connection_pool_size=100,
)

agent = Agent(
    client=client,
    mcp_servers=[tools_mcp],
)
```

**Use FAST MCP when:**
- Tools called frequently
- Latency-sensitive applications
- Need sub-100ms response times

---

## 🔧 Tool Types

**1. Data Retrieval**
```python
@server.tool()
def search_docs(query: str) -> str:
    """Search documentation."""
    return db.search(query)
```

**2. Computation**
```python
@server.tool()
def analyze_sentiment(text: str) -> dict:
    """Analyze sentiment of text."""
    return {"sentiment": "positive", "score": 0.95}
```

**3. Action (State-changing)**
```python
@server.tool()
def create_ticket(title: str, description: str) -> str:
    """Create a support ticket."""
    return db.create_ticket(title, description)
```

**4. Integration (Multi-step)**
```python
@server.tool()
async def schedule_meeting(attendees: list, time: str) -> bool:
    """Schedule meeting: check calendars → send invites → confirm."""
    # Step 1: Check availability
    # Step 2: Send invites
    # Step 3: Confirm booking
    return True
```

---

## 📋 Choosing Tool Type

| Scenario | Best Choice | Why |
|----------|-----------|-----|
| Simple Python function | **Local Tool** | No overhead |
| Reused across agents | **HTTP MCP** | Deploy once, use everywhere |
| External API (Slack, Jira) | **HTTP MCP** | Already remote |
| Local file operations | **Stdio MCP** | Low latency |
| High-frequency calls (1000s/sec) | **FAST MCP** | Optimized |
| Prototype/testing | **Local Tool** | Fastest to iterate |
| Production system | **MCP** | Scales independently |

---

## 🏗️ Multi-Tool Setup (Complete Example)

```python
from agent_framework import Agent, Tool
from agent_framework.mcp import StdioMcpServer, HttpMcpServer
from azure.identity import DefaultAzureCredential
from agent_framework.openai import AzureOpenAIChatClient

async def main():
    client = AzureOpenAIChatClient(
        endpoint="https://your-deployment.openai.azure.com/",
        model="gpt-4",
        credential=DefaultAzureCredential(),
    )
    
    # 1. Local tools
    local_tools = [
        Tool(
            name="calculate",
            description="Math calculations",
            func=lambda a, b: a + b,
        ),
    ]
    
    # 2. Stdio MCP (local services)
    stdio_servers = [
        StdioMcpServer(
            command=["python", "weather_service.py"],
            name="weather"
        ),
    ]
    
    # 3. HTTP MCP (remote services)
    http_servers = [
        HttpMcpServer(
            base_url="http://jira-service:8080",
            api_key="your-api-key",
            name="jira_tools"
        ),
    ]
    
    # Create agent with all tool types
    agent = Agent(
        client=client,
        tools=local_tools,
        mcp_servers=stdio_servers + http_servers,
        instructions="""You are helpful.
You have access to:
- Local calculation tools
- Weather service (via MCP)
- Jira tickets (via HTTP MCP)

Use appropriate tools.""",
    )
    
    # Agent can use all tools seamlessly
    response = await agent.run("Calculate 5+3, get NYC weather, and create Jira ticket")
    print(response)

asyncio.run(main())
```

---

## ⚙️ Best Practices

**1. Keep tools focused**
```python
# ✅ Good: Atomic tools
@server.tool()
def send_email(to: str, subject: str, body: str) -> bool:
    """Send email."""
    pass

@server.tool()
def schedule_meeting(attendees: list, time: str) -> bool:
    """Schedule meeting."""
    pass
```

**2. Clear descriptions** (agent reads these!)
```python
# ✅ Good description
@server.tool()
def calculate_tax(base_price: float) -> float:
    """
    Calculate sales tax.
    
    Args:
        base_price: Price in USD
    
    Returns:
        Tax amount (float)
    """
    pass
```

**3. Type hints**
```python
# ✅ Always add types
def process_order(order_id: int, customer_id: int) -> bool:
    return True
```

**4. Error handling**
```python
# ✅ Return errors, don't crash
@server.tool()
def send_email(to: str, subject: str, body: str) -> dict:
    if "@" not in to:
        return {"success": False, "error": "Invalid email"}
    return {"success": True, "message_id": "123"}
```

**5. MCP server resilience**
```python
http_server = HttpMcpServer(
    base_url="http://service:8000",
    timeout=5,  # 5 second timeout
    retry_count=3,  # Retry 3 times
    name="resilient_service"
)
```

---

## 🔐 Security

**Local tools:**
- Validate inputs
- Limit what tools can do
- Never pass untrusted code to `eval()`

**MCP servers:**
- Use HTTPS for HTTP MCP
- Require API keys/auth
- Validate all requests
- Rate limit tool calls
- Log usage for audit

---

## 🎯 Key Takeaways

✅ **Local tools** – Fast, in-process, good for prototypes

✅ **MCP Stdio** – Low latency for local services

✅ **MCP HTTP** – Remote services and cloud APIs

✅ **FAST MCP** – High-performance tool calls

✅ **Mix and match** – Use all types in one agent

✅ **Clear descriptions** – Agent reads these to decide

✅ **Error handling** – Tools should fail gracefully

✅ **Use decorators** – `@server.tool()` for clean definitions

---

## 🔗 Related Modules

- [Module 1.9: Context Engineering for Agents](./09-CONTEXT-ENGINEERING.md) — Tool outputs enter context
- [Module 1.8: Prompt Engineering for Agents](./08-PROMPT-ENGINEERING.md) — Tool descriptions affect prompt
- [Module 1.6: Memory Management](./06-MEMORY.md) — Memory search is a tool

---

**Next**: Learn about [Context Engineering](./09-CONTEXT-ENGINEERING.md) — how tool outputs fit into the context window.

**Official Docs**: [Azure AI Foundry Tools & MCP](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to)
