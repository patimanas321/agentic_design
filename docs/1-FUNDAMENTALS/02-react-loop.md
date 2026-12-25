# Module 1.2: ReAct Loop - The Agent Decision Cycle

## 🧠 What is ReAct?

> **ReAct stands for "Reasoning" and "Acting"** — the fundamental pattern powering most modern AI agents.

The ReAct loop creates a continuous cycle where the agent reasons about what to do, takes an action, observes the result, and repeats until the goal is achieved.

> **Why it matters**: Rather than trying to solve everything in one LLM call, ReAct breaks problems into smaller steps where each step includes both thinking and doing. This interleaving of reasoning with action **grounds the agent in reality** instead of allowing it to hallucinate solutions.

---

## 🔄 The ReAct Loop Explained

The basic cycle has **four core stages**:

| Stage | Description |
|-------|-------------|
| **Thought** | Agent observes current situation and reasons through what needs to happen. What's the goal? What do we know? What tools are available? |
| **Action** | Based on reasoning, agent selects a specific action: calling API, running code, querying database, or asking a question. Actions are concrete and verifiable. |
| **Observation** | Agent receives feedback from environment: API response, code output, etc. **This grounds the agent in reality.** |
| **Repeat** | With new information, agent reasons again and decides on next action. Cycle continues until goal is reached or agent recognizes it's stuck. |

---

## 📊 Visualizing the Loop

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

---

## 🎯 Practical Example

Let's say we have an agent tasked with **"Find the current weather in New York and tell me if I need an umbrella."**

**Iteration 1:**
- **Thought**: "I need to find the current weather in New York. I have a weather API available."
- **Action**: Call weather_api("New York")
- **Observation**: Returns {"temperature": 65F, "condition": "rainy", "humidity": 85%}

**Iteration 2:**
- **Thought**: "The weather is rainy. I should check if the rain is expected to continue before recommending an umbrella."
- **Action**: Call weather_api("New York", forecast=true)
- **Observation**: Returns forecast with 80% chance of rain for next 4 hours

**Iteration 3:**
- **Thought**: "It's rainy now and will likely continue. The recommendation is clear."
- **Action**: Return result
- **Observation**: Task complete

> **Example in Code (Using Microsoft Agent Framework)**:

```python
from typing import Annotated
from pydantic import Field
from agent_framework import Agent, tool
from agent_framework.openai import OpenAIChatClient

# Define tool using @tool decorator
@tool(description="Get weather for a location, optionally with forecast")
def weather_api(
    location: Annotated[str, Field(description="The location to get weather for")],
    forecast: Annotated[bool, Field(description="Include forecast if True")] = False
) -> str:
    """Get current weather or forecast for a location."""
    # This would call real weather API
    return f"Weather data for {location}"

async def main() -> None:
    # Create the agent with the weather tool
    agent = Agent(
        client=OpenAIChatClient(),
        name="WeatherAssistant",
        tools=[weather_api],  # Pass tools directly
        instructions="You are a weather assistant. Use the weather_api tool to find information.",
    )
    
    # Create a session to track the ReAct loop iterations
    session = agent.create_session()
    
    # Run the agent - it will iterate: Thought → Action (call tool) → Observation → Repeat
    response = await agent.run(
        "Find the current weather in New York and tell me if I need an umbrella.",
        session=session
    )
    
    # Print the response
    print(f"Agent: {response}")

if __name__ == "__main__":
    asyncio.run(main())
```

**How this implements ReAct**:
- **Thought**: LLM reasons about the goal and available tools
- **Action**: Agent calls weather_api (the tool)
- **Observation**: Tool returns weather data to the agent
- **Repeat**: Agent decides if more actions needed based on observation

---

## 🤔 Is ReAct Automatic or Do We Need to Set It Up?

**The Answer: It depends on the framework.**

### How MAF Handles ReAct (Implicit/Automatic)

In **Microsoft Agent Framework**, when you create an agent with tools, ReAct happens **automatically**:

```python
agent = Agent(
    client=client,
    tools=[weather_api],  # Just pass tools
    instructions="...",
)

response = await agent.run("Find weather in New York")
# ✅ ReAct loop happens automatically
# ✅ Agent reasons, calls tools, observes, repeats
# ✅ No special "enable ReAct" flag needed
```

The LLM naturally implements ReAct behavior when given:
- 🧠 Clear instructions (the reasoning substrate)
- 🔧 Available tools (the action substrate)
- 💬 Conversation history (the observation substrate)

### Framework Comparison

| Framework | ReAct Behavior | Setup Required |
|---|---|---|
| **MAF (Microsoft Agent Framework)** | Implicit/Automatic | None - just add tools |
| **Claude API (Anthropic)** | Implicit/Automatic | None - use `tool_use` extension |
| **OpenAI API** | Requires explicit config | Must set `tool_choice="auto"` |
| **LangChain** | No default | Must create `ReActAgent` class |
| **AutoGen** | Configurable per agent type | Depends on agent configuration |
| **CrewAI** | Task-based, not pure ReAct | Different orchestration model |

### Key Insight

> Modern large language models (GPT-4, Claude, etc.) are trained on reasoning patterns that naturally lean towards ReAct-like behavior. **Frameworks that expose this naturally (MAF, Claude API) don't require additional setup.** Other frameworks may require explicit ReAct chains or custom orchestration.

---

## ⚡ Why ReAct Works

| Aspect | Benefit |
|--------|---------|
| **Grounding** | Each observation connects agent to real feedback. Prevents divergence into false assumptions. |
| **Transparency** | Each iteration is visible. Exactly what the agent was thinking and why. Builds trust and helps debug failures. |
| **Flexibility** | Agent isn't locked into predetermined plan. Adapts based on actual results. |
| **Efficiency** | Interleaving reasoning and action often finds solutions faster than trying to plan everything upfront. |

---

## 🔧 Extending ReAct

ReAct can be enhanced in several powerful ways:

| Enhancement | Description |
|---|---|
| **Adding Reflection** | After observing a failed action, agent can reflect on what went wrong before trying again. |
| **Tool Refinement** | Agent can call multiple tools in sequence to gather information before making decisions. |
| **Memory Management** | Long-running agents benefit from summaries of past interactions to stay focused. |
| **Human-in-the-Loop** | Agent can ask for human feedback instead of always choosing an action automatically. |

### 1️⃣ Adding Reflection

After a failed action, the agent pauses to reflect on what went wrong:

```python
async def reflected_react_agent(task: str) -> str:
    """Agent that reflects on failures."""
    agent = Agent(
        client=client,
        tools=[tool1, tool2],
        instructions="""When an action fails:
1. Observe the error/result
2. REFLECT: Why did this fail? What assumption was wrong?
3. Try a different approach
4. Only give up after 3 different attempts""",
    )
    
    response = await agent.run(task)
    return response
```

