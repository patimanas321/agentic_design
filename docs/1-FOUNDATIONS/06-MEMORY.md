# Module 1.6: Memory Management in MAF + Azure AI Foundry

> **Important**: This course uses **MAF (Microsoft Agent Framework) hosted in Azure AI Foundry**, which provides enterprise-grade memory persistence, multi-user isolation, and automatic memory consolidation.

## 🧠 What is Memory in Agents?

Memory lets agents **learn from past interactions and build continuity**. Without it, every conversation starts from scratch. With it, agents can:

- 🔄 Retain user preferences across sessions
- 📚 Reference previous conversations
- 🎯 Personalize responses based on history
- 💾 Maintain long-term context
- 🔐 Keep user data isolated and secure

---

## 📊 Three Types of Memory

| Memory Type | Lifespan | Purpose |
|---|---|---|
| **Chat Summary** | Current session | Condensed conversation summaries |
| **User Profile** | Long-term | Key preferences & attributes |
| **Procedural Memory** | Long-term | Learned patterns from success |

---

## 💬 Conversation History (Not the Same as Memory)

**History** is the full record of one chat: messages, tool calls and replies. **Memory** is what the agent remembers about a user across chats.

### Where is it stored?

For a MAF agent hosted in Foundry with the **Responses** protocol, **Foundry stores it for you**, outside your container. It survives restarts and scale-to-zero.

```mermaid
flowchart TD
    U([User message + conversation ID]) --> F["Foundry loads the history"]
    F --> A["Your MAF agent<br/>in its container"]
    A --> S["Foundry saves the new messages"]
    S --> R([Reply])
    F <--> DB[("Cosmos DB")]
    S --> DB

    classDef agent fill:#bbdefb,stroke:#1565c0,color:#000
    classDef managed fill:#eeeeee,stroke:#616161,color:#000
    class A agent
    class F,S,DB managed
```

| Foundry setup | Where the history is | Kept for |
|---------------|----------------------|----------|
| **Basic** | Cosmos DB managed by Microsoft | 60 days, then deleted |
| **Standard** | Cosmos DB in your own subscription | 60 days by default; you can change it |

### How to use it

**In the agent:** the host handles history, so tell the model service not to keep a second copy.

```python
agent = Agent(
    client=client,
    instructions="You are a helpful assistant.",
    default_options={"store": False},
)
ResponsesHostServer(agent).run()
```

**In the calling app:** create one conversation and reuse its ID.

```python
openai_client = project.get_openai_client(agent_name="my-agent")
conversation = openai_client.conversations.create()

openai_client.responses.create(
    input="My laptop is slow",
    extra_body={"conversation": conversation.id},
)
openai_client.responses.create(
    input="I already restarted it",      # the agent remembers the laptop
    extra_body={"conversation": conversation.id},
)
```

### Good to know

