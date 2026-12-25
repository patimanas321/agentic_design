# Module 1.2: ReAct Loop - The Agent Decision Cycle

## 🧠 What is ReAct?

**ReAct** = "Reasoning" + "Acting"

The agent cycles: **Thought → Action → Observation → Repeat** until the goal is achieved. Each step grounds the agent in reality, preventing hallucinations.

## 🔄 The Loop

| Stage | What Happens |
|-------|-------------|
| **Thought** | Agent reasons: "What's needed? What tools do I have?" |
| **Action** | Agent selects a concrete action: call API, run code, query database. |
| **Observation** | Agent sees the result. This is the grounding — reality feedback. |
| **Repeat** | Based on what it learned, agent decides next action or returns result. |

```
Thought → Action → Observation
   ↑                    ↓
   └────────────────────┘
(repeat until goal achieved)
```

## 🎯 Example

Task: "Find weather in NYC. Do I need an umbrella?"

1. **Thought**: "I need current weather. I have a weather_api tool."
2. **Action**: Call weather_api("NYC") → Returns "rainy, 65°F"
3. **Observation**: It's rainy, but I should check forecast.
4. **Action**: Call weather_api("NYC", forecast=true) → "80% rain next 4 hours"
5. **Thought**: Clear recommendation.
6. **Return**: "Yes, bring an umbrella."

## ⚡ In Code

```python
from agent_framework import Agent

# Define a tool
def weather_api(location: str, forecast: bool = False) -> str:
    """Get weather for a location."""
    return f"Weather data for {location}"

# Create agent with tool
agent = Agent(
    client=your_model_client,
    model="gpt-4",
    tools=[weather_api],
    instructions="Use weather_api to answer weather questions.",
)

# Run — ReAct happens automatically
session = agent.create_session()
response = await agent.run("Weather in NYC? Need umbrella?", session=session)
```

**ReAct is automatic** in MAF. Just add tools to your agent.

## 🤔 Why It Works

✅ **Grounded in reality** — Each observation prevents hallucination spirals  
✅ **Transparent** — Every step visible for debugging  
✅ **Flexible** — Agent adapts based on actual results  
✅ **Efficient** — Often finds solutions faster than trying to plan everything upfront

## 🎯 Key Takeaways

✅ **ReAct interleaves reasoning and action** — Thought → Action → Observation → Repeat

✅ **Grounded in reality** — Each observation prevents hallucination

✅ **Automatic in MAF** — Just add tools, ReAct happens

✅ **Transparent** — Every step visible for debugging

---

**Next**: Learn about [Agent Architecture](./03-agent-architecture.md) — how to structure agents for real-world tasks.
