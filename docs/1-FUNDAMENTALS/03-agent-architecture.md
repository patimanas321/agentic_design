# Module 1.3: Agent Architecture

## 🏗️ Understanding Agent Components

An agent's architecture defines how its various parts interact. While the ReAct loop provides the high-level flow, the architecture specifies what tools are available, how memory works, how decisions are made, and how results are delivered.

---

## 🔧 The Core Architecture

A production-ready agent typically consists of these major components:

| Component | Purpose |
|---|---|
| **Input Interface** | Where agent receives tasks or queries (REST API, chat, scheduled job, integrations). Standardizes how information enters. |
| **Perception Module** | Raw input preprocessed here. Text cleaned, images processed, documents parsed. Enriches signal for reasoning. |
| **Memory Systems** | Multiple memory types: working (current context), episodic (what happened), semantic (domain knowledge), long-term (past patterns). |
| **Reasoning Engine** | LLM processes context, memory, and goals to decide next action. **Prompt engineering is critical.** |
| **Tool Registry** | Manages which tools agent can access. Includes interface, capabilities, failure modes, constraints. |
| **Execution Layer** | Handles authentication, error handling, timeouts, result formatting when tools are used. |
| **Output Interface** | Delivers agent's decisions or answers to users or downstream systems. |

---

## 💾 Memory Management

**Overview**: Azure AI Foundry provides **three automated memory types** that agents use to personalize interactions and maintain continuity:

| Memory Type | Purpose | Automatic? |
|---|---|---|
| **Chat Summary** | Condensed conversation history for context | ✅ Yes |
| **User Profile** | Extracted preferences, attributes, interaction patterns | ✅ Yes |
| **Procedural Memory** | Learned patterns from successful interactions | ✅ Yes |

MAF uses **Azure AI Foundry Memory Stores** to handle persistent, multi-user memory with automatic consolidation, semantic search, and TTL-based expiration.

> **Quick Example**: Agent with memory automatically recalls user preferences:
> ```python
> # Create agent with memory search tool
> agent = Agent(
>     client=client,
>     tools=[MemorySearchTool(memory_store="customer_memory")],
>     instructions="Use memory tool to personalize responses"
> )
> # Agent automatically recalls: "User is beginner, prefers Python"
> ```

**📚 For detailed implementation**, including:
- How Foundry creates and manages each memory type
- Creating memory stores with Foundry APIs
- Setting up automatic consolidation
- Multi-user isolation with {{$userId}}
- TTL and retention policies
- CRUD operations on memories
- Production best practices

👉 **See [Module 1.6: Memory Management](./06-memory-management.md)**

---

## 🛠️ Tool Design & Discovery

Tools are how agents affect their world. Good tool design is essential:

| Property | Importance | Example |
|---|---|---|
| **Clarity** | Each tool needs clear name, description, expected inputs/outputs. Agent must understand what it does. | `search_api("query")` → `List[Document]` |
| **Reliability** | Tools fail gracefully with informative error messages. Silent failures confuse agents. | "API Error 404: Not found" vs empty response |
| **Composability** | Tools work together naturally. Can output from one tool pipe into another? | `get_weather()` → `recommend_clothing()` |
| **Safety** | Tool access is controlled. Not every agent needs access to every system. | Restrict delete operations to admins only |

**Production Architecture (Recommended):**

For scalable systems, always use **Azure AI Foundry Toolbox with Tool Search enabled**:
- Central managed endpoint for all tools
- Tool Search (BM25) enables model to find tools dynamically
- Scales to 50+ tools without token overhead
- Versioning, governance, audit built-in
- Credentials and RBAC centralized
- Easy to add/update tools without redeploy

**📚 For comprehensive tools guide**, including:
- Local tools (Python functions) — prototyping only
- Traditional MCP servers (Stdio, HTTP)
- **Production: Azure AI Foundry Toolboxes + Tool Search** (recommended)
- Tool descriptions for discoverability
- Complete multi-tool architecture examples

👉 **See [Module 1.7: Tools](./07-TOOLS.md)**

---

## 📝 Prompt Engineering for Agents

The prompt you give an agent shapes its entire behavior — not just outputs, but tool selection, error recovery, and decision-making. This is fundamentally different from prompting regular LLMs.

**Key differences**:
- With agents, the prompt controls a **multi-step loop** (Reason → Act → Observe)
- **Tool descriptions guide tool selection** — they're exposed in the tool schema the model sees
- Failures compound across steps — a wrong tool choice leads to wrong results
- Evaluation includes **trajectory quality**, not just final output

