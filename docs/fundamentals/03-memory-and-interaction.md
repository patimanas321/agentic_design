# Chapter 3: Memory & Interaction

## Complete Agent Architecture

### Four Primary Elements

```
INPUT INTERFACE (Perception)
        ↓
REASONING CORE (Model - interprets, plans, decides)
        ↓
TOOLS & ACTIONS (APIs, databases, physical actions)
        ↓
MEMORY & CONTEXT (Stores/retrieves information)
        ↓ (loops back)
```

---

## Environmental Sensing (Perception)

**What is Perception?** Ability to sense environment through various input types

### Why Perception Matters
- **Context awareness:** Understand the situation (user history, document content, device state)
- **Multimodal interaction:** Process different input types (text, images, audio, sensor data)
- **Dynamic reactivity:** Monitor environment and respond proactively

### Perception Examples
- Virtual assistant: speech-to-text + calendar reading
- Customer support: OCR to extract text from screenshots
- Factory monitoring: real-time sensor readings
- Document agent: reads PDFs/spreadsheets

### Where Perception Happens
**At the START of the agent loop**

Converts raw inputs into meaningful signals:
- Speech to text (STT)
- Optical character recognition (OCR)
- JSON parsing
- Intent recognition

---

## Memory Systems

**Why Memory Matters**
✅ Stay coherent in multi-turn conversations
✅ Avoid repeating questions/actions
✅ Make decisions based on what was learned
✅ Maintain progress toward goals

### Type 1: SHORT-TERM MEMORY

| Aspect | Detail |
|--------|--------|
| **Scope** | Single session/interaction |
| **Duration** | Fleeting (session-based) |
| **Storage** | In-memory context windows, lightweight buffers |
| **Use** | Remember recent messages, track follow-ups |
| **Example** | "You asked X two messages ago" |

### Type 2: LONG-TERM MEMORY

| Aspect | Detail |
|--------|--------|
| **Scope** | Persists across sessions |
| **Duration** | Permanent |
| **Storage** | Databases (requires explicit retrieval) |
| **Stores** | User preferences, past decisions, historical interactions, completed tasks |
| **Example** | "User prefers meetings at 2 PM" |

### Type 3: EXTERNAL/KNOWLEDGE MEMORY

| Aspect | Detail |
|--------|--------|
| **Scope** | Looks up info from external sources |
| **Tools** | Vector databases, knowledge bases, APIs |
| **Power** | Semantic search (doesn't need exact keyword matches) |
| **Implementation** | Retrieval-Augmented Generation (RAG) |
| **Example** | "Find similar past support tickets about this issue" |

**Key Insight:** Agent doesn't load entire knowledge base—only retrieves relevant snippets via vector database semantic search.

---

## Memory Across the Agent Loop

```
BEFORE REASONING 
   ↓ Retrieve relevant memories/external facts
   
DURING DECISION-MAKING 
   ↓ Use memory as part of context window
   
AFTER ACTION 
   ↓ Store new information (user input, API results)
   
BECOMES FUTURE MEMORY
```

---

## The Complete Agent Loop (5-Step Cycle)

| Step | Action | Purpose |
|------|--------|---------|
| **1. Perceive** | Observe environment, receive input, process into understandable form | Gather raw data |
| **2. Recall** | Pull relevant memories/background knowledge | Build context |
| **3. Reason & Plan** | Decide what to do, interpret intent, choose tools | Strategic thinking |
| **4. Act** | Execute APIs, send messages, update files, physical actions | Take action |
| **5. Store & Learn** | Save new info, update memory for future tasks | Enable continuity |

**Key:** Loop repeats, making system coherent, adaptive, goal-driven

### Real-World Example

**Task:** "Book me a flight to Tokyo tomorrow morning under $500"

1. **Perceive:** User input (text query)
2. **Recall:** User preferences from memory ("Prefers window seats", "Willing to have layovers")
3. **Reason & Plan:** "Need to search flights, filter by price, check preferences"
4. **Act:** Call flight APIs, filter results, book flight
5. **Store & Learn:** Save booking details, update travel history

---

## Vector Databases & RAG

**Vector Database:** Stores information as numerical embeddings for semantic similarity search

**Retrieval-Augmented Generation (RAG):** System retrieves relevant external data before generating response

### Why This Matters
- Enables semantic search without exact keyword matches
- Scales to massive knowledge bases without loading all into memory
- Grounds agent responses in verified external data
- Improves reliability and reduces hallucinations

**Example:** Customer service agent searches for "complaints about bugs" (semantic meaning), not exact phrase matches.

---

## Quick Interview Points

✅ **"Agent architecture has 4 elements: Input Interface (perception), Reasoning Core (model), Tools & Actions, Memory. These form a continuous loop."**

✅ **"Perception converts raw multimodal inputs (speech, images, text, sensor data) into signals the agent can reason about."**

✅ **"Three memory types: Short-term (session context), Long-term (user preferences, decisions in databases), External (vector DB semantic search)."**

✅ **"Vector databases enable efficient retrieval without exact keyword matches—critical for RAG in production agents."**

✅ **"Agent loop is perceive → recall → reason → act → store, repeating continuously to enable coherence, adaptation, goal-driven behavior."**
