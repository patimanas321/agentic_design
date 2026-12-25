# Module 1.7: Tools — Agent Actions

> **Tools are how agents interact with the world.** Without tools, agents can only talk. With tools, they can act.

## 🛠️ What Are Tools?

A **tool** is a callable function that an agent can use to:
- Retrieve information (search, query APIs)
- Perform actions (send email, create files, update databases)
- Interact with external systems

**Key idea**: Tools extend what agents can do beyond generating text.

| Without Tools | With Tools |
|---|---|
| ❌ Agent: "I would create a file..." | ✅ Agent: Calls `create_file()` → Actually creates it |
| ❌ Agent: "To get weather, I'd call..." | ✅ Agent: Calls `get_weather()` → Returns real data |
| ❌ Agent: "Let me calculate..." | ✅ Agent: Calls `calculate()` → Gets precise result |

---

## 🎯 Tool Architecture in MAF

**Three ways to provide tools to agents:**

```
┌─────────────────────────────────────────────────────┐
│          MAF Agent Framework                        │
├─────────────────────────────────────────────────────┤
│                                                     │
│  Local Tools          MCP Servers       HTTP APIs  │
│  (In-process)         (Stdio/HTTP)      (REST)     │
│  ├─ Python funcs      ├─ Stdio protocol ├─ Webhooks│
│  ├─ Instant exec      ├─ HTTP protocol  └─ OpenAPI │
│  └─ Full control      └─ FAST MCP       
│                                                     │
│  All expose via: Tool(name, description, func)     │
└─────────────────────────────────────────────────────┘
```

---

## 🏠 Part 1: Local Tools

### What Are Local Tools?

**Local tools** are Python functions defined in your code that run in-process.

**Pros:**
- ✅ Instant execution (no network)
- ✅ Full control over logic
- ✅ Easy debugging
- ✅ No deployment needed

**Cons:**
- ❌ Only Python
- ❌ Scales only to single agent instance
- ❌ Crashes agent if tool crashes

### Step 1: Define Local Tools

```python
def calculate_sum(a: int, b: int) -> int:
    """Add two numbers together."""
    return a + b

def get_weather(location: str) -> str:
    """Get current weather for a location."""
    return f"The weather in {location} is sunny and 72°F"

def send_email(to: str, subject: str, body: str) -> bool:
    """Send an email and return success status."""
    print(f"Sending email to {to}: {subject}")
    return True

def search_knowledge_base(query: str) -> str:
    """Search company knowledge base for information."""
    return f"Found 3 results for '{query}'"
```

### Step 2: Register Local Tools with Agent

```python
import asyncio
from azure.identity import DefaultAzureCredential
from agent_framework import Agent, Tool
from agent_framework.openai import AzureOpenAIChatClient

async def main() -> None:
    client = AzureOpenAIChatClient(
        endpoint="https://your-deployment.openai.azure.com/",
        model="gpt-4",
        credential=DefaultAzureCredential(),
    )
    
    # Register local tools
    tools = [
        Tool(
            name="calculate_sum",
            description="Add two numbers together",
            func=calculate_sum,
        ),
        Tool(
            name="get_weather",
            description="Get current weather for a location",
            func=get_weather,
        ),
        Tool(
            name="send_email",
            description="Send an email",
            func=send_email,
        ),
    ]
    
    agent = Agent(
        client=client,
        tools=tools,
        instructions="You are helpful. Use tools to assist.",
    )
    
    response = await agent.run("What is 5 + 3? Also get weather in NYC")
    print(f"Agent: {response}")

if __name__ == "__main__":
    asyncio.run(main())
```

### Step 3: How Agent Uses Local Tools

```
1. Agent sees: "Calculate 5 + 3"
2. Looks at available tools → sees calculate_sum
3. Calls: calculate_sum(5, 3)
4. Gets: 8
5. Responds: "The answer is 8"
```

**Autonomous tool selection**: Agent decides which tools to use based on descriptions.

---

## 🌐 Part 2: MCP Servers (Model Context Protocol)

### What Is MCP?

