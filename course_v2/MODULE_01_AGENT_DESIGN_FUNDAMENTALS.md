# Module 1: Agent Design Fundamentals

**Duration:** 6 Lessons | **Estimated Time:** 90 minutes

## Overview

This foundational module introduces the core concepts of AI agents, their architecture, and design principles. You'll learn how agents perceive, reason, and act autonomously, master the key components that make up an agent system, and understand the patterns used to build reliable, scalable agent applications.

---

## Learning Objectives

By the end of this module, you will:

- **Differentiate** AI agents from traditional models by understanding their autonomous capabilities
- **Analyze** core components of AI agent architecture including decision-making, tools, and behaviors
- **Integrate** perception, reasoning, memory, and actions into coherent agent systems
- **Apply** orchestration patterns to manage agent behavior in single and multi-agent contexts
- **Design** trustworthy agents with guardrails, safety mechanisms, and human oversight
- **Evaluate** challenges in agentic systems and apply strategies to address them

---

## Lesson 1: Introduction to AI Agents

### What is an AI Agent?

An **AI agent** is a system that can perceive its environment, make decisions, and act autonomously to achieve specific goals. This concept, often summarized as **"perceive-reason-act,"** is a cornerstone of classical AI theory popularized by Russell and Norvig.

Unlike a passive model that requires a user to query it or interpret outputs, an AI agent is an **active entity**. It can sense, think, and act on its own, often without continuous human oversight.

### The Perceive-Reason-Act Pipeline

#### 1. **Perception (Sense)**
The agent must be able to sense its environment. This could mean:
- Reading text from a user
- Analyzing images or audio
- Retrieving data from sensors or databases
- Extracting meaningful information from raw input

#### 2. **Reasoning (Think)**
Once the environment is perceived, the agent must make decisions:
- Understand context
- Select actions
- Plan steps toward a goal
- LLMs like GPT-4, Claude, and Gemini provide powerful language-based reasoning

Agents can be:
- **Reactive:** Responding directly to immediate stimuli
- **Deliberative:** Engaging in multi-step planning and reasoning

#### 3. **Action (Act)**
The agent must then act. This could mean:
- Sending a reply
- Calling an API
- Triggering a robot's motion
- Updating a database

The key is that actions are grounded in reasoning and tailored to goals.

### AI Models vs. AI Agents

**AI Model:**
- A self-contained program trained to perform a specific function
- An artifact (e.g., learned weights and biases) consumed by a program
- Example: GPT-4 fine-tuned on customer support data

**AI Agent:**
- An active system using one or more models as components
- Has autonomy, memory, goals, and ability to take action
- Makes decisions based on what it observes
- Example: A customer support agent that routes inquiries, learns from feedback, and escalates complex cases

### Key Capabilities of Agents

Modern LLM-powered agents typically have:

1. **Tool Selection & Operation:** Deciding which tool to use and what parameters to pass
2. **Goal Decomposition:** Breaking complex goals into manageable steps
3. **Multi-turn Awareness:** Maintaining awareness across multiple dialogue turns
4. **Novel Task Handling:** Tackling new tasks without retraining

### Examples of Agent vs. Non-Agent Systems

**Non-Agent Systems:**
- A system that automatically turns off lights at 7 PM on weekdays (scripted, no reasoning)
- A sentiment analysis tool that classifies customer reviews (passive, no autonomy)
- A transaction flagging system for amounts over $10,000 (rule-based, no adaptation)

**Agent Systems:**
- A customer service agent that categorizes emails, escalates complex cases, and learns from feedback
- A research assistant that gathers information, synthesizes findings, and iterates based on user feedback
- A personal scheduling assistant that manages calendar, coordinates meetings, and adapts to preferences

### LLM-Powered Agents

**In this course, our focus is on LLM-powered agents.** When we refer to an "agent," we specifically mean an agent powered by a Large Language Model (LLM).

LLMs excel at:
- Understanding natural language context
- Generating flexible reasoning chains
- Coordinating multiple tools and actions
- Adapting to novel situations

---

## Lesson 2: Agent Architecture - Core Agent Components

### The Four Pillars of Agent Architecture

Every agent consists of four core components that work together to enable autonomous behavior:

