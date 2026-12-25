# Module 1.1: AI Agent Fundamentals

## What are AI Agents?

> **An AI agent is a software system that perceives its environment, reasons about it, and takes autonomous actions to achieve specific goals.**

Unlike traditional software that rigidly follows predetermined instructions, **agents think and adapt**. They observe their surroundings, make decisions based on current conditions, and execute actions. When things change, they adjust course.

**Core Idea**: Agents combine three things:
1. 🧠 **Perception** – Understanding the current situation
2. 🤔 **Reasoning** – Deciding what to do next
3. ⚡ **Action** – Actually doing it

Think of it like a human solving a problem: you observe, think, try something, see if it worked, then repeat.

---

## Core Components of an Agent

An effective agent has **5 essential parts** that work together:

### 1️⃣ **Perception** – Eyes and Ears
The agent gathers information about its environment.

| Source | Example |
|--------|---------|
| **User Input** | Questions, commands, data |
| **System State** | File contents, database records |
| **APIs** | Real-time data, external services |
| **Sensors** | Images, audio, IoT signals |

> **Why it matters**: Poor perception = poor decisions. Garbage in, garbage out.

---

### 2️⃣ **Knowledge & Memory** – The Brain's Storage
Agents maintain **three types of memory**:

| Memory Type | What It Stores | Lifespan |
|---|---|---|
| **Working Memory** | Current task, recent events | Seconds to minutes |
| **Long-Term Memory** | Past experiences, learned patterns | Across sessions |
| **Semantic Memory** | Domain knowledge, facts | Permanent reference |

**Example**: An agent helping with code reviews needs:
- Working: The current code being reviewed
- Long-term: Code patterns it's seen work before
- Semantic: Python syntax rules, best practices

---

### 3️⃣ **Reasoning Engine** – The Mind
Usually an **LLM** (Large Language Model) that:
- 🔍 Analyzes perceived information
- 💭 Thinks about consequences
- 📋 Plans next steps
- 🎯 Decides which action to take

> **This is where the "AI" happens** – the model reasons about what to do next.

---

### 4️⃣ **Action Execution** – The Hands
Agents don't just think—they **actually do things**:

```
API Call    → Send request to external service
Code Run    → Execute Python, SQL, or commands
File Modify → Create, edit, delete files
Web Nav     → Click buttons, fill forms, navigate
Communicate→ Reply to users, post messages
```

> **Power Principle**: The more tools available, the more an agent can accomplish. But more tools = higher complexity.

---

### 5️⃣ **Evaluation Mechanism** – The Feedback Loop
The agent constantly asks: **"Did that work?"**

```
Action Taken
     ↓
Got Result
     ↓
Compare to Goal
     ↓
Success? Keep Going | Failure? Adjust & Retry
```

This feedback loop is **crucial for learning and adaptation**.

---

## Why Agents Matter

| Traditional Software | AI Agents |
|---|---|
| ❌ Humans must anticipate all scenarios | ✅ Agents adapt to new situations |
| ❌ Code breaks on unexpected inputs | ✅ Reasoning handles edge cases |
| ❌ Rigid, inflexible logic | ✅ Flexible, reasoning-based logic |
| ❌ Can't explain why it failed | ✅ Can explain reasoning transparently |
| ❌ Needs reprogramming for new domains | ✅ Can transfer knowledge across domains |

**What agents enable**:
- ✅ Solve **complex multi-step problems** automatically
- ✅ **Adapt** when circumstances change
- ✅ **Explain** their reasoning clearly
- ✅ **Learn** from feedback and improve
- ✅ **Scale** to new domains with minimal adjustment

---

## Agent Types: When to Use What

## Conceptual Agent Patterns

