# Module 1.4: Orchestration Patterns

## 🎯 Why Orchestration Matters

As agents become more capable, single agent systems often hit limitations. Complex problems require:
- ✅ Multiple specialized agents working together
- ✅ Different reasoning strategies for different parts
- ✅ Clear handoffs between processing stages

Good orchestration ensures:

| Principle | Benefit |
|---|---|
| **Specialization** | Each agent focuses on what it does best |
| **Flow** | Results flow correctly between components |
| **Isolation** | Failures in one part don't cascade everywhere |
| **Debuggability** | Overall system is understandable and traceable |

---

## 🔗 Sequential Orchestration

The simplest pattern chains agents in a sequence: Agent A → Agent B → Agent C

**Use Cases**: 
- Data processing pipelines
- Document analysis (extract → summarize → recommend)
- Multi-stage reasoning where each step builds on previous

**Advantages**: Simple, easy to understand, good error tracking at each stage

**Disadvantages**: Later stages depend on earlier ones being correct. If research agent misses something, it affects everything downstream.

> **Example**: Sequential pipeline with error handling:

> **Example using Microsoft Agent Framework**:

```python
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient

class SequentialOrchestrator:
    """Chain agents sequentially using MAF"""
    def __init__(self, agents):
        self.agents = agents  # List of Agent instances
    
    async def run(self, initial_input: str):
        """Run agents in sequence"""
        result = initial_input
        
        for agent in self.agents:
            print(f"Running {agent.name}...")
            try:
                # MAF agents run independently - pass result to next agent
                result = await agent.run(str(result))
                print(f"  ✓ {agent.name} completed")
            except Exception as e:
                raise Exception(f"Agent {agent.name} failed: {e}")
        
        return result

async def main() -> None:
    # Create individual agents using MAF
    research_agent = Agent(
        client=OpenAIChatClient(),
        name="Researcher",
        instructions="You gather and research information.",
    )
    
    analysis_agent = Agent(
        client=OpenAIChatClient(),
        name="Analyst",
        instructions="You analyze the gathered data.",
    )
    
    # Create orchestrator and run
    orchestrator = SequentialOrchestrator([research_agent, analysis_agent])
    report = await orchestrator.run("Topic: Climate change impact on agriculture")
    print(f"\nFinal Report:\n{report}")

if __name__ == "__main__":
    asyncio.run(main())
```

**How MAF Sequential Orchestration Works**:
- Each agent in sequence receives output from previous agent
- `initiate_chat()` manages the communication
- Results accessible via `agent.chat_messages`

---

**Advantages**: Simple, easy to understand, good error tracking at each stage

**Disadvantages**: Later stages depend on earlier ones being correct. If the research agent misses something, it affects everything downstream.

---

## ⚙️ Parallel Orchestration

Multiple agents work simultaneously on different aspects of a problem, then results are combined.

**Use Cases**:
- Market research (competitors, trends, pricing agents in parallel)
- Code reviews (performance, security, style agents simultaneously)
- Multi-perspective analysis

**Advantages**: Faster than sequential, leverages multiple specializations, more robust (if one fails, others still produce partial results)

**Disadvantages**: Result combination is non-trivial, harder to debug, requires coordination

> **Example**: ParallelOrchestrator with concurrent execution:

> **Example using Microsoft Agent Framework (AsyncIO for Parallel)**:

```python
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient
class ParallelOrchestrator:
    """Run multiple MAF agents in parallel"""
    def __init__(self, agents):
        self.agents = agents
    
    def run(self, input_data):
        """Run all agents concurrently and combine results"""
        results = {}
        
        # In MAF, we can run multiple agent conversations concurrently
        # Each agent processes the same input independently
        for agent in self.agents:
            # Each agent gets the input
            # Collect results from chat history
            results[agent.name] = agent.chat_messages
        
        return self.combine_results(results)
    
    def combine_results(self, results):
        """Merge outputs from multiple agents"""
        combined = {}
        for agent_name, chat_history in results.items():
            if chat_history:
                combined[agent_name] = chat_history[-1].get("content")
        return combined

# Example: Market analysis using parallel MAF agents
competitor_agent = Agent(
        client=OpenAIChatClient(),
        name="CompetitorAnalyst",
        instructions="Analyze competitors",
    )

trends_agent = Agent(
        client=OpenAIChatClient(),
        name="TrendsAnalyst",
        instructions="Analyze market trends",
    )

orchestrator = ParallelOrchestrator([competitor_agent, trends_agent])
analysis = orchestrator.run("Analyze the AI market")
```

**How MAF Parallel Orchestration Works**:
- Each agent runs independently with same input
- Results collected from each agent's `chat_messages`
- Results combined into unified analysis

---

**Advantages**: Faster than sequential, leverages multiple specializations, more robust (if one agent fails, others still produce partial results)

**Disadvantages**: Result combination is non-trivial, harder to debug, requires coordination

---

## 🏢 Hierarchical Orchestration

