# Module 1.12: Production-Ready MCP Servers

> **This guide covers building Stdio and HTTP MCP servers for production.**

---

## Stdio MCP Servers (Local Services)

### Architecture Requirements

**Critical Rule**: Only valid JSON-RPC messages on stdout. Everything else breaks the protocol.

```python
import logging
import sys
from fastmcp import FastMCP

# MUST: Send all logs to stderr, NOT stdout
logging.basicConfig(stream=sys.stderr, level=logging.INFO)
log = logging.getLogger("my-server")

mcp = FastMCP("my-service")
```

### Production Pattern

```python
import logging
import sys
import httpx
from fastmcp import FastMCP

logging.basicConfig(stream=sys.stderr, level=logging.INFO)
log = logging.getLogger("service")
mcp = FastMCP("example-service")

# Reuse client across all tool calls
_client = None

async def get_http_client():
    global _client
    if _client is None:
        _client = httpx.AsyncClient(
            timeout=10,
            limits=httpx.Limits(max_connections=10)
        )
    return _client

@mcp.tool()
async def fetch_issue(issue_id: int) -> str:
    """Fetch an issue by numeric ID.
    
    Args:
        issue_id: The numeric issue ID (e.g., 42)
    
    Returns:
        Issue details as JSON string
    """
    try:
        client = await get_http_client()
        response = await client.get(f"https://api.example.com/issues/{issue_id}")
        response.raise_for_status()
        return response.text
    except httpx.HTTPStatusError as e:
        # Return error that model can see and self-correct
        raise ValueError(f"API returned {e.response.status_code}")
    except httpx.TimeoutException:
        raise ValueError("API timeout; please retry")
    except Exception as e:
        # Never leak internal details to model
        log.error(f"Unexpected error: {e}")
        raise ValueError("Internal server error")

@mcp.tool()
async def list_issues(
    limit: int = 10,
    offset: int = 0
) -> str:
    """List recent issues with pagination.
    
    Args:
        limit: Max issues to return (1-100)
        offset: Pagination offset
    
    Returns:
        JSON array of issues
    """
    if limit < 1 or limit > 100:
        raise ValueError("limit must be 1-100")
    if offset < 0:
        raise ValueError("offset must be >= 0")
    
    try:
        client = await get_http_client()
        response = await client.get(
            f"https://api.example.com/issues",
            params={"limit": limit, "offset": offset}
        )
        response.raise_for_status()
        return response.text
    except httpx.HTTPStatusError as e:
        raise ValueError(f"API returned {e.response.status_code}")
    except httpx.TimeoutException:
        raise ValueError("API timeout; please retry")

if __name__ == "__main__":
    mcp.run(transport="stdio")
```

### Best Practices for Stdio

**1. Credentials via Environment**
```python
import os

API_KEY = os.getenv("EXAMPLE_API_KEY")
if not API_KEY:
    raise ValueError("EXAMPLE_API_KEY environment variable required")
```

Client provides via config:
```json
{
  "command": ["python", "server.py"],
  "env": {
    "EXAMPLE_API_KEY": "secret-key"
  }
}
```

**2. Always Set Timeouts**
```python
# 10s for most APIs, 30s for large file operations
client = httpx.AsyncClient(timeout=10)
```

**3. Handle Errors Gracefully**
```python
# ✅ Good: Return actionable error
raise ValueError("API rate limited; retry in 60 seconds")

# ❌ Bad: Stack traces, secrets
raise ValueError(f"Error at line 42 in secret_handler: {full_traceback}")
```

**4. Cap Output Size**
```python
# If result is huge, truncate and paginate
MAX_RESULT_SIZE = 10000
if len(result) > MAX_RESULT_SIZE:
    result = result[:MAX_RESULT_SIZE] + "\n... (truncated)"
```

**5. Fast Startup**
```python
# ✅ Good: Lazy import heavy libs
@mcp.tool()
def analyze_text(text: str) -> dict:
    import sklearn  # Import only when tool is called
    return sklearn.analyze(text)

# ❌ Bad: Slow server startup
import sklearn  # At module level
```

**6. Reuse Connection Pools**
```python
# ✅ Good: One client per process
_client = httpx.AsyncClient(...)

@mcp.tool()
async def call1():
    return await _client.get("...")

@mcp.tool()
async def call2():
    return await _client.get("...")  # Reuses connection

# ❌ Bad: New client per call
@mcp.tool()
async def call1():
    client = httpx.AsyncClient()  # New connection
    return await client.get("...")
```

