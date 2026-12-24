# Converting from AutoGen to Microsoft Agent Framework (MAF)

**Reference**: https://learn.microsoft.com/en-us/agent-framework/

> **Important**: AutoGen ≠ MAF. They are completely different frameworks from Microsoft. This guide converts the documentation from AutoGen (incorrect) to MAF (correct).

---

## 🚀 Quick Reference: AutoGen → MAF Conversion

### Installation
```bash
# OLD (AutoGen - INCORRECT)
pip install pyautogen

# NEW (MAF - CORRECT)
pip install agent-framework
```

### Core Concept: Agent Execution Model
- **AutoGen**: Synchronous message passing with `UserProxyAgent` orchestration
- **MAF**: Async/await with `Agent.run()` - modern, Python-native

---

## Pattern 1: Simple Agent

### ❌ AutoGen (OLD - WRONG)
```python
from autogen import AssistantAgent, UserProxyAgent

agent = AssistantAgent(
    name="assistant",
    llm_config={"model": "gpt-4", "api_key": "..."}
)
user_proxy = UserProxyAgent(name="user", human_input_mode="NEVER")
user_proxy.initiate_chat(agent, message="Your task here")
```

### ✅ MAF (NEW - CORRECT)
```python
import asyncio
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient

async def main() -> None:
    agent = Agent(
        client=OpenAIChatClient(),
        instructions="You are a helpful AI assistant."
    )
    result = await agent.run("Your task here")
    print(result)

if __name__ == "__main__":
    asyncio.run(main())
```

**What changed**:
- Removed `UserProxyAgent` - MAF doesn't need it
- Removed `llm_config` dict - MAF uses explicit client objects
- Changed synchronous `initiate_chat()` → async `await agent.run()`
- Wrapped in `asyncio.run(main())`

---

## Pattern 2: Agent with Tools

### ❌ AutoGen (OLD - WRONG)
```python
from autogen import AssistantAgent, register_function_for_executor

def search(query: str) -> str:
    return f"Results for {query}"

agent = AssistantAgent(
    name="assistant",
    llm_config={"model": "gpt-4"}
)
register_function_for_executor(search, agent)

user = UserProxyAgent(name="user", human_input_mode="NEVER")
user.initiate_chat(agent, message="Search for Python documentation")
```

### ✅ MAF (NEW - CORRECT)
```python
import asyncio
from typing import Annotated
from pydantic import Field
from agent_framework import Agent, tool
from agent_framework.openai import OpenAIChatClient

@tool(description="Search for information")
def search(
    query: Annotated[str, Field(description="The search query")]
) -> str:
    """Search for information"""
    return f"Results for {query}"

async def main() -> None:
    agent = Agent(
        client=OpenAIChatClient(),
        tools=[search],  # Pass tools directly in list
        instructions="You are a search assistant. Use the search tool to find information."
    )
    result = await agent.run("Search for Python documentation")
    print(result)

if __name__ == "__main__":
    asyncio.run(main())
```

**What changed**:
- Removed `register_function_for_executor()` → pass `tools=[]` to Agent
- Added `@tool` decorator (or just use plain function - framework detects it)
- Use `Annotated` with `Field` for parameter descriptions
- Much cleaner and more Pythonic

---

## Pattern 3: Azure OpenAI Integration

### ❌ AutoGen (OLD - WRONG)
```python
from autogen import AssistantAgent

agent = AssistantAgent(
    name="assistant",
    llm_config={
        "model": "gpt-4",
        "api_key": "YOUR_KEY",
        "base_url": "https://your-deployment.openai.azure.com/"
    }
)
```

### ✅ MAF (NEW - CORRECT)
```python
import asyncio
from azure.identity import DefaultAzureCredential
from agent_framework import Agent
from agent_framework.openai import AzureOpenAIChatClient

async def main() -> None:
    agent = Agent(
        client=AzureOpenAIChatClient(
            endpoint="https://your-deployment.openai.azure.com/",
            model="gpt-4",
            credential=DefaultAzureCredential()
        ),
        instructions="You are a helpful assistant."
    )
    result = await agent.run("Your task")
    print(result)

if __name__ == "__main__":
    asyncio.run(main())
```

**What changed**:
- Explicit `AzureOpenAIChatClient` class (not hidden in dict)
- Uses `DefaultAzureCredential()` for authentication
- Much clearer and more secure

---

## Pattern 4: Multi-Turn Conversations (Session Management)

### ❌ AutoGen (OLD - WRONG)
```python
from autogen import ConversableAgent

agent = ConversableAgent(
    name="agent",
    llm_config={"model": "gpt-4"}
)
messages = agent.chat_messages  # Raw message list
```

### ✅ MAF (NEW - CORRECT)
```python
import asyncio
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient

async def main() -> None:
    agent = Agent(
        client=OpenAIChatClient(),
        instructions="You are a helpful assistant."
    )
    
    # Create a session to maintain conversation history
    session = agent.create_session()
    
    # First turn
    response1 = await agent.run("My name is Alice and I love hiking.", session=session)
    print(response1)
    
    # Second turn - agent remembers context from session
    response2 = await agent.run("What do you remember about me?", session=session)
    print(response2)

if __name__ == "__main__":
    asyncio.run(main())
```

**What changed**:
- Use `agent.create_session()` for state management
- Pass `session=session` to `agent.run()`
- MAF automatically manages conversation history
- Much more robust than raw `chat_messages`

---

## Pattern 5: Microsoft Foundry (Azure AI Projects)

