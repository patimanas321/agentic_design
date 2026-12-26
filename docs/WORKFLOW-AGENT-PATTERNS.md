# Workflow-Agent Patterns: Two Architectures for Hybrid Systems

**When combining workflows and agents, choose between two architectural patterns based on cost, determinism, and reasoning requirements.**

---

## Pattern 1: Agentic Workflow (Multi-Agent Orchestration)

### Definition
A workflow where **multiple agents communicate with each other** to solve a problem. Agents use GroupChat or similar coordination mechanisms to deliberate, propose solutions, and reach consensus.

### Architecture
```
Input
  ↓
[WORKFLOW ORCHESTRATOR]
  ├─ Agent 1 (Analyzer)
  ├─ Agent 2 (Validator)
  ├─ Agent 3 (Executor)
  └─ Agents talk to each other, reach consensus
  ↓
Output
```

### Characteristics

| Aspect | Detail |
|--------|--------|
| **Flow Type** | Emergent (agents decide communication pattern) |
| **Tool Calls** | Many (each agent calls tools, then others respond) |
| **Decision Logic** | Multiple agents deliberate, consensus emerges |
| **Latency** | High (N rounds of agent reasoning) |
| **Cost** | ⚠️ **EXPENSIVE** (many LLM API calls per request) |
| **Reliability** | High (multiple perspectives reduce errors) |
| **Flexibility** | High (agents adapt to novel situations) |

### Cost Example
```
Input ticket
  ├─ Agent 1 analyzes: 1 LLM call
  ├─ Agent 2 evaluates: 1 LLM call
  ├─ Agent 1 refines: 1 LLM call
  ├─ Agent 3 decides: 1 LLM call
  └─ Total: 4+ LLM calls per ticket
  
Cost per ticket: several times Pattern 2 (scales with the number of rounds)
```

### When to Use
✅ **Complex reasoning required** (legal review, audit, strategy)
✅ **High accuracy is critical** (medical diagnosis, financial decisions)
✅ **Low-volume, high-value requests** (consulting, negotiation)
✅ **User can wait for response** (batch processing, async reports)

### When NOT to Use
❌ Budget < $0.001/request
❌ Latency < 2 seconds required
❌ High-volume requests (1000+ per second)
❌ Simple branching logic

### Example
```
Research Report Generator:
- Agent 1 (Researcher): Searches sources, writes sections
- Agent 2 (Critic): Reviews for accuracy, bias, missing points
- Agent 3 (Editor): Proposes rewrites, checks coherence
- Agents iterate until report quality threshold met

Cost: ~$0.01 per report (acceptable for consulting)
Latency: 30-60 seconds (acceptable for async reports)
```

---

## Pattern 2: Programmatic Workflow with Agent Nodes

### Definition
A **deterministic workflow DAG** (predetermined execution paths) where specific decision points **call embedded agents as nodes**. Agents only run when explicitly invoked by the workflow logic.

### Architecture
```
Input
  ↓
[PROGRAMMATIC WORKFLOW DAG]
  ├─ Executor 1 (parse)
  ├─ Executor 2 (classify)
  ├─ Branch decision:
  │   ├─ If path A: [Executor 3]
  │   ├─ If path B: [AGENT NODE: decision required]
  │   └─ If path C: [Executor 4]
  └─ Executor 5 (deliver)
  ↓
Output
```

### Characteristics

| Aspect | Detail |
|--------|--------|
| **Flow Type** | Predetermined (paths defined upfront) |
| **Tool Calls** | Minimal (only where agents are needed) |
| **Decision Logic** | Rules + selective agent reasoning |
| **Latency** | Low (agents only called at specific points) |
| **Cost** | ✅ **EFFICIENT** (model calls only at the nodes that need them; an agent that uses tools makes at least 2) |
| **Reliability** | High (deterministic routes + agent reasoning) |
| **Flexibility** | Medium (agents only solve their specific decision) |

### Cost Example
```
Input ticket
  ├─ parse_executor: No cost
  ├─ classify_executor: 1 LLM call
  ├─ Branch: FAQ-eligible
  │   └─ [CUSTOMER-SUPPORT agent]: 2 LLM calls (tool call + answer)
  └─ send_response_executor: No cost
```

### When to Use
✅ **Deterministic backbone** (most paths known)
✅ **Budget constraints** (< $0.001 per request)
✅ **SLA requirements** (fewer model calls in the path; confirm by load test)
✅ **High volume** (but check model quota first, which usually limits throughput)
✅ **Clear branching logic** (FAQ vs. routing vs. escalation)