A manager agent breaks down complex tasks and delegates to specialized sub-agents.

**Use Cases**:
- Software development (manager → design, implementation, testing specialists)
- Customer service (manager assesses issue → delegates to specialist)
- Strategic planning (manager → research, analysis, strategy teams)

**Advantages**: Clear task decomposition, good for complex problems, manager ensures coherence

**Disadvantages**: Manager agent must be smart, coordination overhead, potential bottleneck at manager level

> **Example**: HierarchicalOrchestrator with task decomposition:

> **Example using Microsoft Agent Framework**:

```python
import asyncio
from typing import Dict, Any
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient

class HierarchicalOrchestrator:
    """Manager delegates to specialists using MAF."""
    
    def __init__(self, manager_agent: Agent, specialist_agents: list) -> None:
        self.manager = manager_agent
        self.specialists = {s.name: s for s in specialist_agents}
    
    async def run(self, goal: str) -> str:
        """Manager orchestrates specialists to accomplish goal."""
        
        # Manager plans the work
        plan = await self.manager.chat(
            f"Goal: {goal}\nCreate a step-by-step plan for the team."
        )
        
        # Manager coordinates with each specialist
        results = {}
        for name, specialist in self.specialists.items():
            result = await specialist.chat(
                f"Goal: {goal}\nManager's plan: {plan}\n"
                f"What is your role in accomplishing this?"
            )
            results[name] = result
        
        # Manager synthesizes results
        synthesis = await self.manager.chat(
            f"Specialist results: {results}\n"
            "Synthesize these into final outcome."
        )
        
        return synthesis

async def main() -> None:
    # Example using MAF agents
    manager = Agent(
        client=OpenAIChatClient(),
        name="ProjectManager",
        instructions="Coordinate architects and engineers to complete the project.",
    )

    architect = Agent(
        client=OpenAIChatClient(),
        name="Architect",
        instructions="Design system architecture.",
    )

    engineer = Agent(
        client=OpenAIChatClient(),
        name="Engineer",
        instructions="Implement the architecture.",
    )

    orchestrator = HierarchicalOrchestrator(manager, [architect, engineer])
    result = await orchestrator.run("Design and build a scalable web application")
    print(f"Result: {result}")

if __name__ == "__main__":
    asyncio.run(main())
```

**How MAF Hierarchical Orchestration Works**:
- Manager agent coordinates with specialist agents
- Manager maintains context and ensures alignment
- Clear task decomposition and delegation

**Advantages**: Clear task decomposition, good for complex problems, manager ensures coherence.

**Disadvantages**: Manager agent must be smart, coordination overhead, potential bottleneck at manager level.

---

## 🔄 Feedback Loop Orchestration

Agents iteratively refine results based on feedback or evaluation.

**Use Cases**:
- Content creation (draft → review → revise)
- Problem-solving (solve → evaluate → improve)
- Testing (run tests → analyze failures → improve code)

**Advantages**: Continuous improvement, quality control, natural for iterative processes

**Disadvantages**: Can be slow (multiple iterations), needs good stopping criteria, risk of infinite loops

> **Example**: FeedbackLoopOrchestrator for iterative refinement:

> **Example using Microsoft Agent Framework**:

```python
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient
class FeedbackLoopOrchestrator:
    """Iterative refinement using MAF agents"""
    def __init__(self, generator_agent, evaluator_agent, refiner_agent):
        self.generator = generator_agent
        self.evaluator = evaluator_agent
        self.refiner = refiner_agent
        self.max_iterations = 5
    
    def run(self, goal):
        # Generate initial result
        result = self.generator.chat_messages[-1].get("content")
        
        for iteration in range(self.max_iterations):
            # Evaluate current result
            evaluation = self.evaluator.chat_messages[-1].get("content")
            
            if "meets criteria" in evaluation.lower():
                return result
            
            # Refine based on feedback
            result = self.refiner.chat_messages[-1].get("content")
        
        return result

# Example: Iterative code improvement
generator = Agent(
        client=OpenAIChatClient(),
        name="CodeGenerator",
        instructions="Generate Python code.",
    )

evaluator = Agent(
        client=OpenAIChatClient(),
        name="CodeReviewer",
        instructions="Review code for quality and correctness.",
    )

refiner = Agent(
        client=OpenAIChatClient(),
        name="CodeImprover",
        instructions="Improve code based on feedback.",
    )

orchestrator = FeedbackLoopOrchestrator(generator, evaluator, refiner)
improved_code = orchestrator.run("Generate a function to sort arrays efficiently")
```

**How MAF Feedback Loop Works**:
- Generator produces initial result
- Evaluator checks quality  
- Refiner iterates until quality threshold met
- Each agent stores full conversation in `chat_messages`

---

**Advantages**: Continuous improvement, quality control, natural for iterative processes.

**Disadvantages**: Can be slow (multiple iterations), needs good stopping criteria, risk of infinite loops.

---

## 🚦 Conditional Orchestration

