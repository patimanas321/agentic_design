# Module 1.6: Memory Management in MAF + Azure AI Foundry

> **Important**: This course uses **MAF (Microsoft Agent Framework) hosted in Azure AI Foundry**, which provides enterprise-grade memory persistence, multi-user isolation, and automatic memory consolidation.

## 🧠 What is Memory in Agents?

Memory is how agents **learn from past interactions and build continuity**. Without memory, every conversation starts from scratch. With memory, agents can:

- 🔄 Retain user preferences across sessions
- 📚 Reference previous conversations
- 🎯 Personalize responses based on history
- 💾 Maintain long-term context
- 🔐 Keep user data isolated and secure

---

## 📊 Three Types of Memory

| Memory Type | Lifespan | Purpose | Example |
|---|---|---|---|
| **Working Memory** | Current session | Immediate context for current task | "User just asked about Python" |
| **User Profile** | Long-term (persistent) | Key user preferences & attributes | "User prefers concise answers" |
| **Procedural Memory** | Long-term (persistent) | Learned patterns and processes | "User likes examples before explanations" |

---

## 🏗️ What is Memory Store? (It's More Than a Vector DB)

**Common Misconception**: Memory Store = Vector Database

**Reality**: Memory Store is a **managed memory service** that uses vector databases, but provides much more:

```
Memory Store Architecture:

┌─────────────────────────────────────────┐
│   Azure AI Foundry Memory Store         │
├─────────────────────────────────────────┤
│                                         │
│  🧠 Automatic Consolidation Layer       │
│  ├─ Summarizes conversations            │
│  ├─ Extracts user preferences           │
│  └─ Learns procedural patterns          │
│                                         │
│  🔍 Vector Database Layer               │
│  ├─ Embedding model converts text→vectors
│  ├─ Semantic search (not just keyword)  │
│  └─ Similarity matching                 │
│                                         │
│  🛡️ Multi-Tenant Management Layer      │
│  ├─ Per-user isolation via scope        │
│  ├─ Access control                      │
│  └─ Data separation                     │
│                                         │
│  ⏰ Lifecycle Management Layer           │
│  ├─ TTL (auto-expiration)               │
│  ├─ Retention policies                  │
│  └─ Compliance (GDPR, etc.)            │
│                                         │
└─────────────────────────────────────────┘
```

**What Memory Store Does (Vector DB Only Does Search)**:

| Feature | Vector DB | Memory Store |
|---------|-----------|--------------|
| **Store vectors** | ✅ Yes | ✅ Yes |
| **Semantic search** | ✅ Yes | ✅ Yes |
| **Automatic summarization** | ❌ No | ✅ Yes |
| **User profile extraction** | ❌ No | ✅ Yes |
| **Procedural learning** | ❌ No | ✅ Yes |
| **Multi-user isolation** | ❌ No | ✅ Yes ({{$userId}}) |
| **TTL/expiration** | ❌ No | ✅ Yes |
| **Update delay** | ❌ N/A | ✅ Yes (batch consolidation) |
| **Compliance/GDPR** | ❌ Manual | ✅ Automatic |

**Example: Vector DB vs Memory Store**

Using a plain vector database:
```python
# Manual work - you do everything
embeddings = embedding_model.embed("User prefers Python")
vector_db.insert(embeddings)
# Problem: Need to manually extract, summarize, manage users
```

Using Foundry Memory Store:
```python
# Automatic - Foundry handles everything
agent = Agent(
    tools=[MemorySearchTool(memory_store="my_store")],
)
# Foundry automatically:
# 1. Extracts that "User prefers Python"
# 2. Embeds it for semantic search
# 3. Isolates to that user's scope
# 4. Expires after TTL
# 5. Learns patterns from success
```

---

## 🚀 Step 1: Create a Memory Store

A Memory Store is the container for all memories. Create one per agent.

### Setup Environment Variables

```bash
# Azure credentials
export FOUNDRY_PROJECT_ENDPOINT="https://{account}.services.ai.azure.com/api/projects/{project-name}"
export MEMORY_STORE_CHAT_MODEL_DEPLOYMENT_NAME="gpt-5.2"
export MEMORY_STORE_EMBEDDING_MODEL_DEPLOYMENT_NAME="text-embedding-3-small"
```

### Create the Memory Store with Python

