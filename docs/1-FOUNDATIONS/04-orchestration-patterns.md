# Module 1.5: Multi-Agent Orchestration

## Why Orchestration Matters

Single agents have limits. Complex problems need multiple specialized agents working together:
- Specialization (each agent focuses on what it does best)
- Parallelization (work happens faster)
- Fault isolation (one agent's failure doesn't cascade)
- Clear delegation (who does what is explicit)

---

## 🔗 Five Core Patterns

| Pattern | Coordination | Best For |
|---------|--------------|----------|
| **Sequential** | Chain output: A → B → C | Data pipelines, multi-stage processing |
| **Parallel** | Simultaneous execution | Multi-perspective analysis, speed |
| **Handoff** | Dynamic delegation | Specialized routing, escalation |
| **Group Chat** | Shared conversation | Consensus, collaborative reasoning |
| **Hierarchical** | Manager + specialists | Complex decomposable problems |

[📚 Official Workflow Orchestrations Docs](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/)

---

## 1️⃣ Sequential

**Definition**: Agents execute one after another. Each agent gets output from the previous.

```
Input → Agent A → Agent B → Agent C → Output
```

**Use Cases**: Document processing (extract → classify → route), research (gather → analyze → synthesize)

**Code Example**:
```python
from agent_framework import Agent

async def sequential_pipeline(input_data: str) -> str:
    """Chain agents in sequence."""
    
    researcher = Agent(
        client=your_model_client,
        name="Researcher",
        instructions="Gather and research information.",
    )
    
    analyzer = Agent(
        client=your_model_client,
        name="Analyzer",
        instructions="Analyze the information.",
    )
    
    # Execute sequentially
    research = await researcher.run(input_data)
    analysis = await analyzer.run(research)
    return analysis
```

**Pros**: Simple, clear error boundaries, predictable

**Cons**: Later stages fail if earlier ones are wrong, slow

---

## 2️⃣ Parallel

**Definition**: Multiple agents work simultaneously, results are combined.

```
         ┌─→ Agent A ┐
Input → ─┼─→ Agent B ├─→ Combine → Output
         └─→ Agent C ┘
```

**Use Cases**: Market analysis (competitors + trends + pricing), code review (performance + security + style)

**Code Example**:
```python
import asyncio
from agent_framework import Agent

async def parallel_analysis(input_data: str) -> dict:
    """Run agents in parallel."""
    
    agents = [
        Agent(client=your_model_client, name="A", instructions="..."),
        Agent(client=your_model_client, name="B", instructions="..."),
        Agent(client=your_model_client, name="C", instructions="..."),
    ]
    
    results = await asyncio.gather(*[
        agent.run(input_data) for agent in agents
    ])
    
    return {f"agent_{i}": result for i, result in enumerate(results)}
```

**Pros**: Fast, robust (partial results if one agent fails), specialization

**Cons**: Complex result combination, harder to debug

---

## 3️⃣ Handoff

**Definition**: Agent assesses task and transfers to the most appropriate agent.

```
Input → Agent A
  (assess)
    ├─ For Agent B? → handoff
    ├─ For Agent C? → handoff
    └─ I can handle → proceed
```

**Use Cases**: Customer support routing (simple → general agent, complex → expert), escalation workflows

**Code Example**:
```python
from agent_framework import Agent

async def handoff_routing(request: str) -> str:
    """Agent assesses and routes."""
    
    router = Agent(
        client=your_model_client,
        name="Router",
        instructions="""Assess this request:
- Technical issues → route to TechnicalAgent
- Billing → route to BillingAgent
- General → handle yourself

Respond: 'ROUTE:AgentName' or 'HANDLE' + your response""",
    )
    
    specialists = {
        "TechnicalAgent": Agent(...),
        "BillingAgent": Agent(...),
    }
    
    decision = await router.run(request)
    
    if "ROUTE:" in decision:
        agent_name = decision.split("ROUTE:")[1].split("\n")[0]
        return await specialists[agent_name].run(request)
    
    return decision
```

**Pros**: Dynamic routing, clean specialization, context-aware

**Cons**: Requires good self-assessment, risk of wrong routing

---

## 4️⃣ Group Chat

**Definition**: Multiple agents collaborate in shared conversation. Manager controls turn-taking.

```
Agent A ──┐
Agent B ──┼─→ Shared Thread
Agent C ──┘
         Chat Manager decides: who speaks next?
```

**Variants**:
- **Brainstorming**: Agents contribute ideas freely
- **Maker-Checker**: One proposes, another validates (iterate until approval)

