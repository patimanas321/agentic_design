# Module 1.5: Multi-Agent Orchestration Patterns (Microsoft Stack)

## Overview

As agent systems become more complex, single agents hit limits. **Multi-agent orchestration** coordinates multiple specialized agents to solve problems that require diverse expertise, parallel work, or iterative refinement.

This module covers **5 official Microsoft patterns** for orchestrating agents in MAF and Azure AI Foundry.

---

## 🏗️ The 5 Official Orchestration Patterns

| Pattern | Coordination | When to Use |
|---------|--------------|-----------|
| **Sequential** | Chain output: A → B → C | Data pipelines, multi-stage processing |
| **Parallel** | Run simultaneously, combine results | Multi-perspective analysis, speed |
| **Handoff** | Agent passes to more appropriate agent | Specialized routing, escalation |
| **Group Chat** | Shared conversation, collaborative reasoning | Complex problem-solving, consensus |
| **Magentic** | Manager agent plans & orchestrates | Complex decomposable problems |

---

## 1️⃣ Sequential Orchestration

**Definition**: Agents execute one after another. Each agent gets the output from the previous agent.

```
Input → Agent A → Agent B → Agent C → Output
         (stage 1) (stage 2) (stage 3)
```

### Use Cases
- Document processing pipelines (extract → classify → route)
- Research workflows (gather → analyze → synthesize)
- Code review pipelines (lint → security → performance)

### MAF Implementation

```python
from agent_framework import Agent

async def sequential_orchestration(input_data: str) -> str:
    """Chain agents in sequence."""
    
    # Create specialized agents
    researcher = Agent(
        client=your_model_client,
        model="gpt-4",
        name="Researcher",
        instructions="Gather and research information thoroughly.",
    )
    
    analyzer = Agent(
        client=your_model_client,
        model="gpt-4",
        name="Analyst",
        instructions="Analyze the gathered information.",
    )
    
    summarizer = Agent(
        client=your_model_client,
        model="gpt-4",
        name="Summarizer",
        instructions="Summarize findings concisely.",
    )
    
    # Execute sequentially
    session = researcher.create_session()
    research_output = await researcher.run(input_data, session=session)
    
    session = analyzer.create_session()
    analysis_output = await analyzer.run(research_output, session=session)
    
    session = summarizer.create_session()
    final_output = await summarizer.run(analysis_output, session=session)
    
    return final_output
```

### Advantages ✅
- Simple to understand and debug
- Clear error boundaries (know which stage failed)
- Good for linear processes

### Disadvantages ❌
- Later stages fail if earlier stages are wrong
- Can't parallelize work
- May be slow for complex pipelines

---

## 2️⃣ Parallel Orchestration

**Definition**: Multiple agents work simultaneously on the same input, then results are combined.

```
         ┌─→ Agent A ┐
Input → ─┼─→ Agent B ├─→ Combine → Output
         └─→ Agent C ┘
```

### Use Cases
- Market analysis (competitors + trends + pricing agents in parallel)
- Code review (performance + security + style agents simultaneously)
- Multi-perspective assessment (legal + financial + technical review)

### MAF Implementation

```python
import asyncio
from agent_framework import Agent

async def parallel_orchestration(input_data: str) -> dict:
    """Run multiple agents in parallel."""
    
    competitor_agent = Agent(
        client=your_model_client,
        model="gpt-4",
        name="CompetitorAnalyst",
        instructions="Analyze competitors and competitive landscape.",
    )
    
    trends_agent = Agent(
        client=your_model_client,
        model="gpt-4",
        name="TrendsAnalyst",
        instructions="Analyze market trends and emerging patterns.",
    )
    
    pricing_agent = Agent(
        client=your_model_client,
        model="gpt-4",
        name="PricingAnalyst",
        instructions="Analyze pricing strategy and opportunities.",
    )
    
    # Run all agents in parallel
    results = await asyncio.gather(
        competitor_agent.run(input_data),
        trends_agent.run(input_data),
        pricing_agent.run(input_data),
    )
    
    # Combine results
    return {
        "competitors": results[0],
        "trends": results[1],
        "pricing": results[2],
    }
```

### Advantages ✅
- Faster than sequential (parallel execution)
- More robust (if one agent fails, others still produce results)
- Leverages multiple specializations

### Disadvantages ❌
- Complex result combination
- Harder to debug (multiple paths)
- Requires coordination overhead

---

## 3️⃣ Handoff Orchestration

**Definition**: Agent assesses the task and dynamically transfers to the most appropriate agent based on context.