### Testing Stdio Servers

```python
# test_server.py
import pytest
from fastmcp import Client
from server import mcp

@pytest.mark.asyncio
async def test_fetch_issue():
    """Test tool function in-memory."""
    async with Client(mcp) as client:
        # Calls schema validation, no subprocess
        result = await client.call_tool("fetch_issue", {"issue_id": 42})
        assert "title" in result

@pytest.mark.asyncio
async def test_tools_list():
    """Contract test: tool names and schemas don't change."""
    async with Client(mcp) as client:
        tools = await client.list_tools()
        # Snapshot: compare against golden file
        assert len(tools) > 0
        assert any(t.name == "fetch_issue" for t in tools)
```

---

## HTTP MCP Servers (Remote Services)

### Architecture: Streamable HTTP

Modern MCP over HTTP uses:
- Single endpoint (e.g., `/mcp`) accepting POST and GET
- POST with `Accept: application/json, text/event-stream`
- Server replies with JSON or SSE stream
- **Stateless preferred** (scales horizontally)

### Production Setup

```python
from fastmcp import FastMCP
from fastapi import FastAPI
import httpx

mcp = FastMCP("remote-service")

# Reuse HTTP client for upstream calls
upstream_client = httpx.AsyncClient(
    timeout=10,
    limits=httpx.Limits(max_connections=100, max_keepalive_connections=20)
)

@mcp.tool()
async def search_issues(query: str, limit: int = 10) -> str:
    """Search issues by text query."""
    if limit < 1 or limit > 100:
        raise ValueError("limit must be 1-100")
    
    try:
        response = await upstream_client.get(
            "https://api.example.com/search",
            params={"q": query, "limit": limit}
        )
        response.raise_for_status()
        return response.text
    except httpx.HTTPStatusError as e:
        raise ValueError(f"Search failed: {e.response.status_code}")
    except httpx.TimeoutException:
        raise ValueError("Search timeout; please retry")

# Create ASGI app for production
app = mcp.http_app(path="/mcp")

# Run with:
# uvicorn server:app --host 0.0.0.0 --port 8000
# Then put behind reverse proxy (nginx/haproxy) with TLS
```

### Authentication & Authorization

```python
from fastmcp.server.auth import require_scopes
from fastmcp.server.middleware import AuthMiddleware

mcp = FastMCP("secure-service")

# Require "api" scope on all tool calls
mcp.add_middleware(AuthMiddleware(auth=require_scopes("api")))

@mcp.tool()
async def create_ticket(title: str, description: str) -> str:
    """Create a support ticket.
    
    Only users with 'api' scope can call this.
    """
    return f"Ticket created: {title}"

app = mcp.http_app(path="/mcp")
```

**Key Principles:**
- Validate token's **audience** (don't accept tokens for other services)
- Use **short-lived tokens** (15-60 min expiry)
- Scope tokens per tool or action
- **Never pass client token to upstream APIs** (huge security hole)

### Middleware Stack

```python
from fastmcp.server.middleware.error_handling import ErrorHandlingMiddleware
from fastmcp.server.middleware.rate_limiting import RateLimitingMiddleware
from fastmcp.server.middleware.logging import LoggingMiddleware
from fastmcp.server.auth import require_scopes
from fastmcp.server.middleware import AuthMiddleware

mcp = FastMCP("production-service")

# Order: Error handling first, then business logic
mcp.add_middleware(ErrorHandlingMiddleware())
mcp.add_middleware(RateLimitingMiddleware(calls_per_minute=60))
mcp.add_middleware(LoggingMiddleware())
mcp.add_middleware(AuthMiddleware(auth=require_scopes("api")))

app = mcp.http_app(path="/mcp")
```

Middleware runs left-to-right:
1. Error handling catches all exceptions
2. Rate limiting rejects over-limit requests
3. Logging records requests
4. Auth validates tokens

### Security Hardening

```python
from fastmcp import FastMCP

mcp = FastMCP("secure-service")

# Enable host/origin validation
app = mcp.http_app(
    path="/mcp",
    host_origin_protection=True  # Prevents DNS rebinding
)

@mcp.tool()
async def delete_user(user_id: int) -> str:
    """Delete a user (destructive operation).
    
    Marked as destructive so clients require user confirmation.
    """
    # Always validate authorization again, even with auth middleware
    if not await user_can_delete(user_id):
        raise ValueError("Not authorized to delete this user")
    
    # Validate input is in expected range
    if user_id < 1 or user_id > 999999:
        raise ValueError("Invalid user_id")
    
    # Use least-privilege credentials for upstream
    async with httpx.AsyncClient() as c:
        response = await c.delete(
            f"https://api.example.com/users/{user_id}",
            headers={"Authorization": f"Bearer {SERVICE_TOKEN}"}  # service token, not client's
        )
    
    return f"User {user_id} deleted"
```

