# Module 1.2: ReAct Loop - The Agent Decision Cycle

## What is ReAct?

ReAct stands for "Reasoning" and "Acting". It's the fundamental pattern that powers most modern AI agents. The ReAct loop creates a continuous cycle where the agent reasons about what to do, takes an action, observes the result, and repeats until the goal is achieved.

The genius of ReAct is its simplicity: rather than trying to solve everything in one LLM call, it breaks problems into smaller steps where each step includes both thinking and doing. This interleaving of reasoning with action grounds the agent in reality instead of allowing it to hallucinate solutions.

## The ReAct Loop Explained

The basic cycle has four stages:

**Thought**: The agent observes the current situation and thinks through what needs to happen next. What's the goal? What do we know? What tools are available? This reasoning phase leverages the LLM's reasoning capabilities.

**Action**: Based on its reasoning, the agent selects a specific action to take. This might be calling an API, running code, querying a database, or asking a question. Actions are concrete and verifiable.

**Observation**: The agent receives feedback from the environment. If it called an API, what was the response? If it ran code, what was the output? This grounds the agent in reality.

**Repeat**: With new information from the observation, the agent reasons again and decides on the next action. The cycle continues until the goal is reached or the agent recognizes it's stuck.

## Visualizing the Loop

```
┌─────────────────────────────────────┐
│   Start: User provides task/goal    │
└─────────────────┬───────────────────┘
                  │
         ┌────────▼────────┐
         │  Thought        │
         │ (Reasoning)     │
         └────────┬────────┘
                  │
         ┌────────▼────────┐
         │  Action         │
         │ (Execute Tool)  │
         └────────┬────────┘
                  │
         ┌────────▼────────┐
         │  Observation    │
         │ (Get Result)    │
         └────────┬────────┘
                  │
         ┌────────▼─────────────┐
         │ Goal Reached?       │
         └────────┬────────┬───┘
                  │        │
              Yes │        │ No
                  │        └──────┐
                  │               │
         ┌────────▼────────┐      │
         │  Return Result  │      │
         └─────────────────┘      │
                  ▲               │
                  └───────────────┘
```

## Practical Example

Let's say we have an agent tasked with "Find the current weather in New York and tell me if I need an umbrella."

**Iteration 1:**
- Thought: "I need to find the current weather in New York. I have a weather API available."
- Action: Call weather_api("New York")
- Observation: Returns {"temperature": 65F, "condition": "rainy", "humidity": 85%}

**Iteration 2:**
- Thought: "The weather is rainy. I should check if the rain is expected to continue before recommending an umbrella."
- Action: Call weather_api("New York", forecast=true)
- Observation: Returns forecast with 80% chance of rain for next 4 hours

**Iteration 3:**
- Thought: "It's rainy now and will likely continue. The recommendation is clear."
- Action: Return result
- Observation: Task complete

Here's a code example showing the structure:

```python
def react_loop(goal, agent_tools):
    agent_memory = []
    max_iterations = 10
    
    for iteration in range(max_iterations):
        # THOUGHT: Reason about current state
        current_state = summarize_memory(agent_memory)
        thought = llm.generate(f"Given: {current_state}\nGoal: {goal}\nWhat should I do?")
        
        # ACTION: Choose and execute a tool
        action = parse_action(thought)
        if action.type == "final_answer":
            return action.content
        
        result = execute_tool(action.tool, action.args)
        
        # OBSERVATION: Record what happened
        agent_memory.append({
            "thought": thought,
            "action": action,
            "observation": result
        })
    
    return "Max iterations reached"
```

## Why ReAct Works

**Grounding**: Each observation connects the agent to real feedback. This prevents the agent from diverging into false assumptions.

**Transparency**: Each iteration is visible. We can see exactly what the agent was thinking and why it took each action. This builds trust and helps debug failures.

**Flexibility**: The agent isn't locked into a predetermined plan. It adapts based on actual results.

**Efficiency**: By interleaving reasoning and action, agents often find solutions faster than trying to plan everything upfront.

## Extending ReAct

The basic ReAct loop can be enhanced in several ways:

**Adding reflection**: After observing a failed action, the agent can reflect on what went wrong before trying again.

**Tool refinement**: The agent can call multiple tools in sequence to gather information before making decisions.

**Memory management**: Long-running agents benefit from summaries of past interactions to stay focused.

**Human-in-the-loop**: The agent can ask for human feedback instead of always choosing an action automatically.

## Common Failure Modes

**Infinite loops**: If the agent keeps taking the same action without progress, it needs a mechanism to recognize this and try something different.

**Tool misuse**: If the agent doesn't understand a tool's requirements, it may call it incorrectly repeatedly.

**Hallucination persistence**: If the agent hallucinates information and the tool returns "not found", it may keep trying variations of the same wrong approach.

## Key Takeaways

- ReAct alternates between reasoning (Thought) and action (Action) with observation (Observation) closing the loop
- This interleaving grounds agents in reality and prevents hallucination spirals
- The pattern is simple but powerful, enabling complex multi-step reasoning
- ReAct can be extended with reflection, better memory, and human oversight
- Transparency of each step enables debugging and trust

## See Also

- Module 1.1: Agent Fundamentals - Components and concepts
- Module 1.3: Agent Architecture - Building robust agents
- Module 1.4: Orchestration Patterns - Combining multiple ReAct loops
