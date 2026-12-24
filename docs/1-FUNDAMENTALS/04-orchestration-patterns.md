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
from autogen import AssistantAgent, UserProxyAgent

class SequentialOrchestrator:
    """Chain agents using MAF"""
    def __init__(self, agents):
        self.agents = agents  # List of agents in order
    
    def run(self, initial_input):
        result = initial_input
        
        for agent in self.agents:
            print(f"Running {agent.name}")
            # In MAF, agents communicate via initiate_chat
            user = UserProxyAgent(name="coordinator", human_input_mode="NEVER")
            user.initiate_chat(agent, message=str(result))
            
            # Get result from agent's last message
            if agent.chat_messages:
                result = agent.chat_messages[-1].get("content")
            else:
                raise Exception(f"Agent {agent.name} failed")
        
        return result

# Example usage with MAF agents
research_agent = AssistantAgent(
    name="Researcher",
    llm_config={"model": "gpt-4"},
    system_message="You gather and research information."
)

analysis_agent = AssistantAgent(
    name="Analyst",
    llm_config={"model": "gpt-4"},
    system_message="You analyze the gathered data."
)

orchestrator = SequentialOrchestrator([research_agent, analysis_agent])
report = orchestrator.run("Topic: Climate change impact on agriculture")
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
import asyncio
from autogen import ConversableAgent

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
            user = UserProxyAgent(name=f"user_{agent.name}", human_input_mode="NEVER")
            # Each agent gets the input
            user.initiate_chat(agent, message=input_data)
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
competitor_agent = AssistantAgent(
    name="CompetitorAnalyst",
    llm_config={"model": "gpt-4"},
    system_message="Analyze competitors"
)

trends_agent = AssistantAgent(
    name="TrendsAnalyst",
    llm_config={"model": "gpt-4"},
    system_message="Analyze market trends"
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
from autogen import AssistantAgent, GroupChat, GroupChatManager

class HierarchicalOrchestrator:
    """Manager delegates to specialists using MAF GroupChat"""
    def __init__(self, manager_agent, specialist_agents):
        self.manager = manager_agent
        self.specialists = {s.name: s for s in specialist_agents}
        
        # Create a group chat with manager and specialists
        self.groupchat = GroupChat(
            agents=[manager_agent] + specialist_agents,
            messages=[],
            max_round=10,
        )
        
        self.chat_manager = GroupChatManager(
            groupchat=self.groupchat,
            llm_config={"model": "gpt-4"}
        )
    
    def run(self, goal):
        # Manager initiates group chat with specialists
        self.manager.initiate_chat(
            self.chat_manager,
            message=f"Coordinate specialists to accomplish: {goal}"
        )
        
        # Return the result from group discussion
        return self.manager.chat_messages[-1].get("content")

# Example using MAF's built-in group chat
manager = AssistantAgent(
    name="ProjectManager",
    llm_config={"model": "gpt-4"},
    system_message="Coordinate architects and engineers to complete the project."
)

architect = AssistantAgent(
    name="Architect",
    llm_config={"model": "gpt-4"},
    system_message="Design system architecture."
)

engineer = AssistantAgent(
    name="Engineer",
    llm_config={"model": "gpt-4"},
    system_message="Implement the architecture."
)

orchestrator = HierarchicalOrchestrator(manager, [architect, engineer])
result = orchestrator.run("Design and build a scalable web application")
```

**How MAF Hierarchical Orchestration Works**:
- `GroupChat` lets manager and specialists communicate
- Manager orchestrates the conversation
- `GroupChatManager` handles turn-taking and coordination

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
from autogen import AssistantAgent, UserProxyAgent

class FeedbackLoopOrchestrator:
    """Iterative refinement using MAF agents"""
    def __init__(self, generator_agent, evaluator_agent, refiner_agent):
        self.generator = generator_agent
        self.evaluator = evaluator_agent
        self.refiner = refiner_agent
        self.max_iterations = 5
    
    def run(self, goal):
        # Generate initial result
        user = UserProxyAgent(name="user", human_input_mode="NEVER")
        user.initiate_chat(self.generator, message=goal)
        result = self.generator.chat_messages[-1].get("content")
        
        for iteration in range(self.max_iterations):
            # Evaluate current result
            user.initiate_chat(
                self.evaluator,
                message=f"Evaluate this result: {result}"
            )
            evaluation = self.evaluator.chat_messages[-1].get("content")
            
            if "meets criteria" in evaluation.lower():
                return result
            
            # Refine based on feedback
            user.initiate_chat(
                self.refiner,
                message=f"Improve based on feedback: {evaluation}\nOriginal: {result}"
            )
            result = self.refiner.chat_messages[-1].get("content")
        
        return result

# Example: Iterative code improvement
generator = AssistantAgent(
    name="CodeGenerator",
    llm_config={"model": "gpt-4"},
    system_message="Generate Python code."
)

evaluator = AssistantAgent(
    name="CodeReviewer",
    llm_config={"model": "gpt-4"},
    system_message="Review code for quality and correctness."
)

refiner = AssistantAgent(
    name="CodeImprover",
    llm_config={"model": "gpt-4"},
    system_message="Improve code based on feedback."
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
from autogen import AssistantAgent, UserProxyAgent

class ConditionalOrchestrator:
    """Intelligent routing using MAF agents"""
    def __init__(self, classifier_agent, specialist_agents):
        self.classifier = classifier_agent
        self.specialists = {s.name: s for s in specialist_agents}
    
    def run(self, input_data):
        # Use classifier to determine problem type
        user = UserProxyAgent(name="user", human_input_mode="NEVER")
        user.initiate_chat(
            self.classifier,
            message=f"Classify this issue type: {input_data}"
        )
        
        classification = self.classifier.chat_messages[-1].get("content")
        problem_type = self.extract_type(classification)
        
        # Route to appropriate specialist
        if problem_type in self.specialists:
            specialist = self.specialists[problem_type]
        else:
            specialist = self.specialists.get("general")
        
        # Specialist handles the issue
        user.initiate_chat(specialist, message=input_data)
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
classifier = AssistantAgent(
    name="IssueClassifier",
    llm_config={"model": "gpt-4"},
    system_message="Classify customer issues by type."
)

technical = AssistantAgent(
    name="technical",
    llm_config={"model": "gpt-4"},
    system_message="Handle technical support issues."
)

billing = AssistantAgent(
    name="billing",
    llm_config={"model": "gpt-4"},
    system_message="Handle billing support issues."
)

general = AssistantAgent(
    name="general",
    llm_config={"model": "gpt-4"},
    system_message="Handle general support issues."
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
from autogen import AssistantAgent, UserProxyAgent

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
        user = UserProxyAgent(name="user", human_input_mode="NEVER")
        
        for agent in self.agents:
            try:
                user.initiate_chat(agent, message=goal)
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
            user = UserProxyAgent(name="fallback_user", human_input_mode="NEVER")
            user.initiate_chat(agent, message=goal)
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