**Security Checklist:**
- ✅ Validate `Origin` header
- ✅ Bind to `127.0.0.1` for local HTTP (not `0.0.0.0`)
- ✅ Enable `host_origin_protection=True`
- ✅ Validate & sanitize all inputs (SSRF, path traversal, injection)
- ✅ Use least-privilege upstream credentials
- ✅ No token passthrough to third parties
- ✅ Keep audit logs
- ✅ Guard against prompt injection in returned data

### Connection Pooling (Critical)

```python
import httpx
from contextlib import asynccontextmanager
from fastmcp import FastMCP

# Create ONCE at startup
upstream_client = httpx.AsyncClient(
    timeout=10,
    limits=httpx.Limits(
        max_connections=100,         # Total connections
        max_keepalive_connections=20  # Reused persistent
    )
)

mcp = FastMCP("pooled-service")

@mcp.tool()
async def call_api(endpoint: str) -> str:
    """Call upstream API."""
    response = await upstream_client.get(f"https://api.example.com/{endpoint}")
    return response.text

# Cleanup on shutdown
@app.on_event("shutdown")
async def shutdown():
    await upstream_client.aclose()

app = mcp.http_app(path="/mcp")
```

### Rate Limiting

```python
from fastmcp.server.middleware.rate_limiting import RateLimitingMiddleware

mcp = FastMCP("rate-limited-service")

# Per-authenticated-user rate limit
# (FastMCP middleware is per-process; use Redis for distributed)
mcp.add_middleware(RateLimitingMiddleware(calls_per_minute=60))

app = mcp.http_app(path="/mcp")
```

For distributed systems, use a gateway or Redis:
```python
# nginx gateway.conf
limit_req_zone $http_authorization zone=api:10m rate=60r/m;
limit_req zone=api burst=10;
```

### Monitoring & Observability

```python
import logging
import json
from uuid import uuid4
from fastmcp import FastMCP

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("service")

mcp = FastMCP("observable-service")

request_counter = {}
error_counter = {}

@mcp.tool()
async def search(query: str) -> str:
    """Search with observability."""
    request_id = str(uuid4())[:8]
    tool_name = "search"
    
    # Structured log entry
    log.info(json.dumps({
        "request_id": request_id,
        "tool": tool_name,
        "query_length": len(query),
        "timestamp": datetime.now().isoformat()
    }))
    
    try:
        result = await upstream_search(query)
        
        # Count success
        request_counter[tool_name] = request_counter.get(tool_name, 0) + 1
        
        return result
    except Exception as e:
        # Count error
        error_counter[tool_name] = error_counter.get(tool_name, 0) + 1
        
        log.error(json.dumps({
            "request_id": request_id,
            "tool": tool_name,
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }))
        raise

# Health checks
@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.get("/ready")
async def ready():
    return {"ready": True, "tools": len(await mcp.list_tools())}
```

**What to monitor:**
- **RED**: Rate (calls/min), Errors (count + types), Duration (p50, p95, p99)
- **Tools**: Active tools, schema changes, deprecations
- **Resources**: Active connections, SSE streams, memory/CPU
- **Upstream**: Latency, error rates, circuit breaker status

---

## Shared Best Practices

### Tool Definitions

```python
from typing import Annotated
from pydantic import Field
from fastmcp import FastMCP

mcp = FastMCP("well-defined-service")

@mcp.tool()
async def search_issues(
    query: Annotated[str, Field(description="Search text (supports AND, OR, NOT)")],
    limit: Annotated[int, Field(ge=1, le=100, description="Max results (1-100)")],
    offset: Annotated[int, Field(ge=0, description="Pagination offset")] = 0
) -> str:
    """Search issues by text query.
    
    Returns up to `limit` matching issues. Use when user asks to find, search,
    or list issues matching criteria.
    
    Example:
        search_issues(query="bug status:open", limit=10)
    """
    pass
```