### When NOT to Use
❌ All paths are emergent/unknown
❌ Agents need to collaborate on every request
❌ Cost is not a constraint
❌ Latency is not a concern

### Example
See [Q1: Customer Support Router](../designs/Q1-CUSTOMER-SUPPORT-ROUTER.md).

---

## Decision Matrix

| Scenario | Pattern 1 | Pattern 2 |
|----------|-----------|----------|
| **Customer Support** | ❌ Too expensive | ✅ **CHOOSE** |
| **Legal Review** | ✅ **CHOOSE** | ❌ Not enough reasoning |
| **Data Analysis** | ✅ **CHOOSE** | ❌ All paths unknown |
| **Ticket Triage** | ❌ Too slow | ✅ **CHOOSE** |
| **Financial Underwriting** | ✅ **CHOOSE** | ❌ High risk of error |
| **Help Desk** | ❌ Too costly | ✅ **CHOOSE** |
| **Code Review** | ✅ **CHOOSE** | ❌ Too complex to predetermine |
| **Refund Processing** | ❌ Overkill | ✅ **CHOOSE** |
| **Document Negotiation** | ✅ **CHOOSE** | ❌ Not enough deliberation |

---

## Implementation Guidelines for Our Designs (Q1-Q10)

### For Most Designs: Use Pattern 2 (Programmatic Workflow + Agent Nodes)

**Default assumption**: Unless explicitly stated otherwise, use **Pattern 2**.

**When you encounter a requirement**:
1. Can you write an if-then rule for it? → Use Executor
2. Does it need nuanced judgment? → Use Agent Node
3. Do multiple agents need to talk? → Document as Pattern 1 exception

### Conventions for Every Design

**Two documents per question.** The main one is the interview answer (55 minutes); technical detail goes in a `-TECHNICAL.md` file beside it. The main one covers, in order:

1. Problem and business goal
2. Clarifying questions
3. Requirements
4. Success measures
5. Solution overview and trade-offs
6. Data and knowledge
7. Agent and workflow design, briefly
8. Guardrails and responsible AI
9. Evaluation
10. Architecture, scale and reliability
11. Observability and feedback loop
12. Rollout and operations
13. Cost, risks and next steps

Example: [Q1](../designs/Q1-CUSTOMER-SUPPORT-ROUTER.md).

- **Names**: `WF1 - XXX-XXXX-XXXX` for workflows, `AG1 - XXX-XXXX` for agents
- **The Plan** (section 5): lists agents (first), then workflows, what each does
- **LLD**: designs every workflow and every agent. **HLD**: deploys them
- **Agents recommend, code decides**: money movement and other risky actions sit behind deterministic checks
- **No powerful agent permissions**: where a platform already owns an action and its approval (such as Entra password reset or access packages), send the user there
- **One customer-facing agent**: only it talks to customers, and chatbots reuse it. It also classifies requests, with tools off. Agents that see internal data stay separate
- **Domain knowledge as skills**: keep it in a `SKILL.md`. On high-volume paths pass the text in directly, because loading on demand adds a model call
- **Hosting**: agents as Microsoft Foundry hosted agents, workflows in Azure Functions
- **Guardrails**: follow [GUARDRAILS.md](./GUARDRAILS.md). Prefer Foundry's managed services; write our own only where they have a gap
- **Human approval**: no workflow waits for a person; the approval starts the next workflow
- **Isolation**: build a new workflow instance per request
- **Numbers**: check model retirement dates, price and quota; label estimates as estimates

---

## Migration Path

If you start with Pattern 2 and later need more reasoning:

1. **Add more branches** (more executors)
2. **Add more agent nodes** (more decision points)
3. **Only graduate to Pattern 1** if agents legitimately need to collaborate

---

## Summary

| Pattern | Use Case | Cost | Latency | Complexity |
|---------|----------|------|---------|------------|
| **Agentic Workflow** | Complex reasoning, accuracy-critical | Expensive | High | High |
| **Programmatic + Agents** | Deterministic routing + selective reasoning | Efficient | Low | Medium |

**Default for Q1-Q10: Pattern 2 (Programmatic Workflow with Agent Nodes)**

Going forward, all designs should:
1. Start with Pattern 2
2. Document agent nodes explicitly in workflows
3. Only use Pattern 1 when multi-agent collaboration is unavoidable
4. Track cost and latency per design