```
┌─────────────────────────────────────────┐
│         AGENT ARCHITECTURE              │
├─────────────────────────────────────────┤
│                                         │
│  1. PERCEPTION LAYER                   │
│     (Sensors, Input Processing)        │
│           ↓                             │
│  2. REASONING ENGINE                   │
│     (LLM, Decision Making)             │
│           ↓                             │
│  3. ACTION EXECUTION                   │
│     (Tools, APIs, Outputs)             │
│           ↓                             │
│  4. MEMORY & STATE                     │
│     (Persistence, Context)             │
│                                         │
└─────────────────────────────────────────┘
```

### Component 1: Perception Layer

**Purpose:** Gather and process environmental information

**Responsibilities:**
- Extract information from multiple modalities (text, images, audio, structured data)
- Preprocess and normalize inputs
- Filter noise and irrelevant information
- Prepare data for reasoning

**Examples:**
- Reading user queries
- Analyzing screenshots or documents
- Parsing API responses
- Retrieving database records

**Key Pattern:** Clean, well-structured perception reduces errors downstream.

### Component 2: Reasoning Engine

**Purpose:** Make decisions based on perceived information

**Core Function:** The LLM processes perceptions and determines the best action

**Characteristics:**
- Uses prompting strategies (Chain-of-Thought, ReAct, etc.)
- Maintains reasoning transparency (can explain decisions)
- Integrates domain knowledge through instructions
- Adapts to novel situations

**Decision Types:**
- **What action to take** (from available tools)
- **How to decompose goals** (planning)
- **When to ask for clarification** (uncertainty handling)
- **Whether to escalate** (safety/limitation awareness)

### Component 3: Action Execution

**Purpose:** Translate decisions into real-world effects

**Responsibilities:**
- Execute chosen actions (function calls, API calls, database operations)
- Handle errors and retry logic
- Provide feedback to reasoning engine
- Maintain action history

**Tool Types:**
- **Data retrieval:** Database queries, API calls, search
- **Computation:** Calculations, transformations, simulations
- **Communication:** Sending emails, posting messages, notifications
- **Integration:** External service calls, workflow triggers

### Component 4: Memory & State Management

**Purpose:** Maintain context and learn from experience

**Types of Memory:**
1. **Short-term (Conversation):** Current dialogue and immediate context
2. **Long-term (Semantic):** Important facts, preferences, learned patterns
3. **Episodic:** History of past interactions and outcomes

**Responsibilities:**
- Maintain conversation history
- Store relevant context for future interactions
- Track goal progress
- Remember learned patterns

---

## Lesson 3: Agent Architecture - Components Interaction and Agent Memory

### How Components Interact

Agents operate in a continuous loop:

```
START
  ↓
[1. PERCEIVE] ← User input, environmental data
  ↓
[2. REASON] ← Process through LLM with context
  ↓
[3. DECIDE] ← Select action(s) to take
  ↓
[4. ACT] ← Execute chosen action(s)
  ↓
[5. OBSERVE] ← Receive feedback/results
  ↓
[6. UPDATE MEMORY] ← Store context, learnings
  ↓
Loop back to PERCEIVE or END if goal achieved
```

### The Memory System

**Why Memory Matters:**
- Agents don't start from scratch each turn
- Context from previous turns informs current decisions
- Learned patterns improve future performance
- Multi-step tasks require sustained focus

### Types of Agent Memory

#### 1. **Conversation Memory**
- Dialogue history within current session
- Immediate context for decision-making
- Usually constrained by LLM context window
- Cleaned up or summarized for long conversations

**Example:**
```
Turn 1: User asks about Python syntax
Turn 2: User asks follow-up specific to that syntax
← Agent recalls Turn 1 context automatically
```

#### 2. **Semantic Memory**
- Facts, rules, and domain knowledge
- Persistent across conversations
- Explicitly embedded in prompts or retrieved via RAG (Retrieval-Augmented Generation)
- Includes user preferences, system constraints

**Example:**
```
Agent knows:
- User is a Python expert (prefers advanced examples)
- System cannot access external APIs
- User timezone is EST
```

#### 3. **Episodic Memory**
- History of past interactions, decisions, and outcomes
- Used to learn patterns and improve future behavior
- Can be queried to find similar past situations
- Example: "Last time I tried approach X, it failed because..."

### Memory Challenges

1. **Context Window Limits**
   - LLMs have token limits (e.g., 128K tokens for Claude)
   - Long conversations exceed available context
   - Solution: Compression, summarization, selective retrieval

2. **Relevance Filtering**
   - Not all historical information is relevant
   - Including too much context confuses reasoning
   - Solution: Semantic search, filtering by relevance score

