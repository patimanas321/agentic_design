# Module 1.3: Agent Architecture

## 🏗️ Core Components

| Component | Purpose |
|---|---|
| **Input** | Where tasks enter (API, chat, scheduled job) |
| **Perception** | Preprocess input (clean text, parse docs) |
| **Memory** | Working, episodic, semantic, procedural |
| **Reasoning** | LLM decides next action |
| **Tools** | Agent's available actions |
| **Execution** | Handle auth, errors, timeouts |
| **Output** | Deliver results |

---

## 💾 Memory

Foundry provides **three automated types**:

| Type | Purpose |
|---|---|
| **Chat Summary** | Conversation history |
| **User Profile** | Preferences, attributes |
| **Procedural** | Learned patterns |

👉 **See [Module 1.6: Memory Management](./06-memory-management.md)** for details

---

## 🛠️ Tool Design

Good tools are:
- **Clear**: Obvious what they do
- **Reliable**: Fail gracefully with informative errors
- **Composable**: Work together naturally
- **Safe**: Access controlled

👉 **See [Module 1.7: Tools](./07-TOOLS.md)** for details

---

## 📝 Prompt Engineering

Prompts shape agent behavior: tool selection, error recovery, decision-making.

👉 **See [Module 1.10: Prompt Engineering for Agents](./10-PROMPT-ENGINEERING.md)** for details

---

## 🏗️ Azure AI Foundry: Three Agent Types

### 1. Prompt Agent (Declarative)

Configuration-based. Define model + instructions + tools.

**Best for**: Customer support, document review, simple Q&A

**Deployment**: Minutes | **Code**: No

---

### 2. Voice Prompt Agent (Declarative + Audio)

Prompt agents optimized for real-time voice conversations.

**Best for**: Phone support, voice assistants, real-time interaction

**Deployment**: Minutes | **Code**: No

---

### 3. Hosted Agent (Code-Based)

You build agent logic; Foundry runs it as managed service.

**Best for**: Complex workflows, long-running tasks, custom logic, integrations

**Deployment**: Hours/Days | **Code**: Yes

---

### Comparison

| Feature | Prompt | Voice | Hosted |
|---------|--------|-------|--------|
| **Time to deploy** | Minutes | Minutes | Hours/Days |
| **Code required** | No | No | Yes |
| **Custom logic** | Prompt-based | Prompt-based | Full control |
| **Real-time voice** | No | Yes | Possible |
| **Long workflows** | Simple | Simple | Yes |

**Decision**: Start with Prompt Agent, migrate to Hosted Agent when you hit limitations.

---

## 🔧 Building & Deploying Agents

Build with `Agent` class. Deploy to Foundry as Hosted Agent.

```python
from agent_framework import Agent

agent = Agent(
    client=your_model_client,
    model="gpt-4",
    instructions="You are a support agent...",
    tools=[search_docs, query_database],
)

session = agent.create_session()
response = await agent.run("user message", session=session)
```

**Foundry handles**: Versioning, observability, monitoring, tool management, scaling

---

## 🧵 Sessions

Agents use sessions to maintain state across multiple turns:

```python
session = agent.create_session()

# Turn 1
response = await agent.run("Plan a trip", session=session)

# Turn 2 (remembers context from turn 1)
response = await agent.run("Book flights", session=session)

# Turn 3 (full history available)
response = await agent.run("Confirm booking", session=session)
```

---

## 🎯 Key Takeaways

✅ **Components**: Input, Perception, Memory, Reasoning, Tools, Execution, Output

✅ **Memory is essential**: Track conversations, user preferences, learned patterns

✅ **Tool design matters**: Clear, reliable, composable, safe

✅ **Start simple**: Prompt Agent covers most cases; use Hosted Agent for complex logic

---

**Next**: Learn about [Orchestration Patterns](./04-orchestration-patterns.md) — how to coordinate multiple agents and complex workflows.
