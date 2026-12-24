# Chapter 2: Core Components

## Three Core Components

```
THE MODEL (The Brain - Reasoning)
THE TOOLS (The Actions - External Systems)
THE INSTRUCTIONS (The Guide - Behavior)
```

---

## Component 1: The Model (Brain)

**Role:** Center of decision-making, interprets input, reasons through decisions

### Why LLMs?
- **Flexible:** Understand wide variety of tasks in natural language
- **Compositional:** Break complex tasks into subtasks
- **Adaptable:** Generalize to new domains without retraining

### Model Selection Factors

| Factor | Consideration | Example |
|--------|---|---|
| **Task Complexity** | Simple → small model; Complex → large model | Mistral/Gemma for extraction; GPT-6/Claude for planning |
| **Latency** | Interactive apps need fast responses | Live chat vs batch processing |
| **Cost** | High-volume agents need efficient models | Use small for routine, large for complex |
| **Context Length** | Long conversations/documents need extended windows | Claude 3 Sonnet, Gemini 1.5 for large docs |

**Strategy:** Choose model that fits task, responds efficiently, works reliably—not always the largest.

---

## Component 2: The Tools (Actions)

**Role:** Enable agent to interact with external systems, gather live data, make changes

**Power:** Turn text simulations into real-world actions

### Types of Tools
- **APIs:** Weather, emails, calendar events
- **Web Search:** Retrieve latest information
- **Code Execution:** Run logic, calculations
- **Databases:** Structured data storage/lookup
- **Device Interfaces:** Physical robotics, IoT controls

### Example Flow: "Check tomorrow's weather and message me if rainy"
1. Call weather API (fetch data)
2. Parse forecast (reasoning)
3. Use messaging API (send alert)

**Without tools:** Only text simulation
**With tools:** Complete real-world action

---

## Component 3: The Instructions (Guide)

**Role:** Shaping behavior, defining goals, setting boundaries

**Nature:** NOT a runtime component, but directives/context provided to model

### Forms of Instructions
- Natural language prompts defining the task
- System messages (role, personality, goals)
- Examples demonstrating scenario handling
- Constraints (ethical boundaries, format rules)
- Task definitions ("summarize", "extract", "use tool if X")

### Prompt Engineering
**Definition:** Carefully crafting instructions through natural language & system messages

**Example:**
```
"You are a helpful support assistant. Always respond politely, 
and escalate issues if the user sounds frustrated."
```
This shapes HOW agent responds to future inputs, not specific tasks.

### Benefits of Well-Crafted Instructions
✅ **Align output with expectations** - Define tone, role, priorities
✅ **Guide reasoning & tool use** - Direct step-by-step vs direct answers
✅ **Control safety & constraints** - Reduce undesired/unsafe behavior

---

## How Components Work Together

### The Agent Loop
```
1. INSTRUCTIONS Set the Stage
   ↓ (Define role, goals, boundaries)
2. MODEL Does the Thinking
   ↓ (Interpret, reason, decide)
3. TOOLS Handle the Doing
   ↓ (Fetch data, send messages, trigger processes)
4. Loop back or Complete
```

### Real-World Example: Schedule Meeting

**Task:** "Set up meeting with Sarah next week to discuss roadmap"

| Step | Components | Action |
|------|-----------|--------|
| **Perceive & Plan** | Model + Instructions | Parse instruction, formulate plan |
| **Gather Info** | Tools (Calendar API) | Query calendars for availability |
| **Execute Action** | Tools (Email API) + Model | Format invite, send email |
| **Confirm** | Tools (Calendar API) + Model | Check invite status, confirm |

---

## Why Modular Design Matters

### Benefits

✅ **Upgrade Models** - Swap LLMs as tech advances without overhauling system
✅ **Add Tools** - Extend capabilities without redesigning core agent
✅ **Adjust Instructions** - Adapt behavior for new domains/requirements
✅ **Better Testing** - Isolate issues to specific components
✅ **Fault Isolation** - Failure in one component doesn't break entire system
✅ **Extensibility** - Easy to add new functionalities
✅ **Scalability** - Handles growth and complexity

### Foundation for Advanced Patterns
- Component chaining
- Intelligent routing
- Multi-agent orchestration

---

## Advanced Technique: Reflection & Self-Critique

**Definition:** Agent evaluates its own decisions and outputs

**Power:** Makes agents more robust and adaptive

**Implementation:** Agent loops back to correct/refine plans

**Use Case:** Complex tasks requiring validation

---

## Quick Interview Points

✅ **"An agent has three core components: Model (reasoning), Tools (action), Instructions (guidance). They work together in a perceive-plan-act loop."**

✅ **"Model selection isn't about biggest—it's about right fit for task complexity, latency, cost, and context length."**

✅ **"Tools bridge the gap between text generation and real-world action through APIs, databases, and external systems."**

✅ **"Instructions (via prompt engineering) shape agent behavior without hardcoding every decision—they set role, goals, boundaries."**

✅ **"Modular design lets us upgrade models, add tools, adjust instructions independently—crucial for scalability and maintainability."**

✅ **"Reflection/self-critique is an advanced pattern where agents evaluate their own decisions, making them more robust."**