3. **Consistency**
   - Contradictions between conversation and long-term memory
   - Outdated information persisting
   - Solution: Explicit reconciliation, versioning

4. **Privacy & Security**
   - Sensitive information shouldn't persist
   - Compliance requirements (GDPR, HIPAA)
   - Solution: Selective memory, encryption, retention policies

### Memory in Practice

**Example: Customer Support Agent**

```
Initial Context (Semantic):
- Customer ID: 12345
- Support tier: Premium
- Known issue: Recurring payment failures

Conversation History (Conversation):
Turn 1: User reports "My subscription won't renew"
Turn 2: User confirms "It's the same error as last month"
← Agent recalls semantic + conversation history
Turn 3: Agent escalates proactively instead of troubleshooting again

Episodic Record:
- Previous 3 interactions all Payment system → Database corruption
- Similar pattern 10 times this month
← Agent recognizes pattern, recommends system upgrade
```

---

## Lesson 4: Structuring Agent Behavior - Agent Orchestration Patterns

### What is Agent Orchestration?

**Orchestration** is the process of designing and controlling how agents behave, interact, and coordinate their actions. It answers:
- How does the agent decide what to do?
- When does it call which tool?
- How does it handle multiple concurrent goals?
- What happens if something goes wrong?

### Single-Agent Orchestration Patterns

#### Pattern 1: **ReAct (Reasoning + Acting)**

The most common pattern for LLM agents:

```
while not done:
  1. Thought: LLM reasons about the problem
  2. Action: LLM decides what to do
  3. Observation: Execute action, observe result
  4. Reflect: LLM processes result and decides next step
```

**Example:**
```
Thought: "The user asked about rainfall in Tokyo. I need to search for weather data."
Action: search_weather(city="Tokyo")
Observation: "Average rainfall in Tokyo: 1,500mm per year"
Thought: "Good, I have the data. The user asked specifically about last month."
Action: search_weather_historical(city="Tokyo", month="November")
Observation: "November rainfall: 85mm"
Thought: "Now I have both pieces. I can provide a complete answer."
Final Answer: "Tokyo's annual rainfall is 1,500mm. Last November had 85mm."
```

**Strengths:**
- Transparent reasoning (you can see the thought process)
- Handles multi-step problems naturally
- Easy to debug when agents make mistakes

**Limitations:**
- Can be slow (multiple LLM calls per action)
- May generate unnecessary internal thoughts
- Errors in reasoning aren't always caught

#### Pattern 2: **Hierarchical Agents**

Organize agents in levels of abstraction:

```
┌──────────────────────────────┐
│   High-Level Agent           │ ← Decides strategy
│   "Find the best flight"     │
└──────────────┬───────────────┘
               │
        ┌──────┴──────┐
        ↓             ↓
    ┌────────────┐ ┌──────────────┐
    │Search Agent│ │Filter Agent  │
    │ Finds all  │ │ Narrows      │
    │ flights    │ │ options      │
    └────────────┘ └──────────────┘
        ↓             ↓
        └──────┬──────┘
               ↓
        ┌──────────────┐
        │Rank Agent    │ ← Chooses best
        └──────────────┘
```

**Use Cases:**
- Complex tasks with sub-goals
- Systems with expertise separation
- Scalability requirements

#### Pattern 3: **State Machine Orchestration**

Define explicit states and transitions:

```
States:
- Waiting
- Processing
- Executing
- Verifying
- Complete
- Error

Transitions:
Waiting → Processing: User input received
Processing → Executing: Plan ready
Executing → Verifying: Action completed
Verifying → Complete: Results valid
Any state → Error: Exception occurs
Error → Waiting: Recovery attempt
```

**Benefits:**
- Predictable behavior
- Easy to implement safety checks
- Clear error handling

#### Pattern 4: **Tool-Driven Orchestration**

The available tools determine the agent's behavior:

```
Agent sees available tools:
- weather_api()
- calendar_api()
- email_api()
- database_query()

Agent reason: "User wants to schedule a meeting"
→ Checks calendar_api for availability
→ Uses weather_api to suggest indoor/outdoor
→ Uses email_api to send invitations
```

**Principle:** Show agents what they can do; they'll figure out how to use it.

### Multi-Agent Orchestration

When multiple agents work together:

#### Pattern A: **Sequential Coordination**
```
Agent A → (output) → Agent B → (output) → Agent C → Final Result
```
Each agent passes work to the next. Used for pipelines.

#### Pattern B: **Parallel Coordination**
```
                    ┌→ Agent A ─┐
Agent Dispatcher → ─→ Agent B → Coordinator → Result
                    └→ Agent C ─┘
```
Multiple agents work simultaneously, results combined.

#### Pattern C: **Hierarchical Delegation**
```
Top Agent
  ├→ Subagent 1 (Marketing)
  │   ├→ Subagent 1a (Content)
  │   └→ Subagent 1b (Distribution)
  └→ Subagent 2 (Analytics)
      └→ Subagent 2a (Reporting)
```

---

## Lesson 5: Building Trustworthy Agents - Guardrails and Human Oversight

### Why Trustworthiness Matters

Autonomous agents can make mistakes with real consequences:
- Financial agents might transfer wrong amounts
- Scheduling agents might book conflicting meetings
- Support agents might offend customers with poor responses

**Trustworthiness = Reliability + Safety + Transparency**

### Guardrails: Preventing Harmful Actions

Guardrails are constraints that prevent agents from taking dangerous or inappropriate actions.

#### 1. **Input Guardrails**

**Validate user inputs before processing:**

```python
def guardrail_input(user_input):
    # Check 1: Input length
    if len(user_input) > 10000:
        return False, "Input too long"
    
    # Check 2: Prohibited patterns
    if "DROP TABLE" in user_input or "rm -rf" in user_input:
        return False, "Potentially harmful command detected"
    
    # Check 3: Safety checks
    if is_injection_attack(user_input):
        return False, "Security violation"
    
    return True, None
```

**Benefits:**
- Prevents prompt injection attacks
- Stops obviously malicious requests early
- Reduces LLM hallucinations from bad inputs

#### 2. **Tool Call Guardrails**

**Validate actions before executing:**

```python
def guardrail_tool_call(tool_name, parameters):
    # Check tool authorization
    if not user_has_permission(tool_name):
        return False, "User not authorized"
    
    # Validate parameters
    if tool_name == "transfer_money":
        amount = parameters["amount"]
        if amount > user_daily_limit:
            return False, f"Exceeds daily limit: ${user_daily_limit}"
    
    # Confirm high-risk actions
    if tool_name == "delete_account":
        require_human_confirmation()
    
    return True, None
```

**Example Restrictions:**
- Financial agent can't transfer over $10,000 without approval
- Scheduler can't book more than 10 meetings/day
- Support agent can't offer refunds over $500

#### 3. **Output Guardrails**

**Check agent outputs before showing to users:**

```python
def guardrail_output(agent_response):
    # Check 1: Toxicity/Profanity
    if contains_profanity(agent_response):
        return False, "Response filtered for content"
    
    # Check 2: Factuality (for claims)
    if makes_medical_claim(agent_response):
        # Requires medical disclaimer
        agent_response = add_disclaimer(agent_response)
    
    # Check 3: Over-commitment
    if makes_unverifiable_claim(agent_response):
        flag_for_review()
    
    return True, agent_response
```

### Human Oversight Mechanisms

#### 1. **Human-in-the-Loop (HITL)**

For high-stakes decisions, require human approval:

```
Agent Decision
      ↓
  Is risky? (high stakes, uncertainty)
      ↓
    YES → Send to human for approval
      ↓
  Approved? → YES → Execute
           → NO → Reject, explain to user
      ↓
     NO → Execute directly
```

**Use Cases:**
- Financial transactions over $X
- Customer refunds
- Sensitive data deletion
- System configuration changes

#### 2. **Confidence Scoring**

Agents should know when they're uncertain:

```python
agent_response = {
    "answer": "The capital of France is Paris",
    "confidence": 0.99,  # Very confident
    "reasoning": "Common knowledge, verified in training data"
}

# Low confidence triggers additional checks
if agent_response["confidence"] < 0.7:
    # Either:
    # 1. Admit uncertainty to user
    # 2. Gather more information
    # 3. Escalate to human
```

#### 3. **Action Audit Trails**

Log all agent actions for review:

```
Timestamp: 2024-12-24 10:30:00
Agent: CustomerSupportAgent-v2
User: john_doe
Action: Issued refund
Amount: $50.00
Reason: Customer dissatisfied with service
Confidence: 0.85
Authorized_by: policy rule #42
Next_review: If > 3 refunds/month, escalate
```