**📚 For comprehensive prompt engineering guide**, including:
- Prompt structure template (Role, Process, Constraints, Examples)
- Writing effective tool descriptions
- Techniques: Chain-of-Thought, Few-shot, Constraint specification
- Testing and iteration strategies
- Common pitfalls and fixes
- MAF-specific patterns and settings
- Production examples with working code

👉 **See [Module 1.10: Prompt Engineering for Agents](./10-PROMPT-ENGINEERING.md)**

---

## 🔄 Error Handling and Recovery

Robust agents recover from failures gracefully:

| Issue | Description | Solution |
|---|---|---|
| **Tool Failures** | Tool call fails | Try alternative approach or use different tool |
| **Hallucinations** | Agent insists something is true despite evidence | Force reconsideration by showing conflicting info |
| **Stuck Loops** | Agent keeps taking same action | Detect and either suggest alternatives or escalate |
| **Resource Limits** | Hitting timeouts, rate limits, memory bounds | Respect computational constraints |

---

## 📈 Scaling Agent Architecture

For enterprise use, consider:

| Concern | Solution |
|---|---|
| **Load Balancing** | Distribute agent instances across multiple servers |
| **Caching** | Store results of common queries to avoid repeated computation |
| **Monitoring** | Track agent performance, failure rates, resource usage |
| **Logging** | Record all decisions for auditing and debugging |

---

## 🏗️ Implementation Options: Azure AI Foundry Agent Types

Azure AI Foundry supports **three different ways to build agents**, each with different levels of control and deployment speed.

### 1. Prompt Agents (Declarative)

**Definition**: Configuration-based agents. You define model + instructions + tools; Foundry runs it.

**How you build it**:
```python
from azure.ai.projects.models import PromptAgentDefinition

agent = client.agents.create_version(
    agent_name="support-agent",
    definition=PromptAgentDefinition(
        model="gpt-5-mini",
        instructions="ROLE: Customer support agent.\nPROCESS: ...",
        tools=[toolbox],
        tool_choice="auto"
    )
)
```

**What Foundry manages for you:**
- Agent loop orchestration (Reason → Act → Observe)
- Tool execution and error handling
- Conversation state and sessions
- Versioning and deployment

**Best for:**
- ✅ Customer support bots
- ✅ Document review/extraction
- ✅ Employee self-service
- ✅ Simple orchestration (5-10 tool calls)
- ✅ Teams focused on prompt engineering, not code

**Deployment**: Minutes | **Code required**: No | **Complexity**: Low

---

### 2. Voice Prompt Agents (Declarative + Audio)

**Definition**: Prompt agents optimized for real-time voice conversations.

**How you build it**:
```python
from azure.ai.projects.models import VoiceAgentDefinition, VoiceConfig

agent = client.agents.create_version(
    agent_name="voice-support",
    definition=VoiceAgentDefinition(
        model="gpt-5-mini",
        instructions="You are a voice assistant...",
        voice_config=VoiceConfig(
            audio_input_format="opus16",
            audio_output_format="opus16",
            greeting="Hello! How can I help?"
        ),
        tools=[...]
    )
)
```

**What Foundry manages for you:**
- Real-time speech recognition (speech-to-text)
- Turn-taking orchestration
- Speech synthesis (text-to-speech)
- Latency optimization
- Voice Live integration

**Best for:**
- ✅ Phone-based customer service
- ✅ Real-time voice conversations
- ✅ Interactive IVR systems
- ✅ Voice assistants
- ✅ Audio-based support

**Deployment**: Minutes | **Code required**: No | **Complexity**: Low

---

### 3. Hosted Agents (Code-Based)

**Definition**: You bring your own code/framework; Foundry runs it as a managed service.

**How you build it**:
```python
# Your code (agent_app.py)
from agent_framework import Agent

class MyAgent:
    async def handle_message(self, message):
        result = await self.agent.run(message)
        return result

# Package as .zip or Docker container
# Deploy to Foundry
```

**What Foundry manages for you:**
- Container orchestration & scaling
- Managed REST endpoint
- Identity (Entra ID)
- Session-level state persistence
- Monitoring & observability
- Automatic scaling

**You build:**
- Agent logic
- Framework choice (LangGraph, Semantic Kernel, Agent Framework, OpenAI SDK, Claude SDK, custom)
- Tool orchestration details
- Custom business logic

**Best for:**
- ✅ Complex, multi-step workflows
- ✅ Long-running agents (minutes+)
- ✅ Sophisticated branching logic
- ✅ Existing framework investments
- ✅ Domain-specific logic
- ✅ Fraud investigation, security operations, approval workflows