**MCP = Model Context Protocol** – A standardized way to connect agents to external tools & services.

**MCP is like a universal adapter**:
```
┌─────────────────┐
│   MAF Agent     │  
└────────┬────────┘
         │ (MCP protocol)
         ├──► Weather Service (Stdio)
         ├──► Database API (HTTP)
         ├──► Slack Bot (HTTP)
         └──► Local Files (Stdio)
```

**Why MCP?**
- ✅ Language-agnostic (Python, Node, Go, etc.)
- ✅ Decouple tools from agent code
- ✅ Tools run in separate processes
- ✅ Scale tools independently
- ✅ Reuse tools across agents/frameworks

### MCP Communication Methods

#### **1️⃣ Stdio Protocol (Recommended for local services)**

Tools communicate via standard input/output streams.

**Using decorators** (cleaner approach):
```python
# weather_service.py (runs as separate process)
from mcp.server import Server
from mcp.types import TextContent, Tool
import json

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
        days: Number of days to forecast (1-7)
    
    Returns:
        Forecast summary
    """
    return f"{days}-day forecast for {location}"

if __name__ == "__main__":
    server.run()  # Starts stdio MCP server
```

**Using Tool class** (explicit, more control):
```python
# Manual registration (alternative)
import json
import sys
from dataclasses import dataclass

@dataclass
class Tool:
    name: str
    description: str
    params: dict  # {param_name: param_type}
    func: callable

tools = [
    Tool(
        name="get_weather",
        description="Get current weather for a location",
        params={"location": "string"},
        func=get_weather
    ),
]

# Read MCP request from stdin
request = json.loads(sys.stdin.readline())
tool_name = request["tool"]
params = request["params"]

# Find and execute tool
for tool in tools:
    if tool.name == tool_name:
        result = tool.func(**params)
        print(json.dumps({"result": result}))
        break
```

**Agent connects via stdio**:
```python
from agent_framework.mcp import StdioMcpServer

async def main() -> None:
    client = AzureOpenAIChatClient(...)
    
    # Connect to weather service via stdio
    weather_mcp = StdioMcpServer(
        command=["python", "weather_service.py"],
        name="weather_service"
    )
    
    agent = Agent(
        client=client,
        mcp_servers=[weather_mcp],
        instructions="You have access to weather tools",
    )
    
    response = await agent.run("What's the weather in NYC?")
    print(response)
```

**Use Stdio when:**
- ✅ Tools are on same machine
- ✅ Low latency needed
- ✅ Tools are scripts/services
- ✅ No network overhead wanted

---

#### **2️⃣ HTTP Protocol (Remote services)**

Tools communicate via HTTP REST API.

```python
# weather_api_server.py (runs as Flask/FastAPI service)
from fastapi import FastAPI

app = FastAPI()

@app.post("/tools/get_weather")
async def get_weather(location: str) -> dict:
    return {"weather": f"Sunny in {location}"}

# Run with: uvicorn weather_api_server:app --port 8000
```

**Agent connects via HTTP**:
```python
from agent_framework.mcp import HttpMcpServer

async def main() -> None:
    client = AzureOpenAIChatClient(...)
    
    # Connect to remote weather service
    weather_mcp = HttpMcpServer(
        base_url="http://localhost:8000",
        api_key="secret-key",  # Optional authentication
        name="weather_service"
    )
    
    agent = Agent(
        client=client,
        mcp_servers=[weather_mcp],
        instructions="You have weather tools",
    )
    
    response = await agent.run("Weather in Paris?")
    print(response)
```

**Use HTTP when:**
- ✅ Tools are remote/cloud
- ✅ Scale tools independently
- ✅ Different teams manage tools
- ✅ Reuse across many agents

---

### FAST MCP (Performance-optimized)

**FAST MCP** = Lightweight version of MCP for high-performance scenarios.

**Optimizations:**
- ✅ Reduced protocol overhead
- ✅ Binary protocol (not JSON text)
- ✅ Connection pooling
- ✅ Lower latency