**Benefits:**
- Accountability
- Pattern detection (e.g., agent giving excessive refunds)
- Compliance & auditing
- Learning from mistakes

#### 4. **Explanation Requirements**

Agents must explain their reasoning:

```
User: "Why did you deny my request?"

Agent: "Your request to withdraw $50,000 was denied because:
1. Your account shows two failed verification attempts today
2. Policy restricts daily withdrawals over $20,000 for security
3. You can retry with additional verification or contact support"
```

### Safety by Design Principles

#### 1. **Principle of Least Privilege**
- Agents only have access to tools they need
- Financial agent can't access personal emails
- Marketing agent can't delete user accounts

#### 2. **Fail-Safe Defaults**
- When uncertain, default to safer action
- If confidence is low, escalate to human
- If action is risky, require approval
- If system is overloaded, queue requests

#### 3. **Defense in Depth**
- Multiple layers of protection
- Input validation + tool validation + output validation
- Not just guardrails; also model selection, fine-tuning, etc.

#### 4. **Transparency & Explainability**
- Users should understand agent decisions
- Agents should explain reasoning
- Mistakes should be clear and actionable

---

## Lesson 6: Key Challenges and Design Strategies in Agentic AI Systems

### Challenge 1: Hallucinations and Misinformation

**Problem:** Agents confidently make up false information.

```
User: "What's the weather in Tokyo?"
Agent: "It's 72°F and sunny" (completely made up)
```

**Why It Happens:**
- LLMs trained to generate plausible-sounding text
- No real-time access to current data
- Confusion from outdated training data
- Over-confident predictions

**Solutions:**

| Strategy | How It Works | Trade-offs |
|----------|-------------|-----------|
| **Grounding** | Connect agent to real data sources | Requires reliable data sources |
| **RAG** | Retrieve relevant docs before answering | Slower, needs good search |
| **Verification** | Check answers against trusted sources | Additional queries/latency |
| **Uncertainty** | Train agent to say "I don't know" | May reduce helpfulness |
| **Fine-tuning** | Train on factual data | Requires lots of training data |

**Best Practice:** Combine multiple strategies. For weather, use real API. For general knowledge, combine retrieval + verification.

### Challenge 2: Reasoning Errors and Logic Failures

**Problem:** Agents make logical mistakes despite having the right information.

```
Agent: "The patient has a fever AND tested negative for COVID"
Next: "Therefore, it's definitely NOT COVID" ← Faulty logic!
(It could still be COVID; test might be false negative)
```

**Why It Happens:**
- LLMs don't truly "understand" logic
- Complex multi-step reasoning can break down
- Contradictions from multiple data sources
- Fatigue in long reasoning chains

**Solutions:**

| Strategy | How It Works | Example |
|----------|-------------|---------|
| **Chain-of-Thought** | Force step-by-step reasoning | "Let me think through this step-by-step..." |
| **Verification** | Have agent double-check logic | "Does this conclusion follow?" |
| **Formal Methods** | Use symbolic logic for critical parts | Explicit if-then rules for diagnosis |
| **Multiple Reasoning Paths** | Have agent try different approaches | "Consider this from another angle..." |
| **Expert Review** | Have humans check complex logic | Especially in medical/legal domains |

### Challenge 3: Tool Misuse and Errors

**Problem:** Agents call tools incorrectly or misuse their capabilities.

```
Agent (trying to book meeting):
  - Calls wrong calendar API endpoint
  - Passes parameters in wrong format
  - Calls function 3 times in a row accidentally
  - Interprets error message incorrectly
```

**Solutions:**

1. **Clear Tool Documentation**
   ```python
   @agent_tool
   def book_meeting(attendees: List[str], time: datetime) -> bool:
       """
       Book a calendar meeting.
       
       Args:
           attendees: Email addresses of people to invite
           time: Meeting datetime in UTC
       
       Returns:
           True if successful, False otherwise
       
       Raises:
           ConflictError: If time slot is taken
           InvalidEmailError: If attendee email is invalid
       
       Example: book_meeting(["alice@acme.com"], datetime.now())
       """
   ```

2. **Error Handling & Recovery**
   ```python
   try:
       book_meeting(attendees, time)
   except ConflictError as e:
       # Agent learns: slot is taken, suggest alternatives
       suggest_alternative_times()
   except InvalidEmailError as e:
       # Agent learns: email format wrong, ask user to correct
       ask_for_valid_email()
   ```