**Deployment**: Hours/Days | **Code required**: Yes | **Complexity**: High

---

### Comparison & Decision Matrix

| Feature | Prompt Agent | Voice Prompt Agent | Hosted Agent |
|---------|--------------|------------------|--------------|
| **Definition** | Config-based | Config + audio optimized | Code-based |
| **Time to deploy** | Minutes | Minutes | Hours/Days |
| **Code required** | No | No | Yes |
| **Custom logic** | Prompt-based only | Prompt-based only | Full code control |
| **Real-time voice** | No | Yes | Possible (you build) |
| **Long workflows** | Simple sequences | Simple sequences | Yes |
| **Tool support** | Toolbox, MCP, native | Toolbox, MCP, native | Your orchestration |
| **Best when** | Simple, quick | Voice channel needed | Complex logic needed |

**Decision flow**:
```
Is it a simple use case?
  NO  → Do you need custom code?
        YES → Use Hosted Agent ✅
        NO  → Consider Prompt Agent
  YES → Do you need real-time voice?
        YES → Use Voice Prompt Agent ✅
        NO  → Use Prompt Agent ✅
```

**Foundry's recommendation** (from official docs):
> "Prompt Agents cover far more enterprise use cases than many teams initially expect. The best projects tend to start simple, prove value, learn where the limitations are, and then introduce Hosted Agents only when runtime customization becomes a genuine requirement."

**Strategy**: Start with Prompt Agent, migrate to Hosted Agent when you hit limitations.

---

## 🔧 Building Agents with MAF Harness

In practice, you build agents using the **Microsoft Agent Framework (MAF) Harness**. The harness is batteries-included runtime scaffolding that handles the complexity of coordinating reasoning, tools, memory, and approvals.

### What is `create_harness_agent`?

`create_harness_agent` is the Python factory function that creates a full-featured agent with:

```python
from agent_framework import create_harness_agent

agent = create_harness_agent(
    client=chat_client,              # LLM connection
    model="gpt-4",                   # Model selection
    agent_instructions="Your task...",
    tools=[tool1, tool2],            # Available tools
)

session = agent.create_session()
response = await agent.run("user message", session=session)
```

**What it sets up for you:**
- ✅ **Function calling** – Automatically invokes tools when needed
- ✅ **Session persistence** – Maintains conversation state across turns
- ✅ **Context management** – Handles memory, history, and compaction
- ✅ **Tool approval** – Humans can approve/deny tool calls
- ✅ **Planning & todos** – Agent can break tasks into steps
- ✅ **Error handling** – Graceful recovery from failures
- ✅ **Observability** – Built-in logging and monitoring

### Why Use Harness?

**Without harness** (manual approach):
```python
# You manually wire everything:
- Call LLM
- Parse tool calls
- Execute tools
- Format results back
- Manage context windows
- Track conversation history
- Handle errors
(50+ lines of boilerplate)
```

**With harness** (batteries-included):
```python
# Harness handles all the above
agent.run("user message", session=session)
# Ready to use
```

### Session-Based Workflow

The harness uses **sessions** to persist agent state across multiple turns:

```python
# Create session once
session = agent.create_session()

# Turn 1
response = await agent.run("Step 1: Plan a trip", session=session)
# Session remembers: plan created

# Turn 2
response = await agent.run("Step 2: Book flights", session=session)
# Session recalls: previous plan in context

# Turn N
response = await agent.run("Step 3: Confirm booking", session=session)
# Full history available for reasoning
```

**Key features of sessions:**
- Multi-turn conversations stay coherent
- Agent state (todos, files, decisions) persists
- Context is automatically managed (compacted if needed)
- History available for reasoning

---

## 🎯 Key Takeaways

✅ **Architecture separates concerns** – Perception, Memory, Reasoning, Tools, Execution are distinct

✅ **Multiple memory types are essential** – Working, episodic, semantic, and procedural each serve specific purposes

✅ **Tool design is critical** – Clear, reliable, composable, and safe tool design enables robust agents

✅ **Prompts shape behavior** – Well-engineered prompts guide agent thinking and decision-making

✅ **Error handling prevents cascades** – Graceful recovery from failures keeps agents on track

✅ **Production systems scale intelligently** – Load balancing, caching, monitoring, and logging are non-negotiable

---

**Next**: Learn about [Orchestration Patterns](./04-orchestration-patterns.md) — how to coordinate multiple agents and complex workflows.