```python
from agent_framework.mcp import FastMcpServer

async def main() -> None:
    client = AzureOpenAIChatClient(...)
    
    # Use FAST MCP for high-throughput tools
    tools_mcp = FastMcpServer(
        endpoints=["http://tools-service-1:9000", "http://tools-service-2:9000"],
        name="high_performance_tools",
        protocol="binary",  # Use binary protocol
        connection_pool_size=100,  # Reuse connections
    )
    
    agent = Agent(
        client=client,
        mcp_servers=[tools_mcp],
        instructions="Use tools for analysis",
    )
```

**Use FAST MCP when:**
- ✅ Tools called frequently
- ✅ Latency-sensitive applications
- ✅ High-throughput scenarios
- ✅ Need sub-100ms response times

---

## 🔧 Part 3: Tool Types & Protocols

### Tool Communication Patterns

```
┌─────────────────────────────────────────────────────┐
│          How Tools Receive Requests                │
├─────────────────────────────────────────────────────┤
│                                                     │
│ Local Function Call                                │
│ ├─ func(param1=value1, param2=value2)             │
│ └─ Instant Python execution                       │
│                                                     │
│ Stdio Stream (MCP)                                 │
│ ├─ {"tool": "name", "params": {...}}              │
│ ├─ Sent via stdin, response via stdout            │
│ └─ Used for local services                        │
│                                                     │
│ HTTP REST (MCP)                                    │
│ ├─ POST /tools/{tool_name}                        │
│ ├─ {"param1": value1, "param2": value2}          │
│ └─ Used for remote/cloud services                │
│                                                     │
│ OpenAPI/Swagger (Auto-discovered)                 │
│ ├─ Inspect service's /openapi.json               │
│ ├─ Automatically understand all endpoints        │
│ └─ Perfect for public APIs                       │
│                                                     │
└─────────────────────────────────────────────────────┘
```

### Tool Type Examples

**1️⃣ Data Retrieval Tools**
```python
# Local
def search_docs(query: str) -> str:
    return db.search(query)

# MCP/HTTP
# GET http://docs-service/search?q={query}
```

**2️⃣ Computation Tools**
```python
# Local
def analyze_sentiment(text: str) -> dict:
    return {"sentiment": "positive", "score": 0.95}

# MCP/HTTP  
# POST http://ml-service/sentiment {"text": text}
```

**3️⃣ Action Tools (State-changing)**
```python
# Local
def create_ticket(title: str, description: str) -> str:
    return db.create_ticket(title, description)

# MCP/HTTP
# POST http://jira-service/tickets {"title": title, "description": description}
```

**4️⃣ Integration Tools (Multi-step)**
```python
# Local
async def schedule_meeting(attendees: list, time: str) -> bool:
    # Step 1: Check calendars
    # Step 2: Send invites
    # Step 3: Confirm booking
    pass

# MCP/HTTP
# POST http://calendar-service/meetings {...}
```

---

## 📋 Choosing Tool Type: Local vs MCP

| Scenario | Best Choice | Why |
|----------|------------|-----|
| Simple Python function (calculate, format) | **Local Tool** | No overhead, instant |
| Reused across many agents | **MCP + HTTP** | Deploy once, use everywhere |
| External API (Slack, GitHub, Jira) | **MCP + HTTP** | Already remote, no deployment |
| Local file operations | **MCP + Stdio** | Low latency, same machine |
| High-frequency calls (1000s/sec) | **FAST MCP** | Optimized protocol |
| Sensitive operations (authentication) | **MCP + HTTP** | Isolated, centralized auth |
| Prototype/testing | **Local Tool** | Fastest to iterate |
| Production system | **MCP** | Scales independently |

---

## 🏗️ Building a Complete Tools System

### Architecture: Multi-Tool Setup