```python
import os
import asyncio
from datetime import timedelta
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import (
    MemoryStoreDefaultDefinition,
    MemoryStoreDefaultOptions
)
from azure.identity import DefaultAzureCredential

async def create_memory_store() -> str:
    """Create a memory store in Azure AI Foundry."""
    
    # Initialize project client
    project_client = AIProjectClient(
        endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"],
        credential=DefaultAzureCredential(),
    )
    
    memory_store_name = "customer_support_memory"
    
    # Configure memory store options
    # These options tell Foundry what types of info to track
    options = MemoryStoreDefaultOptions(
        chat_summary_enabled=True,  # Summarize conversations
        user_profile_enabled=True,  # Track user preferences
        procedural_memory_enabled=True,  # Learn user patterns
        default_ttl_seconds=timedelta(days=30),  # Keep memories 30 days
        user_profile_details=(
            "Track: communication style preference, topic interests, "
            "technical level, and previous problems solved. "
            "Avoid: age, financial data, precise location, credentials"
        )
    )
    
    # Define the memory store
    definition = MemoryStoreDefaultDefinition(
        chat_model=os.environ["MEMORY_STORE_CHAT_MODEL_DEPLOYMENT_NAME"],
        embedding_model=os.environ["MEMORY_STORE_EMBEDDING_MODEL_DEPLOYMENT_NAME"],
        options=options
    )
    
    # Create the store
    memory_store = project_client.beta.memory_stores.create(
        name=memory_store_name,
        definition=definition,
        description="Memory store for customer support agent"
    )
    
    print(f"✅ Created memory store: {memory_store.name}")
    return memory_store.name

# Run it
if __name__ == "__main__":
    asyncio.run(create_memory_store())
```

**What This Does**:
1. ✅ Authenticates to Azure AI Foundry
2. ✅ Creates a persistent memory store
3. ✅ Configures what to remember (user preferences, conversation summaries)
4. ✅ Sets 30-day expiration for old memories
5. ✅ Specifies what NOT to remember (privacy-sensitive data)

---

## 🔗 Step 2: Attach Memory Search Tool to Agent

The agent needs a tool to access the memory store.

```python
import os
import asyncio
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import (
    MemorySearchPreviewTool,
    PromptAgentDefinition
)
from azure.identity import DefaultAzureCredential

async def create_agent_with_memory() -> str:
    """Create an agent that can read and write to memory."""
    
    project_client = AIProjectClient(
        endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"],
        credential=DefaultAzureCredential(),
    )
    
    memory_store_name = "customer_support_memory"
    
    # Create the memory search tool
    # scope controls WHO this memory belongs to (per-user isolation)
    memory_tool = MemorySearchPreviewTool(
        memory_store_name=memory_store_name,
        scope="{{$userId}}",  # Automatically resolves to current user
        update_delay=1,  # Wait 1 second before saving new memories
        # (In production, use 300 seconds = 5 minutes)
    )
    
    # Create the agent with memory access
    agent = project_client.agents.create_version(
        agent_name="CustomerSupportAgent",
        definition=PromptAgentDefinition(
            model=os.environ["MEMORY_STORE_CHAT_MODEL_DEPLOYMENT_NAME"],
            instructions="""You are a helpful customer support agent.
            
You have access to customer memory, which includes:
- Their previous issues and solutions
- Their preferences for communication
- Their technical level

Use the memory search tool to:
1. RECALL previous issues before troubleshooting
2. PERSONALIZE your response to their preferences
3. AVOID repeating same solutions
4. LEARN from successful past interactions

Remember to use the memory tool to store new information about the customer.""",
            tools=[memory_tool],
        )
    )
    
    print(f"✅ Agent created with memory access")
    print(f"   Agent ID: {agent.id}")
    print(f"   Version: {agent.version}")
    
    return agent.id

if __name__ == "__main__":
    asyncio.run(create_agent_with_memory())
```

**What This Does**:
1. ✅ Attaches memory search tool to agent
2. ✅ Sets scope to `{{$userId}}` for automatic per-user isolation
3. ✅ Tells agent to use memory for personalization
4. ✅ Agent can now read/write customer memories

---

## 💬 Step 3: Use Memory in Conversations

The agent automatically uses memory during conversations.