### ✅ MAF with Microsoft Foundry (RECOMMENDED)
```python
import asyncio
from agent_framework import Agent
from agent_framework.foundry import FoundryChatClient
from azure.identity import AzureCliCredential

async def main() -> None:
    agent = Agent(
        client=FoundryChatClient(
            project_endpoint="https://your-account.services.ai.azure.com/api/projects/your-project",
            model="gpt-6-luna",
            credential=AzureCliCredential(),
        ),
        instructions="You are a helpful assistant. Keep your answers brief.",
    )
    result = await agent.run("What is the largest city in France?")
    print(result)

if __name__ == "__main__":
    asyncio.run(main())
```

**Benefits of Foundry**:
- Enterprise-grade security
- Better monitoring and logging
- Integrated deployment
- Preferred for production

---

## Pattern 6: Streaming Responses

### ✅ MAF Streaming (NEW)
```python
import asyncio
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient

async def main() -> None:
    agent = Agent(
        client=OpenAIChatClient(),
        instructions="You are a storyteller."
    )
    
    # Stream the response as it's generated
    async for chunk in agent.run_streaming("Tell me a story about Python"):
        print(chunk, end="", flush=True)
    print()  # New line after streaming

if __name__ == "__main__":
    asyncio.run(main())
```

---

## Key Differences Summary

| Feature | AutoGen | MAF |
|---------|---------|-----|
| **Library Import** | `from autogen import ...` | `from agent_framework import ...` |
| **Main Agent Class** | `AssistantAgent` | `Agent` |
| **LLM Configuration** | Dict-based `llm_config` | Explicit `OpenAIChatClient()` or `AzureOpenAIChatClient()` |
| **Execution Model** | Synchronous `initiate_chat()` | Async `await agent.run()` |
| **Tool Registration** | `register_function_for_executor()` | `@tool` decorator or pass `tools=[]` |
| **Tool Descriptions** | String descriptions in comments | Python type hints + `Annotated[type, Field(description=...)]` |
| **Multi-turn Context** | Manual `chat_messages` list | `agent.create_session()` for automatic state |
| **Multi-agent** | `GroupChat` + `GroupChatManager` | `Workflow` for explicit orchestration |
| **Azure OpenAI** | Via `llm_config` params | `AzureOpenAIChatClient()` class |
| **Streaming** | Not standard | `await agent.run_streaming()` |
| **Production Enterprise** | Not designed for it | Foundry integration, monitoring, security |

---

## Migration Checklist

✅ **Imports**: Replace `from autogen import ...` → `from agent_framework import ...`

✅ **Agent Class**: Change `AssistantAgent` → `Agent`

✅ **Remove UserProxyAgent**: Delete all `UserProxyAgent` instances - not needed in MAF

✅ **LLM Config**: Delete `llm_config={}` dicts - create `OpenAIChatClient()` instead

✅ **Execution**: Change synchronous `initiate_chat()` → `async def main()` with `await agent.run()`

✅ **Wrapping**: Add `asyncio.run(main())` at module level

✅ **Tools**: Remove `register_function_for_executor()` - use `@tool` decorator or `tools=[]` parameter

✅ **Parameter Descriptions**: Use `Annotated[type, Field(description=...)]` instead of string descriptions

✅ **Sessions**: Use `agent.create_session()` for multi-turn conversations

✅ **Multi-Agent**: Replace `GroupChat` with `Workflow` pattern (or sequential agent calls)

✅ **Verify**: Test with `python your_script.py` - ensure no `autogen` imports remain

---

## Testing After Conversion

```bash
# 1. Install MAF
pip install agent-framework

# 2. Set up environment
export OPENAI_API_KEY="your-key"
# OR for Azure:
az login
export AZURE_OPENAI_ENDPOINT="https://your-deployment.openai.azure.com/"

# 3. Run your script
python your_converted_script.py

# 4. Verify - check output has no "No module named 'autogen'" errors
```

---

## Official References

📚 **Microsoft Agent Framework**:
- **Main Docs**: https://learn.microsoft.com/en-us/agent-framework/
- **GitHub**: https://github.com/microsoft/agent-framework
- **Python Samples**: https://github.com/microsoft/agent-framework/tree/main/python/samples
- **AutoGen Migration Guide**: https://learn.microsoft.com/en-us/agent-framework/migration-guide/from-autogen/

🔧 **Tool Integration**:
- Function Tools: https://learn.microsoft.com/en-us/agent-framework/agents/tools/function-tools
- All Tool Types: https://learn.microsoft.com/en-us/agent-framework/agents/tools/

📋 **Concepts**:
- Agents: https://learn.microsoft.com/en-us/agent-framework/concepts/agents/
- Workflows: https://learn.microsoft.com/en-us/agent-framework/concepts/workflows/
- Multi-turn Conversations: https://learn.microsoft.com/en-us/agent-framework/get-started/multi-turn

---

## Why This Matters for Interview Prep

Using **MAF** (not AutoGen) demonstrates:
- ✅ You understand **modern async Python** (not callbacks/synchronous patterns)
- ✅ You know **production enterprise frameworks** (Foundry integration, security)
- ✅ You can build **type-safe agents** with proper validation
- ✅ You understand **Microsoft's current direction** in agent frameworks
- ✅ You can explain **why they deprecated AutoGen** in favor of MAF

**Interview tip**: When asked about agents, mention:
> "I'd use Microsoft Agent Framework with async/await, not AutoGen. It's the successor combining AutoGen's simplicity with Semantic Kernel's enterprise features."