**Benefits**:
- ✅ Avoids repeating same mistake
- ✅ Improves problem-solving on complex tasks
- ✅ Makes debugging easier (can see agent's reasoning)

---

### 2️⃣ Tool Refinement (Sequential Tool Calling)

Agent gathers information from multiple tools before deciding:

```python
async def refined_tool_agent(task: str) -> str:
    """Agent that calls multiple tools sequentially."""
    
    def search_database(query: str) -> str:
        """Search internal database."""
        return f"Results for: {query}"
    
    def validate_data(data: str) -> bool:
        """Validate found data."""
        return len(data) > 0
    
    def enrich_result(data: str) -> str:
        """Add additional context."""
        return f"Enriched: {data}"
    
    tools = [
        Tool(name="search", func=search_database),
        Tool(name="validate", func=validate_data),
        Tool(name="enrich", func=enrich_result),
    ]
    
    agent = Agent(
        client=client,
        tools=tools,
        instructions="""For complex queries:
1. SEARCH the database for base information
2. VALIDATE that results are reliable
3. ENRICH with additional context
4. Present complete answer""",
    )
    
    return await agent.run(task)
```

**Benefits**:
- ✅ More thorough information gathering
- ✅ Higher quality decisions
- ✅ Visible information pipeline

---

### 3️⃣ Memory Management

Long-running agents maintain summaries to stay focused:

```python
async def memory_aware_agent(task: str, session_id: str) -> str:
    """Agent with memory management."""
    
    # Retrieve summary of previous interactions
    memory_summary = await get_memory_summary(session_id)
    
    agent = Agent(
        client=client,
        tools=tools,
        instructions=f"""You are helping a user with {task}.
        
Previous Context (summarized):
{memory_summary}

Current Request: {task}

Use previous context to avoid redundant work.
If conversation is getting long, suggest summarizing progress.""",
    )
    
    response = await agent.run(task)
    
    # Store key facts from this interaction
    await store_memory(session_id, response)
    
    return response

async def get_memory_summary(session_id: str) -> str:
    """Get summary of previous conversation."""
    # In practice, this would query a database
    return "Previous: User asked about X, we found Y, user then asked about Z"

async def store_memory(session_id: str, response: str) -> None:
    """Store key facts from response."""
    # In practice, extract key facts and store in database
    pass
```

**Benefits**:
- ✅ Agents don't repeat work
- ✅ Longer conversations stay efficient
- ✅ Maintains context across sessions

---

### 4️⃣ Human-in-the-Loop

Agent can ask for human feedback instead of deciding alone:

```python
async def human_in_loop_agent(task: str) -> str:
    """Agent that can ask for human feedback."""
    
    def ask_human(question: str) -> str:
        """Ask human for input."""
        # In practice, this would be a UI/API endpoint
        print(f"Agent asks: {question}")
        return input("Your response: ")
    
    agent = Agent(
        client=client,
        tools=[ask_human] + other_tools,
        instructions="""For important decisions:
1. Gather information with tools
2. If you're less than 80% confident, ASK_HUMAN
3. Wait for human feedback
4. Proceed with their guidance""",
    )
    
    return await agent.run(task)
```

**Benefits**:
- ✅ High-stakes decisions involve humans
- ✅ Agents can ask clarifying questions
- ✅ Prevents autonomous mistakes

---

## ❌ Common Failure Modes

| Failure Mode | Explanation | Solution |
|---|---|---|
| **Infinite Loops** | Agent keeps taking same action without progress | Needs mechanism to recognize and try something different |
| **Tool Misuse** | Agent doesn't understand tool's requirements | May call it incorrectly repeatedly |
| **Hallucination Persistence** | Agent hallucinates info, tool returns "not found" | May keep trying variations of same wrong approach |

### How to Prevent These

```python
async def robust_agent(task: str) -> str:
    """Agent with failure protections."""
    
    agent = Agent(
        client=client,
        tools=tools,
        instructions="""FAILURE PREVENTION:

1. INFINITE LOOPS:
   - Track what you've tried
   - If 3 attempts fail, STOP and explain why
   - Don't retry same exact tool call

2. TOOL MISUSE:
   - Read tool descriptions carefully
   - Check required parameters
   - If tool returns error, adjust parameters

3. HALLUCINATION:
   - Only claim facts supported by tool results
   - If tool says "not found", accept it
   - Don't invent alternative answers
   - Ask for clarification instead""",
    )
    
    return await agent.run(task)
```

---

## 🎯 Key Takeaways

✅ **ReAct interleaves reasoning and action** – Thought → Action → Observation → Repeat

✅ **Grounded in reality** – Each observation prevents hallucination spirals

✅ **Simple but powerful** – Enables complex multi-step reasoning

✅ **Fully extensible** – Add reflection, memory, and human oversight as needed

✅ **Transparent by design** – Each step visible for debugging and trust-building

✅ **Foundation of modern agents** – Powers systems from code assistants to research tools

✅ **Production-ready patterns** – Extend ReAct to handle real-world complexity

---

**Next**: Learn about [Agent Architecture](./03-agent-architecture.md) — how to structure agents for real-world tasks.