```python
import os
import asyncio
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential

async def chat_with_memory_aware_agent() -> None:
    """Demonstrate agent using memory across conversations."""
    
    project_client = AIProjectClient(
        endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"],
        credential=DefaultAzureCredential(),
    )
    
    # Get the agent we created earlier
    agent = project_client.agents.get_version(
        agent_name="CustomerSupportAgent",
        version=1
    )
    
    # Create a session for this conversation
    session = agent.create_session()
    
    print("=== Conversation 1: First Time Customer ===")
    
    # First conversation - agent stores preferences
    response1 = project_client.agents.run(
        session=session,
        agent_id=agent.id,
        input_message=(
            "Hi! I'm having trouble with my Python code. "
            "I'm a beginner and prefer simple explanations with examples."
        ),
        # Pass user ID in header for proper scoping
        headers={"x-memory-user-id": "user_123"}
    )
    
    print(f"Agent: {response1.output}")
    # Agent automatically stores: "User is beginner", "Prefers examples"
    
    # Wait for memory update (normally you'd wait 5 minutes)
    await asyncio.sleep(2)
    
    print("\n=== Conversation 2: Same Customer, New Session ===")
    
    # Second conversation - agent recalls previous interaction
    # Create a NEW session (simulating new conversation)
    session2 = agent.create_session()
    
    response2 = project_client.agents.run(
        session=session2,
        agent_id=agent.id,
        input_message="I'm back with another Python question!",
        headers={"x-memory-user-id": "user_123"}
    )
    
    print(f"Agent: {response2.output}")
    # Agent automatically recalls:
    # - User is a beginner
    # - Previously asked about Python
    # - Prefers simple explanations with examples
    # - Personalizes response accordingly!

if __name__ == "__main__":
    asyncio.run(chat_with_memory_aware_agent())
```

**What This Shows**:
1. ✅ First conversation: Agent learns user is a beginner
2. ✅ Memory automatically stored (after update_delay)
3. ✅ Second conversation: Agent recalls "beginner + Python lover"
4. ✅ Agent personalizes response without being told again
5. ✅ Continuity across sessions!

---

## 🎯 Step 4: Direct Memory Management

Sometimes you need to directly manage memories (not just via agent).

### Create a Memory Item

```python
async def add_memory_directly(user_id: str, fact: str) -> None:
    """Directly store a memory without agent intervention."""
    
    project_client = AIProjectClient(
        endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"],
        credential=DefaultAzureCredential(),
    )
    
    memory_store_name = "customer_support_memory"
    
    # Directly create a memory item
    memory_item = project_client.beta.memory_items.create(
        memory_store_name=memory_store_name,
        scope=user_id,  # User-specific memory
        content=fact,  # What to remember
        type="user_preference"  # Category of memory
    )
    
    print(f"✅ Stored memory: {memory_item.id}")
    print(f"   Content: {memory_item.content}")
```

### Search Memories

```python
async def search_memories(user_id: str, query: str) -> list:
    """Search a user's memories."""
    
    project_client = AIProjectClient(
        endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"],
        credential=DefaultAzureCredential(),
    )
    
    memory_store_name = "customer_support_memory"
    
    # Search memories using semantic search
    results = project_client.beta.memory_items.search(
        memory_store_name=memory_store_name,
        scope=user_id,
        query=query,  # Natural language search
        top_k=5  # Return top 5 matches
    )
    
    for result in results:
        print(f"📌 Found: {result.content}")
        print(f"   Score: {result.relevance_score}")
    
    return results
```

### Update a Memory

```python
async def update_memory(
    user_id: str,
    memory_id: str,
    new_content: str
) -> None:
    """Update an existing memory."""
    
    project_client = AIProjectClient(
        endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"],
        credential=DefaultAzureCredential(),
    )
    
    memory_store_name = "customer_support_memory"
    
    updated_memory = project_client.beta.memory_items.update(
        memory_store_name=memory_store_name,
        scope=user_id,
        memory_item_id=memory_id,
        content=new_content
    )
    
    print(f"✅ Updated memory: {updated_memory.id}")
```

### Delete a Memory

```python
async def delete_memory(user_id: str, memory_id: str) -> None:
    """Delete a memory (e.g., for privacy/GDPR compliance)."""
    
    project_client = AIProjectClient(
        endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"],
        credential=DefaultAzureCredential(),
    )
    
    memory_store_name = "customer_support_memory"
    
    # Delete the memory
    project_client.beta.memory_items.delete(
        memory_store_name=memory_store_name,
        scope=user_id,
        memory_item_id=memory_id
    )
    
    print(f"✅ Deleted memory: {memory_id}")
```

---

## 🔐 Memory Types Explained

### 1️⃣ Chat Summary (Automatic)

**What it stores**: Condensed version of conversations
**When**: After `update_delay` seconds of inactivity
**How agent uses it**: "What did we discuss before?"

```
Raw Conversation:
User: "My Python code has a bug in the loop"
Agent: "Tell me about the loop..."
User: "It's iterating over a list"
Agent: "Can you show the code?"
User: [shows code]
Agent: "I found the bug!"

↓ Automatically summarized to:

Chat Summary:
"User had Python loop bug. Code showed iteration issue. 
Agent identified and fixed bug in nested for-loop."
```