```
Input → Agent A
         (assess task)
           ├─→ Appropriate for Agent B? → Transfer to B
           ├─→ Appropriate for Agent C? → Transfer to C
           └─→ I can handle it → Proceed
```

### Use Cases
- Customer support routing (simple → basic agent, complex → expert agent)
- Technical issue escalation (can I fix it? → escalate to specialist)
- Task delegation (is this my domain? → hand off to specialist)

### MAF Implementation

```python
from agent_framework import Agent

async def handoff_orchestration(customer_request: str) -> str:
    """Agent assesses request and hands off to appropriate specialist."""
    
    router = Agent(
        client=your_model_client,
        model="gpt-4",
        name="Router",
        instructions="""You assess customer requests.
Decide: Can I handle this, or should it go to a specialist?
- Technical issues → handoff to TechnicalSpecialist
- Billing issues → handoff to BillingSpecialist
- General questions → handle yourself

Respond with ONLY: "HANDLE" or "HANDOFF:<specialist_name>"
Then explain why.""",
    )
    
    technical_specialist = Agent(
        client=your_model_client,
        model="gpt-4",
        name="TechnicalSpecialist",
        instructions="Handle technical support issues expertly.",
    )
    
    billing_specialist = Agent(
        client=your_model_client,
        model="gpt-4",
        name="BillingSpecialist",
        instructions="Handle billing and account issues.",
    )
    
    # Router assesses request
    routing_decision = await router.run(customer_request)
    
    # Route to appropriate specialist
    if "HANDOFF:Technical" in routing_decision:
        return await technical_specialist.run(customer_request)
    elif "HANDOFF:Billing" in routing_decision:
        return await billing_specialist.run(customer_request)
    else:
        return routing_decision
```

### Advantages ✅
- Dynamic routing based on actual task content
- Each agent stays in their domain
- More efficient than manager directing everything
- Natural delegation model

### Disadvantages ❌
- Requires good self-assessment from agents
- Risk of wrong routing decisions
- Multiple agents see the same request (privacy consideration)

---

## 4️⃣ Group Chat Orchestration

**Definition**: Multiple agents collaborate in a shared conversation thread. A chat manager controls turn-taking and flow.

```
Chat Manager orchestrates:
  Agent A ─┐
  Agent B ├─→ Shared Conversation Thread
  Agent C ─┘
  
  Chat Manager decides: Who speaks next?
```

### Variants

**Brainstorming**: Agents contribute ideas freely, build on each other
```
Agent A: "What about machine learning?"
Agent B: "Good idea! We could use reinforcement learning..."
Agent C: "And combine it with expert systems..."
```

**Maker-Checker**: One agent proposes, another validates
```
Maker → Creates solution
  ↓
Checker → Validates against criteria
  ├─ APPROVED → Done
  └─ REJECTED → Back to Maker with feedback (loop)
```

### MAF Implementation (Maker-Checker Example)

```python
from agent_framework import Agent

async def maker_checker_orchestration(task: str) -> str:
    """Maker creates, Checker validates, iterate until approval."""
    
    maker = Agent(
        client=your_model_client,
        model="gpt-4",
        name="Maker",
        instructions="""You create solutions.
Based on feedback from the Checker, revise your solution.
Iterate until approved.""",
    )
    
    checker = Agent(
        client=your_model_client,
        model="gpt-4",
        name="Checker",
        instructions="""You validate solutions against these criteria:
1. Correctness - Is the logic right?
2. Completeness - Does it cover all cases?
3. Quality - Is it well-structured?

Respond with either:
- "APPROVED: Solution is ready"
- "FEEDBACK: Issue 1... Issue 2... [specific feedback]"
""",
    )
    
    max_iterations = 5
    proposal = None
    
    for iteration in range(max_iterations):
        # Maker creates or revises
        if iteration == 0:
            proposal = await maker.run(f"Task: {task}")
        else:
            proposal = await maker.run(f"Feedback from last iteration: {feedback}\n\nRevise your solution.")
        
        # Checker validates
        validation = await checker.run(f"Proposal:\n{proposal}\n\nValidate this.")
        
        if "APPROVED" in validation:
            return proposal
        else:
            feedback = validation  # Extract feedback for next iteration
    
    return proposal  # Return after max iterations
```

### Advantages ✅
- Collaborative problem-solving
- Quality gates built-in (maker-checker)
- Rich discussion captures reasoning
- Good for consensus-building

### Disadvantages ❌
- Complex to orchestrate turn-taking
- Can have infinite loops (need stopping criteria)
- Slower than other patterns (multiple rounds)
- Coordination overhead