Decisions about which path to take are made dynamically based on the problem.

**Use Cases**:
- Customer support routing (easy → simple agent, complex → expert agent)
- Medical diagnosis (different agents for different symptoms)
- Fraud detection (different analysis based on transaction type)

**Advantages**: Agents stay specialized, efficient routing, easy to add new types

**Disadvantages**: Classification must be accurate, edge cases can be tricky

> **Example**: ConditionalOrchestrator with intelligent routing:

> **Example using Microsoft Agent Framework**:

```python
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient
class ConditionalOrchestrator:
    """Intelligent routing using MAF agents"""
    def __init__(self, classifier_agent, specialist_agents):
        self.classifier = classifier_agent
        self.specialists = {s.name: s for s in specialist_agents}
    
    def run(self, input_data):
        # Use classifier to determine problem type
        classification = self.classifier.chat_messages[-1].get("content")
        problem_type = self.extract_type(classification)
        
        # Route to appropriate specialist
        if problem_type in self.specialists:
            specialist = self.specialists[problem_type]
        else:
            specialist = self.specialists.get("general")
        
        # Specialist handles the issue
        return specialist.chat_messages[-1].get("content")
    
    def extract_type(self, classification):
        """Extract problem type from classifier response"""
        # Simple extraction logic
        if "technical" in classification.lower():
            return "technical"
        elif "billing" in classification.lower():
            return "billing"
        return "general"

# Example: Customer support routing
classifier = Agent(
        client=OpenAIChatClient(),
        name="IssueClassifier",
        instructions="Classify customer issues by type.",
    )

technical = Agent(
        client=OpenAIChatClient(),
        name="technical",
        instructions="Handle technical support issues.",
    )

billing = Agent(
        client=OpenAIChatClient(),
        name="billing",
        instructions="Handle billing support issues.",
    )

general = Agent(
        client=OpenAIChatClient(),
        name="general",
        instructions="Handle general support issues.",
    )

orchestrator = ConditionalOrchestrator(classifier, [technical, billing, general])
result = orchestrator.run("My credit card was charged twice!")
```

**How MAF Conditional Routing Works**:
- Classifier analyzes problem and returns classification
- Appropriate specialist selected based on classification
- Issue routed to specialist for handling

**Advantages**: Agents stay specialized, efficient routing, easy to add new types.

**Disadvantages**: Classification must be accurate, edge cases can be tricky.

---

## ✅ Best Practices

| Practice | Why It Matters |
|---|---|
| **Start simple** | Begin with sequential, expand complexity only when needed |
| **Explicit interfaces** | Each agent has clear input/output contracts. No surprises downstream. |
| **Error handling** | Anticipate failures at each boundary. What if one agent fails? |
| **Monitoring** | Track which orchestration paths are taken. Is work being routed correctly? |
| **Testing** | Test each agent independently, then test orchestration. Use synthetic test cases. |

> **Example**: RobustOrchestrator with error handling and fallback:

> **Example using Microsoft Agent Framework**:

```python
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient
class RobustOrchestrator:
    """Production-ready orchestration with error handling using MAF"""
    def __init__(self, agents, config):
        self.agents = agents
        self.config = config
        self.logger = setup_logging()
    
    def run(self, goal):
        try:
            # Execute orchestration using MAF agents
            result = self._orchestrate(goal)
            self.logger.info(f"Success: {goal}")
            return result
        
        except Exception as e:
            self.logger.error(f"Orchestration failed: {e}")
            
            # Try fallback
            if self.config.enable_fallback:
                return self._fallback_orchestration(goal)
            else:
                raise
    
    def _orchestrate(self, goal):
        """Execute primary orchestration pattern"""
        for agent in self.agents:
            try:
                # Check if successful
                if agent.chat_messages:
                    continue
                else:
                    raise Exception(f"{agent.name} produced no output")
            except Exception as e:
                self.logger.error(f"Agent {agent.name} failed: {e}")
                raise
        
        return self.agents[-1].chat_messages[-1].get("content")
    
    def _fallback_orchestration(self, goal):
        """Simple sequential fallback"""
        for agent in self.agents:
        return "Fallback completed"
```

**How MAF Robust Orchestration Works**:
- Try-catch wraps orchestration logic
- Each agent execution monitored
- Fallback strategy if primary fails
- Full logging via `chat_messages`

---

## 🎯 Key Takeaways

✅ **Sequential**: Simple but linear, good for data pipelines

✅ **Parallel**: Faster, leverages multiple specialties, complex coordination

✅ **Hierarchical**: Good for large decomposable problems, requires smart manager

✅ **Feedback loops**: Iterative improvement, needs clear stopping criteria

✅ **Conditional**: Efficient routing, requires good classification

✅ **Start simple**: Add complexity only when needed

✅ **Explicit interfaces & error handling**: Essential for robust systems

---

**Next**: Learn about [Design Strategies](./05-design-strategies.md) — patterns, challenges, and safety considerations.