### 2️⃣ User Profile (Automatic + Customizable)

**What it stores**: Key user attributes and preferences
**When**: Extracted from conversations automatically
**How agent uses it**: "What does this user prefer?"

```python
# Example user profile that gets created automatically:
{
    "user_id": "user_123",
    "preferences": {
        "communication_style": "technical, prefers code examples",
        "experience_level": "intermediate Python developer",
        "topics_of_interest": ["Python", "async programming", "testing"],
        "preferred_response_length": "detailed with examples"
    },
    "interaction_patterns": {
        "peak_hours": "evenings (6-9 PM)",
        "average_question_complexity": "medium",
        "follow_up_frequency": "high"
    }
}
```

### 3️⃣ Procedural Memory (Automatic)

**What it stores**: Learned patterns in how to solve problems for this user
**When**: Built from successful interactions
**How agent uses it**: "How did we solve this last time?"

```python
# Example procedural memories learned:
[
    {
        "pattern": "User always has encoding issues with file I/O",
        "solution": "Explicitly specify encoding='utf-8'",
        "success_rate": "100% (3 times)"
    },
    {
        "pattern": "User prefers async/await over threading",
        "recommendation": "Use asyncio solutions",
        "learned_from": 5 interactions
    }
]
```

---

## 🛡️ Privacy & Scope Management

Memory isolation is **critical for multi-user systems**.

### Automatic User Isolation with `{{$userId}}`

```python
# When you set scope to {{$userId}}, Foundry automatically:
# 1. Checks x-memory-user-id header
# 2. Falls back to caller's Entra ID (tenant + object ID)

memory_tool = MemorySearchPreviewTool(
    memory_store_name="shared_store",
    scope="{{$userId}}",  # Magic! Auto-isolated per user
)

# In your API call:
response = project_client.agents.run(
    agent_id=agent.id,
    input_message="...",
    headers={"x-memory-user-id": "user_123"}  # ← User ID passed here
)
# Result: user_123's memories only, completely isolated from user_456
```

### Static Scope (For System/Shared Memory)

```python
# For non-user-specific memory (e.g., system-wide facts)
memory_tool = MemorySearchPreviewTool(
    memory_store_name="shared_store",
    scope="system",  # Same scope for everyone
)
# Result: All agents access same shared memory (use carefully!)
```

---

## 📋 Memory Lifecycle

```
Step 1: Conversation Happens
   User: "I prefer concise answers"
   Agent: "Got it!"
   
   ↓ (after update_delay seconds)

Step 2: Foundry Automatically Processes
   - Summarizes conversation
   - Extracts key facts
   - Updates user profile
   - Stores procedural patterns
   
   ↓ (memory now persistent)

Step 3: Next Conversation
   - Agent loads relevant memories
   - Personalizes response
   - References past solutions
   - Learns new patterns
   
   ↓ (every 30 days by default, or via TTL)

Step 4: Memory Expires (Optional)
   - Old memories automatically deleted
   - Keeps memory store lean
   - Respects data retention policies
```

---

## ⚙️ Configuration Best Practices

| Setting | Development | Production |
|---------|---|---|
| `update_delay` | 1 second (fast feedback) | 300 seconds (5 min, reduce API calls) |
| `default_ttl_seconds` | 7 days (keep things clean) | 30-90 days (compliance dependent) |
| `chat_summary_enabled` | ✅ True | ✅ True |
| `user_profile_enabled` | ✅ True | ✅ True |
| `procedural_memory_enabled` | ✅ True | ✅ True |
| `scope` | Direct user ID | `{{$userId}}` (auto-resolve) |

---

## 🎯 Key Takeaways

✅ **Memory Makes Agents Useful** – Without it, every conversation starts from scratch

✅ **Three Memory Types** – Working, User Profile, Procedural Memory

✅ **Foundry Handles Everything** – Automatic consolidation, extraction, search

✅ **Per-User Isolation is Built-In** – Use `{{$userId}}` scope for automatic privacy

✅ **Multiple Access Methods** – Use agent tool (automatic) or direct APIs (manual control)

✅ **TTL Protects Privacy** – Old memories auto-expire per compliance needs

✅ **Searchable** – Semantic search finds relevant memories, not just keyword match

✅ **Production-Ready** – Enterprise memory persistence, multi-tenant isolation, automatic consolidation

---

**Next**: Learn about [Orchestration Patterns](./04-orchestration-patterns.md) — coordinating multiple agent operations.

**Official Docs**: [Azure AI Foundry Memory Documentation](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/memory-usage)
