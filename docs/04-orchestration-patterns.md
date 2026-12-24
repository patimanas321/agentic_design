# Chapter 4: Orchestration Patterns

## What is Orchestration?

**Definition:** How an agent manages its internal decision-making flow AND how multiple agents coordinate on shared tasks

**Goal:** Structure action in a way that's reliable, flexible, and context-aware

---

## Single-Agent Orchestration Patterns

### Pattern 1: TOOL CALLING LOOP

**Flow:** Receive task → Decide tool → Execute → Observe result → Continue

**Components:**
- LLM reasoning core
- Tool invocation layer
- Short-term memory for state tracking

**Example:** "Send email summary of document"
1. Parse document
2. Call summarization tool
3. Send via messaging API
4. Exit

**Used By:** LangChain AgentExecutor, OpenAI tool calling

**Pros:** Simple, direct
**Cons:** Complex tasks lead to long, brittle chains; hard to debug

---

### Pattern 2: ReAct (Reasoning + Acting)

**Flow:** Think → Act → Observe → Think → Act → ...

**Key Feature:** Alternates explicit reasoning steps with tool actions

**Components:**
- LLM reasoning core
- Structured output for 'Thought' steps
- Conversational memory

**Example:** "Find most affordable flight to Tokyo"
```
Think: "Need to check flight aggregators"
Act: Call flight search API
Observe: See several options
Think: "Filter by price and airline"
Act: Return best result
```

**Used By:** OpenAI function-calling, LangChain, AutoGen

**Pros:** Transparency, traceability, easier to audit
**Cons:** Verbosity increases latency and token usage

---

### Pattern 3: Plan-and-Execute

**Flow:** Create full plan → Execute each step sequentially

**Key Feature:** Separates planning from execution

**Components:**
- Dedicated planning module (LLM call)
- Execution module (agent or tool loop)
- Persistent memory for plan/results

**Example:** "Write report on Q2 revenue and email team"
```
Plan:
1. Retrieve Q2 data
2. Create chart
3. Write summary
4. Send email

Execute: Carry out each step sequentially
```

**Used By:** AutoGen (hierarchical agents), LangChain (planners/executors)

**Pros:** Clean structure, sequential accuracy for known workflows
**Cons:** Initial plans become outdated if environment changes; needs re-planning

---

## Multi-Agent Orchestration Patterns

### When to Use Multi-Agent?
- Task too complex for single agent
- Need specialization in different skills
- Require parallel execution
- Scope spans multiple domains

---

### Pattern 1: MANAGER-WORKER

**Structure:** Centralized manager + specialized workers

**Flow:**
```
Manager receives goal
   ↓
Decomposes into subtasks
   ↓
Assigns to specialized workers
   ↓
Collects & integrates results
   ↓
Finalizes output
```

**Components:**
- Central manager agent (planning instructions)
- Multiple specialized workers (distinct tools/reasoning)
- Shared memory for task queues & results

**Example:** "Write project proposal"
- Manager: Plans task
- Worker A: Research background
- Worker B: Draft outline
- Worker C: Write introduction
- Worker D: Suggest visuals
- Manager: Stitch together & finalize

**Pros:** Mirrors real teams, clear specialization
**Cons:** Central point of failure (manager becomes bottleneck)

---

### Pattern 2: DECENTRALIZED HANDOFF

**Structure:** No central manager, peer-to-peer agents

**Flow:** Agent A → identifies next step → passes to Agent B → continues

**Components:**
- Specialized agents
- Clear handoff protocols
- Shared state/external memory

**Example:** Travel planning system
```
Agent A (Parser): Receives user query, identifies flight booking needed
         ↓ (handoff)
Agent B (Flight Expert): Books flight
         ↓ (handoff)
Agent C (Hotel Expert): Reserves hotel
         ↓ (handoff)
Agent D (Transport): Arranges ground transportation
```

**Pros:** Flexibility, robustness, no single point of failure
**Cons:** Requires careful design to avoid conflicts/loops; debugging more complex

---

## Choosing the Right Pattern

### Single Agent vs. Multi-Agent?

| Factor | Consider | Example |
|--------|----------|---------|
| **Task Scope** | Single-domain = single; multi-domain = multi | Meeting scheduler = single; workplace assistant = multi |
| **Specialization** | Different skills = different agents | Legal + coding + communication = 3 agents |
| **Execution** | Sequential = single; parallel = multi | Linear translation = single; parallel moderation = multi |
| **Observability** | Single = easier to monitor; multi = complex | Simple finance = single; complex risk mgmt = multi |

### For Single-Agent, Choose:
- **Plan-and-Execute:** Clean workflows, sequential accuracy (booking, multi-part docs)
- **Tool Calling Loop:** Dynamic decisions, exploration (debugging, search, synthesis)
- **ReAct:** Step-by-step transparency required (regulated, educational)

### For Multi-Agent, Choose:
- **Manager-Worker:** Clear central planner, well-defined roles, task decomposition
- **Decentralized Handoff:** Independent agent operation, environmental changes, real-time systems

---

## Orchestration Frameworks

### LangChain / LangGraph

**Strengths:**
- Agent executors for tool calling
- LangGraph: Dedicated agentic workflows as executable graphs
- Robust memory & session state
- Workflow visualization & debugging
- Highly extensible

**Best For:** Structured pipelines, easy tool control, production memory management

---

### AutoGen (Microsoft)

**Approach:** Dialogue-based agent coordination

**Features:**
- Agents as conversational entities
- Exchange messages in structured threads
- Support sync/async handoffs
- Integrates humans as agents (approval/oversight)

**Best For:** Tasks requiring negotiation, verification, refinement (code review, planning)

---

### CrewAI

**Architecture:** Manager-Worker focused (evolving to support hybrid models)

**Components:**
- Project manager (planner, delegator)
- Workers (specialized executors)
- Shared task queue & memory

**Features:**
- Parallel execution models
- Human approval points
- External LLM/vector DB integration
- Hybrid workflows

**Best For:** Task decomposition, content generation, research, process automation

---

## Quick Interview Points

✅ **"Orchestration defines how agents manage decision-making flow. Single-agent uses tool loops, ReAct, or plan-and-execute. Multi-agent uses Manager-Worker or Decentralized Handoff."**

✅ **"Tool Calling Loop is simplest but can be brittle; ReAct adds transparency; Plan-and-Execute separates planning from execution."**

✅ **"Manager-Worker mirrors real teams with central coordination but creates bottleneck; Decentralized is more flexible but requires careful design."**

✅ **"Choose single-agent for focused tasks; multi-agent when you need specialization, parallel execution, or multiple skill domains."**

✅ **"LangChain excels at structured pipelines; AutoGen at negotiation/coordination; CrewAI at task decomposition."**