```python
import asyncio
from agent_framework import Agent, Tool
from agent_framework.mcp import StdioMcpServer, HttpMcpServer
from azure.identity import DefaultAzureCredential
from agent_framework.openai import AzureOpenAIChatClient

async def main() -> None:
    client = AzureOpenAIChatClient(
        endpoint="https://your-deployment.openai.azure.com/",
        model="gpt-4",
        credential=DefaultAzureCredential(),
    )
    
    # 1. Local tools (in-process)
    local_tools = [
        Tool(
            name="calculate",
            description="Perform math calculations",
            func=calculate_sum,
        ),
    ]
    
    # 2. Stdio MCP servers (local services)
    stdio_servers = [
        StdioMcpServer(
            command=["python", "weather_service.py"],
            name="weather"
        ),
    ]
    
    # 3. HTTP MCP servers (remote services)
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
        tools=local_tools,  # Local tools
        mcp_servers=stdio_servers + http_servers,  # MCP tools
        instructions="""You are a helpful agent.
You have access to:
- Local calculation tools
- Weather service (via MCP)
- Jira tickets (via HTTP MCP)

Use appropriate tools to help users.""",
    )
    
    # Agent can now use all tools seamlessly
    response = await agent.run(
        "Calculate 5+3, get NYC weather, and create a Jira ticket"
    )
    print(response)

if __name__ == "__main__":
    asyncio.run(main())
```

---

## ⚙️ Tool Best Practices

**1. Keep tools focused**
```python
# ❌ Bad: Does everything
def do_everything(action: str, ...):
    if action == "email": ...
    elif action == "schedule": ...

# ✅ Good: Atomic tools
Tool(name="send_email", func=send_email)
Tool(name="schedule_meeting", func=schedule_meeting)
```

**2. Clear descriptions** (agent reads these!)
```python
# ❌ Bad
Tool(name="calc", description="Math stuff", func=func)

# ✅ Good
Tool(
    name="calculate_tax",
    description="Calculate sales tax. Inputs: base_price (float in USD). Returns: tax amount (float).",
    func=calculate_tax
)
```

**3. Type hints everywhere**
```python
# ✅ Good: Clear types
def process_order(order_id: int, customer_id: int) -> bool:
    return True
```

**4. Error handling**
```python
# ✅ Good: Return errors, don't crash
def send_email(to: str, subject: str, body: str) -> dict:
    if not "@" in to:
        return {"success": False, "error": "Invalid email"}
    # Send...
    return {"success": True, "message_id": "123"}
```

**5. MCP server resilience**
```python
# ✅ Good: Handle server timeouts
http_server = HttpMcpServer(
    base_url="http://service:8000",
    timeout=5,  # 5 second timeout
    retry_count=3,  # Retry 3 times
    name="resilient_service"
)
```

---

## 🔐 Security Considerations

**Local tools:**
- ✅ Validate inputs
- ✅ Limit what tools can do
- ❌ Never pass untrusted code to `eval()`

**MCP servers:**
- ✅ Use HTTPS for HTTP MCP
- ✅ Require API keys/auth
- ✅ Validate all requests
- ✅ Rate limit tool calls
- ✅ Log tool usage for audit

---

## 🎯 Key Takeaways

✅ **Local tools** – Fast, in-process, good for prototypes

✅ **MCP servers** – Decouple tools, scale independently

✅ **Stdio MCP** – Low latency for local services

✅ **HTTP MCP** – Remote services and cloud APIs

✅ **FAST MCP** – High-performance tool calls

✅ **Mix and match** – Use all types in one agent

✅ **Clear descriptions** – Agent reads these to decide

✅ **Error handling** – Tools should fail gracefully

---

## 🔗 Related Modules

- [Module 1.9: Context Engineering for Agents](./09-CONTEXT-ENGINEERING.md) — Tool outputs enter context (management, ordering, security)
- [Module 1.8: Prompt Engineering for Agents](./08-PROMPT-ENGINEERING.md) — Tool descriptions affect prompt
- [Module 1.6: Memory Management](./06-MEMORY.md) — Memory search is a tool

---

**Next**: Learn about [Context Engineering](./09-CONTEXT-ENGINEERING.md) — how tool outputs fit into the context window and how to manage them efficiently.

**Official Docs**: [Azure AI Foundry Tools & MCP](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to)