---

## 5️⃣ Magentic Orchestration

**Definition**: A manager agent builds a plan, delegates tasks to specialized agents, and synthesizes results. Agents use tools to make changes (not just reasoning).

```
Input → Manager
  ├─ Builds plan: "Need X from source A, Y from source B"
  ├─ Delegates: SubTask1 → Agent1, SubTask2 → Agent2
  │             (Each agent has tools to make changes)
  ├─ Collects results
  └─ Synthesizes final answer
```

### Use Cases
- Complex project planning (manager → design, dev, QA agents)
- Multi-step business processes (manager → data team, approval team, execution team)
- Approval workflows (manager → review agent → approval agent → execution)

### MAF Implementation

```python
from agent_framework import Agent

class MagenticOrchestrator:
    def __init__(self):
        self.manager = Agent(
            client=your_model_client,
            model="gpt-4",
            name="Manager",
            instructions="""You are a project manager.
            
Given a complex goal, you:
1. Break it into sub-tasks
2. Assign each to specialists
3. Coordinate their work
4. Synthesize results

Be explicit about what each specialist should do.""",
        )
        
        self.architect = Agent(
            client=your_model_client,
            model="gpt-4",
            name="Architect",
            instructions="Design system architecture. Use tools to document design.",
            tools=[document_design_tool, review_design_tool],
        )
        
        self.developer = Agent(
            client=your_model_client,
            model="gpt-4",
            name="Developer",
            instructions="Implement the design. Use tools to write and test code.",
            tools=[write_code_tool, test_code_tool],
        )
        
        self.qa = Agent(
            client=your_model_client,
            model="gpt-4",
            name="QA",
            instructions="Test the implementation. Use tools to run tests.",
            tools=[run_tests_tool, report_issues_tool],
        )
    
    async def run(self, goal: str) -> str:
        """Execute complex goal with manager orchestration."""
        
        # Manager plans
        plan = await self.manager.run(
            f"Goal: {goal}\n\n"
            "Create a detailed plan for Architect, Developer, and QA."
        )
        
        # Manager delegates
        arch_task = f"Goal: {goal}\nManager's plan:\n{plan}\n\nDesign the architecture."
        architecture = await self.architect.run(arch_task)
        
        dev_task = f"Goal: {goal}\nArchitecture:\n{architecture}\n\nImplement this."
        implementation = await self.developer.run(dev_task)
        
        qa_task = f"Goal: {goal}\nImplementation:\n{implementation}\n\nTest this thoroughly."
        test_results = await self.qa.run(qa_task)
        
        # Manager synthesizes
        synthesis = await self.manager.run(
            f"Goal: {goal}\n\n"
            f"Architecture: {architecture}\n"
            f"Implementation: {implementation}\n"
            f"Test Results: {test_results}\n\n"
            "Provide final summary and next steps."
        )
        
        return synthesis
```

### Advantages ✅
- Explicit planning and coordination
- Clear delegation and accountability
- Agents use tools to make real changes
- Good for complex decomposable problems
- Manager ensures overall coherence

### Disadvantages ❌
- Manager is a potential bottleneck
- Requires smart manager agent
- Coordination overhead
- If manager's plan is wrong, affects everything downstream

---

## 🤝 Human-in-the-Loop (HITL) Orchestration

**Integration Pattern**: Humans participate in multi-agent workflows at key points.

### Integration Points

**1. Observer in Group Chat**
```
Group Chat: Agent A ↔ Agent B ↔ Agent C
            ↑
         Human watches, can intervene
```

**2. Reviewer in Maker-Checker**
```
Maker → Checker → Human Reviewer → Final Approval
           (if Checker can't decide)
```

**3. Escalation in Handoff/Magentic**
```
Agent assesses: "This is too complex"
     ↓
Route to Human for decision
     ↓
Human decides how to proceed
```

### MAF Implementation (Approval Workflow)

```python
from agent_framework import Agent

async def hitl_approval_workflow(proposal: str) -> str:
    """Agent creates proposal, human approves/rejects."""
    
    proposer = Agent(
        client=your_model_client,
        model="gpt-4",
        name="Proposer",
        instructions="Create detailed proposal for human review.",
    )
    
    # Agent creates proposal
    proposal_text = await proposer.run(proposal)
    
    # Human reviews and decides
    print(f"Proposal:\n{proposal_text}\n")
    human_decision = input("Approve (yes/no)? ")
    
    if human_decision.lower() == "yes":
        # Execute
        return f"APPROVED AND EXECUTING: {proposal_text}"
    else:
        # Get feedback
        feedback = input("Feedback for revision: ")
        
        # Agent revises
        revised = await proposer.run(
            f"Original proposal:\n{proposal_text}\n\n"
            f"Human feedback:\n{feedback}\n\n"
            "Revise the proposal."
        )
        
        # Human reviews again
        print(f"Revised Proposal:\n{revised}\n")
        final_decision = input("Approve now (yes/no)? ")
        
        return f"FINAL: {revised}" if final_decision.lower() == "yes" else "REJECTED"
```