These patterns describe how agents **think** (not how they're deployed). They're useful for interview prep and design discussions:

### **1. Task-Focused Agents** 🎯
- **What**: Expert in one specific domain
- **Best for**: Customer service, code analysis, data processing
- **Pros**: Very accurate in their domain
- **Cons**: Struggles outside their specialty

**Example**: A "bug finder" agent that only analyzes code

---

### **2. General-Purpose Agents** 🌍
- **What**: Handles many different tasks
- **Best for**: Personal assistants, flexible automation
- **Pros**: Can handle diverse problems
- **Cons**: Less expert than specialized agents

**Example**: An assistant that can answer questions, write code, AND schedule meetings

---

### **3. Reactive Agents** ⚡
- **What**: Responds immediately to stimuli
- **Best for**: Simple, well-defined tasks
- **Pros**: Fast, simple
- **Cons**: Can't handle complex scenarios

**Example**: An agent that immediately responds to customer support emails with canned responses

---

### **4. Deliberative Agents** 🧠
- **What**: Thinks first, plans sequences of actions
- **Best for**: Complex, multi-step problems
- **Pros**: Handles tricky situations
- **Cons**: Slower than reactive agents

**Example**: An agent planning a research project (find papers → read them → synthesize findings → write report)

> **Note**: These patterns describe agent behavior, not deployment. In practice, you deploy agents using **Foundry agent types** (Prompt Agent, Voice Prompt Agent, or Hosted Agent). See [Module 1.3: Agent Architecture](./03-agent-architecture.md) for deployment details.

---

## Building Your First Agent

Here's what you need:

```
✓ Reasoning Engine (LLM)
  └─ The model that decides what to do

✓ At Least One Tool
  └─ Something the agent can use (API, function, etc.)

✓ Perception System
  └─ How it understands the current state

✓ Evaluation Method
  └─ How it knows if progress is being made

✓ Memory System
  └─ How it remembers what it tried
```

### Minimal Agent Loop (using Microsoft Agent Framework)

```python
import asyncio
from azure.identity import DefaultAzureCredential
from agent_framework import Agent, Tool
from agent_framework.openai import AzureOpenAIChatClient

# Step 0: Define a local tool that the agent can use
def calculate_sum(a: int, b: int) -> int:
    """Add two numbers together."""
    return a + b

def get_weather(location: str) -> str:
    """Get current weather for a location."""
    return f"The weather in {location} is sunny and 72°F"

async def main() -> None:
    # Step 1: Create an Azure OpenAI client
    # AzureOpenAIChatClient = Connects to Azure resources for the LLM
    client = AzureOpenAIChatClient(
        endpoint="https://your-deployment.openai.azure.com/",
        model="gpt-4",
        credential=DefaultAzureCredential(),
    )
    
    # Step 2: Create tools for the agent
    # Tools = Capabilities the agent can use to interact with the world
    tools = [
        Tool(
            name="calculate_sum",
            description="Add two numbers together",
            func=calculate_sum,
        ),
        Tool(
            name="get_weather",
            description="Get current weather for a location",
            func=get_weather,
        ),
    ]
    
    # Step 3: Create an agent with the client and tools
    # Agent = The AI that reasons and decides what to do
    agent = Agent(
        client=client,
        tools=tools,
        instructions="You are a helpful AI assistant. Perceive the problem, reason about it, and suggest actions. Use available tools when needed.",
    )
    
    # Step 4: Run the agent
    # The agent automatically handles the perception-reasoning-action loop
    response = await agent.run("What is 5 + 3? Also, what's the weather in New York?")
    
    # Step 5: Access the agent's response
    # agent.run() returns the agent's output after using tools
    print(f"Agent response: {response}")

if __name__ == "__main__":
    asyncio.run(main())
```

**How this implements the agent loop**:
1. 🧠 **Perception**: Initial message/state from user ("What is 5 + 3?...")
2. 🤔 **Reasoning**: Agent uses LLM to decide which tools to use
3. ⚡ **Action**: Agent calls `calculate_sum()` and `get_weather()` tools
4. 📚 **Learning**: Agent stores all conversation history and tool results
5. 📤 **Response**: Agent synthesizes results and responds to user

**Key Additions**:
- **Tools** (Step 0): The agent's "hands" to interact with the world
- **Tool Registration** (Step 3): Telling the agent what tools are available
- **Autonomous Tool Use** (Step 4): The agent decides which tools to use

---

## Common Challenges (And Why They Matter)

### 🚫 **Hallucinations** – Confident Lies
**Problem**: LLMs confidently generate false information.

**Example**: Agent tells you "Java is a coffee" when asked "What is Java?" with total confidence.

**Solution**: Ground agents in real data. Verify before acting.

---

### 🚫 **Task Decomposition** – Can't Break Down Problems
**Problem**: Complex goals are hard to break into steps.

**Example**: "Build me a website" is too vague. The agent gets stuck.

**Solution**: Give agents clearer sub-goals. Use structured prompts.

---

### 🚫 **Tool Reliability** – Tools Break
**Problem**: APIs fail, services go down, results are unexpected.

**Example**: Agent calls weather API, gets 500 error, doesn't know what to do.

**Solution**: Build robust error handling and retry logic.

---

### 🚫 **Safety & Control** – Things Go Wrong
**Problem**: Autonomous systems can cause unintended harm.

**Example**: Agent deletes the wrong files, sends wrong email, breaks production.

**Solution**: Human oversight, guardrails, permission checks.

---

## Quick Reference Table

| Concept | Key Idea |
|---|---|
| **Perception** | How agent understands current state |
| **Reasoning** | Using an LLM to decide next action |
| **Action** | Executing with available tools |
| **Feedback** | Checking if progress was made |
| **Memory** | Learning from past interactions |
| **Loop** | Repeat: Perceive → Reason → Act → Learn |
| **Foundry Types** | Prompt Agent, Voice Prompt Agent, Hosted Agent |

---

## 🎯 Key Takeaways

✅ **Agents think, then act** – Unlike software, they reason about problems

✅ **5 core components** – Perception, Memory, Reasoning, Action, Evaluation

✅ **Conceptual patterns** – Task-focused, General, Reactive, Deliberative (for interviews and design)

✅ **Foundry deployment types** – Prompt Agent, Voice Prompt Agent, Hosted Agent (for production)

✅ **Loop-based** – Continuous: Perceive → Reason → Act → Learn

✅ **Real challenges** – Hallucinations, task decomposition, reliability, safety

✅ **Tremendous potential** – Can solve complex problems with minimal human intervention

---

**Next**: Learn about the [ReAct Loop](./02-react-loop.md) – the core pattern agents use to make decisions.