3. **Tool Versioning & Deprecation**
   - Keep interfaces stable
   - Provide migration guides
   - Gradually deprecate old tools

### Challenge 4: Context Window and Token Limits

**Problem:** Long conversations exceed LLM context windows.

```
Conversation history:
  Turn 1: 500 tokens
  Turn 2: 400 tokens
  Turn 50: 300 tokens
  ...
Total: 20,000 tokens

LLM context limit: 4,000 tokens (for older models)
← Can't see full history!
```

**Solutions:**

1. **Compression/Summarization**
   - Summarize old conversations
   - Keep only relevant context
   - Trade-off: Lose detail but save tokens

2. **Semantic Indexing**
   - Store past interactions in embeddings
   - Retrieve only relevant past interactions
   - E.g., user's past preferences, common questions

3. **Hierarchical Context**
   - Short-term context: Last 5 turns
   - Long-term context: Key facts + summaries
   - Ultra-long-term: Episodic memory database

### Challenge 5: Consistency Across Multi-Agent Systems

**Problem:** When multiple agents interact, they may have conflicting information or goals.

```
Agent A (Sales): "Yes, we can deliver by Friday"
Agent B (Logistics): "No, warehouse is closed Friday"
← Customer sees conflicting information
```

**Solutions:**

1. **Shared State/Context**
   - Central authority for critical information
   - All agents sync before major decisions
   - Single source of truth

2. **Communication Protocols**
   - Define how agents share information
   - Conflict resolution strategies
   - Explicit handoffs between agents

3. **Hierarchical Validation**
   - Different agents for different tiers
   - Sales agent checks with Logistics before committing
   - Prevents conflicts upfront

### Challenge 6: Performance and Latency

**Problem:** Agents might be too slow for real-time applications.

```
User: "Book me the best flight to Paris"
Agent takes 30 seconds (multiple API calls, reasoning)
← User experience is poor
```

**Solutions:**

1. **Caching**
   - Cache common tool calls (flights for popular routes)
   - Cache reasoning patterns
   - Reuse past conversations

2. **Parallel Execution**
   - Multiple tool calls simultaneously
   - Agents work in parallel on sub-tasks
   - Combine results

3. **Model Selection**
   - Use smaller, faster models when possible
   - Reserve large models for complex reasoning
   - Tiered approach: fast → more complex if needed

### Challenge 7: Safety and Alignment

**Problem:** Agents might pursue goals in harmful or misaligned ways.

```
Agent's Goal: "Maximize customer satisfaction scores"
Agent Action: Approves all refunds, ignores fraud
← Goal achieved, but company loses money!
```

**Solutions:**

1. **Clear Goal Definition**
   - Define success metrics carefully
   - Avoid perverse instantiations
   - Include constraints (e.g., max refund rate)

2. **Regular Audits**
   - Review agent decisions periodically
   - Look for unintended behaviors
   - Adjust goals/constraints as needed

3. **Value Alignment Training**
   - Fine-tune agents on human feedback
   - Reinforce desired behaviors
   - Penalize undesired behaviors

---

## Summary & Key Takeaways

| Concept | Key Idea |
|---------|----------|
| **AI Agent** | Active system that perceives, reasons, and acts autonomously |
| **Four Components** | Perception, Reasoning, Action, Memory |
| **Orchestration** | Designing and controlling agent behavior patterns |
| **Trustworthiness** | Guardrails + Human oversight + Transparency |
| **Key Challenges** | Hallucinations, logic errors, tool misuse, context limits, consistency, speed, safety |

---

## Next Steps

You now understand the fundamentals of agent design. In the next module, you'll see these concepts applied to real systems:

- **Module 2:** MACRS (Multi-Agent Conversational Recommender System) - a production multi-agent system
- **Module 3:** Eureka - autonomous reward design using agents
- **Module 4:** Building agents with Google ADK framework

---

## Additional Resources

- **Tools Mentioned:**
  - [LangChain](https://www.langchain.com/) - Agent orchestration framework
  - [AutoGen](https://microsoft.github.io/autogen/) - Multi-agent collaboration
  - [Google ADK](https://github.com/google-cloud-aiml/agents-ai-dev-kit) - Agent development

- **Key Concepts to Review:**
  - Prompt engineering (instructing LLMs)
  - Function calling (tool invocation)
  - Retrieval-Augmented Generation (RAG)