### When to Use
- High-stakes decisions (financial, medical, legal)
- Quality gates (humans validate before proceeding)
- Learning loops (human feedback improves agent behavior)
- Accountability (audit trail of human oversight)

---

## 🎯 Comparison Matrix

| Aspect | Sequential | Parallel | Handoff | Group Chat | Magentic |
|--------|-----------|----------|---------|-----------|----------|
| **Speed** | Slow (linear) | Fast (parallel) | Medium | Medium (turns) | Medium |
| **Complexity** | Simple | Medium | Simple | High | High |
| **Specialization** | Good | Good | Excellent | Good | Excellent |
| **Debugging** | Easy | Medium | Medium | Hard | Medium |
| **Latency** | High | Low | Medium | Medium | Medium |
| **For Data Pipelines** | ✅ | ✗ | ✗ | ✗ | ✗ |
| **For Consensus** | ✗ | ✗ | ✗ | ✅ | ✗ |
| **For Routing** | ✗ | ✗ | ✅ | ✗ | ✗ |
| **For Complex Planning** | ✗ | ✗ | ✗ | ✗ | ✅ |
| **For Quality Gates** | ✗ | ✗ | ✗ | ✅ (maker-checker) | ✗ |

---

## 🏢 Production Considerations

### Deployment in Azure AI Foundry

**Option 1: Agents as Prompt Agents**
- Each agent is a Prompt Agent (no code)
- Foundry orchestrates via Hosted Agent wrapper
- Good for simple patterns (sequential, parallel)

**Option 2: Agents as Hosted Agents**
- Each agent is code (Agent class)
- Your orchestration logic runs as Hosted Agent
- Full control, but more complex
- Recommended for production

### Monitoring

Track these metrics:
- **Routing accuracy** (Handoff): Do agents hand off correctly?
- **Turn completion** (Group Chat): How many turns to reach consensus?
- **Plan quality** (Magentic): Does manager's plan lead to success?
- **Agent failures**: Which agents fail most often?
- **Latency**: Which stage is slowest?

### Error Handling

```python
async def orchestration_with_error_handling(input_data: str) -> str:
    """Production orchestration with fallbacks."""
    
    try:
        result = await primary_orchestration(input_data)
        return result
    
    except AgentFailedError as e:
        logger.error(f"Agent failed: {e}")
        
        # Fallback: Try simpler pattern
        try:
            return await fallback_orchestration(input_data)
        except:
            # Last resort: Escalate to human
            return "ESCALATED_TO_HUMAN"
```

---

## 🎓 Interview Prep

**Questions you should be able to answer:**

1. "Design a customer support system using multiple agents"
   - Answer: Handoff pattern. Router assesses → specialist agents

2. "How would you parallelize work across agents?"
   - Answer: Parallel orchestration. Run agents on same input concurrently

3. "When would you use group chat vs hierarchical?"
   - Answer: Group chat for consensus, hierarchical (magentic) for clear delegation

4. "Design a code review workflow with humans"
   - Answer: Maker-Checker with HITL. Developer → Reviewer → Human Approver

5. "What's the difference between Handoff and Magentic?"
   - Answer: Handoff is dynamic routing (agent decides). Magentic is planned delegation (manager plans).

---

## 🎯 Key Takeaways

✅ **Sequential**: Chain agents for data pipelines (simple, predictable)

✅ **Parallel**: Run agents simultaneously for speed (need to combine results)

✅ **Handoff**: Route dynamically based on context (clean specialization)

✅ **Group Chat**: Collaborate for consensus (complex, iterative)

✅ **Magentic**: Manager plans and delegates (good for complex decomposition)

✅ **HITL**: Integrate humans at critical decision points (high-stakes, accountability)

✅ **Choose based on problem structure**: sequential tasks → sequential pattern, consensus-building → group chat, complex planning → magentic

---

**Next**: Learn about [Design Strategies](./05-design-strategies.md) — patterns, anti-patterns, and production best practices.
