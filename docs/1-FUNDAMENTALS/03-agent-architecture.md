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

👉 **See [Module 1.8: Prompt Engineering for Agents](./08-PROMPT-ENGINEERING.md)**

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

## 🎯 Key Takeaways

✅ **Architecture separates concerns** – Perception, Memory, Reasoning, Tools, Execution are distinct

✅ **Multiple memory types are essential** – Working, episodic, semantic, and procedural each serve specific purposes

✅ **Tool design is critical** – Clear, reliable, composable, and safe tool design enables robust agents

✅ **Prompts shape behavior** – Well-engineered prompts guide agent thinking and decision-making

✅ **Error handling prevents cascades** – Graceful recovery from failures keeps agents on track

✅ **Production systems scale intelligently** – Load balancing, caching, monitoring, and logging are non-negotiable

---

**Next**: Learn about [Orchestration Patterns](./04-orchestration-patterns.md) — how to coordinate multiple agents and complex workflows.