**Code Example (Maker-Checker)**:
```python
from agent_framework import Agent

async def maker_checker(task: str) -> str:
    """Iterative validation until approval."""
    
    maker = Agent(
        client=your_model_client,
        name="Maker",
        instructions="Create solutions. Revise based on feedback.",
    )
    
    checker = Agent(
        client=your_model_client,
        name="Checker",
        instructions="""Validate solutions:
Respond with 'APPROVED' or 'FEEDBACK: [issues]'""",
    )
    
    proposal = await maker.run(task)
    
    for _ in range(5):
        validation = await checker.run(f"Validate:\n{proposal}")
        if "APPROVED" in validation:
            return proposal
        # Extract feedback and revise
        proposal = await maker.run(f"Feedback:\n{validation}\nRevise")
    
    return proposal
```

**Pros**: Collaborative reasoning, quality gates, consensus-building

**Cons**: Complex coordination, can loop indefinitely, slow

---

## 5️⃣ Hierarchical

**Definition**: Manager agent decomposes task and delegates to specialists.

```
Input → Manager
  ├─ Plans: "Need X from A, Y from B"
  ├─ Delegate → Agent A (with tools)
  ├─ Delegate → Agent B (with tools)
  └─ Synthesize → Final Answer
```

**Use Cases**: Project management (manager → architect, dev, QA), approval workflows, complex planning

**Code Example**:
```python
from agent_framework import Agent

async def hierarchical_orchestration(goal: str) -> str:
    """Manager orchestrates specialists."""
    
    manager = Agent(
        client=your_model_client,
        name="Manager",
        instructions="Break goals into subtasks. Coordinate specialists.",
    )
    
    architect = Agent(
        client=your_model_client,
        name="Architect",
        instructions="Design systems.",
        tools=[document_design_tool],
    )
    
    developer = Agent(
        client=your_model_client,
        name="Developer",
        instructions="Implement designs.",
        tools=[write_code_tool, test_code_tool],
    )
    
    # Manager plans
    plan = await manager.run(f"Goal: {goal}\nCreate plan")
    
    # Manager delegates
    design = await architect.run(f"{plan}\nDesign the architecture")
    code = await developer.run(f"{plan}\nImplementation:\n{design}")
    
    # Manager synthesizes
    result = await manager.run(f"{plan}\nDesign:{design}\nCode:{code}\nFinal summary")
    return result
```

**Pros**: Clear delegation, complex problem decomposition, coherent coordination

**Cons**: Manager is bottleneck, requires smart manager, coordination overhead

---

## 🤝 Human-in-the-Loop

Humans participate at critical decision points:

**Integration Points**:
- Observer in group chat (monitors, can intervene)
- Reviewer in maker-checker (validates when agents can't decide)
- Escalation in handoff (humans route complex cases)

**Example**:
```python
async def with_human_approval(proposal: str) -> str:
    """Agent creates, human approves/rejects."""
    
    proposer = Agent(
        client=your_model_client,
        instructions="Create detailed proposals.",
    )
    
    proposal_text = await proposer.run(proposal)
    
    print(f"Proposal:\n{proposal_text}")
    if input("Approve? (yes/no): ").lower() == "yes":
        return "APPROVED"
    
    feedback = input("Feedback: ")
    revised = await proposer.run(f"Feedback: {feedback}\nRevise")
    return revised
```

**Use When**: High-stakes decisions, quality gates, accountability needed

---

## 🎯 Comparison

| Need | Pattern |
|------|---------|
| Process data through stages | Sequential |
| Analyze from multiple angles | Parallel |
| Route based on context | Handoff |
| Build consensus or validate | Group Chat |
| Decompose complex problems | Hierarchical |
| Need human oversight | Add HITL |

---

## Production Best Practices

**Error Handling**:
```python
try:
    result = await orchestration(input_data)
except AgentError:
    # Fallback to simpler pattern
    result = await fallback_orchestration(input_data)
```

**Monitoring**: Track routing accuracy, turn counts, latency at each stage

**Testing**: Test each agent independently, then test orchestration

[📚 Multi-Agent Patterns Guide](https://learn.microsoft.com/en-us/agents/architecture/multi-agent-patterns)

---

## 🎓 Interview Questions

1. "Design a customer support system" → Handoff pattern
2. "How to parallelize work?" → Parallel orchestration
3. "Build a code review workflow" → Maker-checker (group chat)
4. "Complex project coordination" → Hierarchical pattern
5. "When to involve humans?" → Identify high-risk decision points

---

## Key Takeaways

✅ **Sequential**: Chain stages (simple, predictable)

✅ **Parallel**: Simultaneous work (fast, needs combination)

✅ **Handoff**: Route dynamically (clean specialization)

✅ **Group Chat**: Collaborate for consensus (complex)

✅ **Hierarchical**: Manager + specialists (complex decomposition)

✅ **Choose based on problem structure**: the nature of the work determines the pattern

---

**Next**: Learn about [Design Strategies](./05-design-strategies.md) — patterns, anti-patterns, and best practices.