**Guidelines:**
- Use **verb-noun names**: `search_issues`, `create_ticket`, `get_weather`
- Keep names **unique and stable** (treat as public API)
- Write descriptions for the **model** (when to use, what it returns)
- Keep tools **task-oriented**, not 1:1 API wrappers
- Limit tool count (each costs model context tokens)
- Set **annotations**: `readOnlyHint`, `destructiveHint`, `idempotentHint`

### Parameter Validation

```python
@mcp.tool()
async def calculate_tax(
    base_price: Annotated[float, Field(gt=0, description="Price in USD")],
    state: Annotated[str, Field(pattern="^[A-Z]{2}$", description="US state code")]
) -> dict:
    """Calculate sales tax for a state."""
    
    # Schema validation happens automatically, but validate semantics too
    allowed_states = ["CA", "NY", "TX"]
    if state not in allowed_states:
        raise ValueError(f"State {state} not supported")
    
    return {"base": base_price, "tax": calculate(base_price, state)}
```

**Key principle:** Schema ≠ security boundary. Always validate server-side.

### Error Handling

The MCP protocol distinguishes two error types:

```python
# 1. JSON-RPC error: Protocol/unknown tool/invalid params
# Caught at CLIENT level, model doesn't see
raise ValueError("unknown tool")  # Will become JSON-RPC error

# 2. Tool execution error: Returned with isError: true
# MODEL sees this and can self-correct
@mcp.tool()
async def process(data: str) -> str:
    if not data:
        raise ValueError("data is required")  # isError: true for model
    return process_it(data)
```

### Response Formats

```python
@mcp.tool()
async def get_report() -> dict:
    """Get a large report."""
    
    # Option 1: Small result, return as text
    return {"content": "Here is the report..."}
    
    # Option 2: Large result, return resource link
    # (clients fetch artifact separately)
    return {
        "content": "Report available at the link below",
        "resource_link": {
            "uri": "https://api.example.com/reports/123.pdf",
            "mimeType": "application/pdf"
        }
    }
    
    # Option 3: Structured JSON with schema validation
    return {
        "content": json.dumps({"issues": [...]}),
        "structuredContent": {"issues": [...]}
    }
```

### Versioning

```python
from fastmcp import FastMCP

mcp = FastMCP(
    "my-service",
    serverInfo={
        "name": "my-service",
        "version": "2.1.0"  # Semver
    }
)

@mcp.tool()
async def search(
    query: str,
    limit: int = 10,
    # New optional params in minor versions
    sort_by: str = "relevance",
    include_archived: bool = False
) -> str:
    """Search (v2.0+: added sort_by param)."""
    pass
```

**Strategy:**
- Treat tool names & schemas as **public APIs**
- Add optional params for new features (not breaking)
- Deprecate via descriptions first, remove in major version
- Emit `notifications/tools/list_changed` on runtime changes
- For HTTP: use versioned paths like `/v2/mcp` for breaking changes

---

## Production Deployment Checklist

**Stdio (Local)**
- [ ] No logging/prints to stdout
- [ ] All logs to stderr with structured format
- [ ] Credentials via environment, not tool args
- [ ] Timeouts on all upstream calls
- [ ] Error messages are actionable, no stack traces
- [ ] Output size capped
- [ ] Fast startup (lazy imports)
- [ ] One HTTP client/DB pool per process
- [ ] Contract tests for tool schemas
- [ ] Shipped as `uvx pkg` or Docker image

**HTTP (Remote)**
- [ ] Auth middleware configured
- [ ] Rate limiting enabled
- [ ] Error handling middleware first in stack
- [ ] Connection pooling with limits
- [ ] No token passthrough to upstream
- [ ] `host_origin_protection=True`
- [ ] `/health` and `/ready` endpoints
- [ ] Structured JSON logging with request IDs
- [ ] RED metrics per tool (rate, errors, duration)
- [ ] OpenTelemetry tracing
- [ ] Graceful shutdown drains SSE streams
- [ ] Behind reverse proxy with TLS

---

## Related

- [Module 1.7: Tools](./07-TOOLS.md) — Overview of tool types
- [Module 1.10: Prompt Engineering](./10-PROMPT-ENGINEERING.md) — Tool descriptions affect prompts
- [Module 1.11: Context Engineering](./11-CONTEXT-ENGINEERING.md) — Tool outputs enter context

---

**Official Resources:**
- [MCP Specification](https://modelcontextprotocol.io/specification)
- [FastMCP Deployment Docs](https://gofastmcp.com/docs/deployment/http)
- [MCP Security Best Practices](https://modelcontextprotocol.io/docs/tutorials/security/security_best_practices)