- **Other protocols:** with Invocations, Foundry stores no history. You save it yourself, for example in Cosmos DB.
- **Outside Foundry:** MAF keeps history in the `AgentSession`, in memory by default. Use a custom history provider to save it to a database.
- **Conversation is not session:** a conversation holds the messages. A session is the container's sandbox and files, deleted after 30 days without use.
- **Many users:** Foundry keeps each caller's history private. If your app calls for its users, send the signed-in user's ID in `x-ms-user-identity`.
- **Long chats:** more history means more tokens on every call. Use MAF [compaction](https://learn.microsoft.com/en-us/agent-framework/concepts/agents/conversations/compaction) to trim or summarize it.

**Sources:** [Host MAF agents](https://learn.microsoft.com/en-us/azure/foundry/how-to/develop/framework-hosted-agents) · [Sessions and conversations](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents) · [Storage and retention](https://learn.microsoft.com/en-us/azure/foundry/agents/faq) · [MAF storage](https://learn.microsoft.com/en-us/agent-framework/concepts/agents/conversations/storage)

---

## 🚀 Step 1: Create a Memory Store

A Memory Store is the container for all memories.

### Setup Environment Variables

```bash
export FOUNDRY_PROJECT_ENDPOINT="https://{account}.services.ai.azure.com/api/projects/{project-name}"
export MEMORY_STORE_CHAT_MODEL_DEPLOYMENT_NAME="gpt-5.2"
export MEMORY_STORE_EMBEDDING_MODEL_DEPLOYMENT_NAME="text-embedding-3-small"
```

### Create the Store

```python
import os
import asyncio
from datetime import timedelta
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MemoryStoreDefaultDefinition, MemoryStoreDefaultOptions
from azure.identity import DefaultAzureCredential

async def create_memory_store() -> str:
    """Create a memory store in Azure AI Foundry."""
    
    project_client = AIProjectClient(
        endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"],
        credential=DefaultAzureCredential(),
    )
    
    # Configure what to remember
    options = MemoryStoreDefaultOptions(
        chat_summary_enabled=True,
        user_profile_enabled=True,
        procedural_memory_enabled=True,
        default_ttl_seconds=timedelta(days=30),
        user_profile_details="Track: communication style, interests, experience level. Avoid: age, financial data"
    )
    
    # Create the store
    definition = MemoryStoreDefaultDefinition(
        chat_model=os.environ["MEMORY_STORE_CHAT_MODEL_DEPLOYMENT_NAME"],
        embedding_model=os.environ["MEMORY_STORE_EMBEDDING_MODEL_DEPLOYMENT_NAME"],
        options=options
    )
    
    memory_store = project_client.beta.memory_stores.create(
        name="customer_support_memory",
        definition=definition,
        description="Memory store for customer support agent"
    )
    
    print(f"✅ Created: {memory_store.name}")
    return memory_store.name

if __name__ == "__main__":
    asyncio.run(create_memory_store())
```

### Two Core Models

**Chat Model (`gpt-5.2`)**: Decides what to remember
- Summarizes conversations
- Extracts user preferences
- Learns patterns

**Embedding Model (`text-embedding-3-small`)**: Makes memories searchable
- Semantic search (meaning-based, not keyword)
- Finds similar memories via vector similarity

---

## 🔗 Step 2: Attach Memory Tool to Agent

Memory is just another tool that agents use:

```python
import asyncio
from azure.identity import DefaultAzureCredential
from agent_framework import Agent, Tool
from agent_framework.openai import AzureOpenAIChatClient
from azure.ai.projects.models import MemorySearchPreviewTool

async def main() -> None:
    client = AzureOpenAIChatClient(
        endpoint="https://your-deployment.openai.azure.com/",
        model="gpt-4",
        credential=DefaultAzureCredential(),
    )
    
    # Create memory tool pointing to your store
    memory_tool = MemorySearchPreviewTool(
        memory_store_name="customer_support_memory",
        scope="{{$userId}}",  # Auto-isolate per user
        update_delay=1,  # Dev: 1 sec, Prod: 300 sec
    )
    
    # Create agent with memory access
    agent = Agent(
        client=client,
        tools=[
            Tool(
                name="search_memory",
                description="Search customer memory for context",
                func=memory_tool,
            ),
        ],
        instructions="""Use the search_memory tool to:
1. RECALL previous issues
2. PERSONALIZE responses
3. AVOID repeating solutions
4. LEARN from interactions""",
    )
    
    # Run with user ID for memory isolation
    response = await agent.run(
        "What did I ask before about Python?",
        headers={"x-memory-user-id": "user_123"}
    )
    print(f"Agent: {response}")

if __name__ == "__main__":
    asyncio.run(main())
```

### Sharing a Store Across Multiple Agents

**Key Point**: One memory store can serve many agents:

```python
# Support agent and Sales agent both use same store
support_agent = Agent(
    client=client,
    tools=[Tool(
        name="search_memory",
        func=MemorySearchPreviewTool(
            memory_store_name="customer_support_memory",  # ← Same
            scope="{{$userId}}"
        ),
    )],
    instructions="You are support..."
)

sales_agent = Agent(
    client=client,
    tools=[Tool(
        name="search_memory",
        func=MemorySearchPreviewTool(
            memory_store_name="customer_support_memory",  # ← Same!
            scope="{{$userId}}"
        ),
    )],
    instructions="You are sales..."
)
```

**Benefits**:
- ✅ Continuity across agents
- ✅ Shared learning
- ✅ Lower cost
- ✅ Automatic per-user isolation via `{{$userId}}`

---

## 💬 Step 3: How Memory Works

Agent automatically uses memory during conversations:

```
Conversation 1:
  User: "I prefer Python code examples"
  Agent: Uses memory tool to understand request
  Agent: Stores preference automatically
  
Conversation 2 (later):
  User: "Help with coding"
  Agent: Searches memory → finds "prefers Python examples"
  Agent: Personalizes response without being asked again
```

Memory operates via `update_delay`:
- Dev: `update_delay=1` (1 second, for fast testing)
- Prod: `update_delay=300` (5 minutes, reduces API calls)

---

## 🔐 Direct Memory Management (Advanced)

### What Is This Really?

**Direct Memory Management = Managing persistent data OUTSIDE the agent's conversation loop**

Normal flow:
```
User → Agent → (Agent decides) → Uses Memory Tool → Data stored
```

Direct Management flow:
```
Admin/Developer → Direct API → Memory Store (bypasses agent)
```

**Why?** Sometimes you need to:
- 📝 Add persistent instructions/data the agent didn't learn
- 🗑️ Remove/redact data the agent shouldn't remember
- ✏️ Fix memories that are wrong
- 🔍 Review/audit what's stored
- ⏰ Bulk operations (import 10k customers at once)

**Think of it as**: Loading/editing a database table outside of an application UI.

### When to Use Direct Memory Management

**Common scenarios**:

| Scenario | Action |
|----------|--------|
| **User requests "delete all my data"** | Search & delete memories (GDPR) |
| **Importing 10,000 customers' preferences** | Bulk-create memory items |
| **Agent learned wrong preference** | Update/fix the memory |
| **Pre-load VIP customer data** | Create memories before agent interaction |
| **Accidentally stored credit card** | Search & delete sensitive data |
| **Compliance review** | Search to verify safe data only |

### Code Examples

For manual control over memories:



```python
# Create memory directly
await project_client.beta.memory_items.create(
    memory_store_name="customer_support_memory",
    scope=user_id,
    content="User prefers async/await",
    type="user_preference"
)

# Search memories
results = await project_client.beta.memory_items.search(
    memory_store_name="customer_support_memory",
    scope=user_id,
    query="Python preferences",
    top_k=5
)

# Update memory
await project_client.beta.memory_items.update(
    memory_store_name="customer_support_memory",
    scope=user_id,
    memory_item_id=item_id,
    content="Updated preference"
)

# Delete memory (GDPR compliance)
await project_client.beta.memory_items.delete(
    memory_store_name="customer_support_memory",
    scope=user_id,
    memory_item_id=item_id
)
```

---

## ⚙️ Configuration Best Practices

| Setting | Development | Production |
|---------|---|---|
| `update_delay` | 1 second | 300 seconds (5 min) |
| `default_ttl_seconds` | 7 days | 30-90 days |
| `scope` | Direct user ID | `{{$userId}}` |
| `chat_summary_enabled` | ✅ | ✅ |
| `user_profile_enabled` | ✅ | ✅ |
| `procedural_memory_enabled` | ✅ | ✅ |

---

## 🏗️ Memory Store vs Vector Database (Reference)

| Feature | Vector DB | Memory Store |
|---------|-----------|--------------|
| **Semantic search** | ✅ Yes | ✅ Yes |
| **Automatic summarization** | ❌ No | ✅ Yes |
| **User profile extraction** | ❌ No | ✅ Yes |
| **Procedural learning** | ❌ No | ✅ Yes |
| **Multi-user isolation** | ❌ No | ✅ Yes |
| **TTL/expiration** | ❌ No | ✅ Yes |

**TL;DR**: Memory Store is a managed service that handles everything automatically. Vector DB is just the search layer.

---

## 🎯 Key Takeaways

✅ Memory makes agents useful — without it, every conversation starts from scratch

✅ Three types: Chat Summary (auto), User Profile (auto), Procedural Memory (auto)

✅ One memory store can serve many agents

✅ Per-user isolation is built-in with `{{$userId}}`

✅ Access via agent tool (automatic) or direct APIs (manual)

✅ Automatic consolidation, search, and lifecycle management

---

## 🔗 Related Modules

- [Module 1.11: Context Engineering for Agents](./11-CONTEXT-ENGINEERING.md) — Design what agents see (retrieval, ordering, optimizing memory search)
- [Module 1.10: Prompt Engineering for Agents](./10-PROMPT-ENGINEERING.md) — Write clear instructions
- [Module 1.7: Tools & MCP Servers](./07-TOOLS.md) — Implement tool calls to access memory

---

**Next**: Learn about [Context Engineering](./11-CONTEXT-ENGINEERING.md) — optimizing what agents see and how memory fits into the context window.

**Official Docs**: [Azure AI Foundry Memory Documentation](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/memory-usage)
