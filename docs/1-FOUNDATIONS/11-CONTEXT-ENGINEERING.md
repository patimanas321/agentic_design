# Module 1.11: Context Engineering for Agents

> **Context engineering = deciding what information the agent sees at each step.** It's broader than prompt engineering: it covers system instructions, tools, retrieved data, memory, history, and tool outputs. Research shows: a focused 300-token context can outperform an unfocused 113K-token one.

---

## 🎯 Why It Matters

| Aspect | Prompt Engineering | Context Engineering |
|--------|-------------------|---------------------|
| **Question** | What should I tell the agent? | What should the agent see? |
| **Scope** | System message text | Entire dynamic state |
| **Includes** | Instructions, examples | Prompt + tools + memory + retrieval + history + tool outputs |
| **Timeline** | Static | Per-turn, multi-turn, session-level |

**Key research findings** (Chroma, Anthropic, Liu et al.):
- **Focused 300 tokens > unfocused 113K tokens**
- Information location matters (U-shaped attention curve)
- More context doesn't always help
- Distractors and noise hurt reasoning

---

## 🏗️ Four-Layer Context Design

### Layer 1: Stable & Cacheable (Prefix)
System prompt, tool definitions, project rules, safety constraints
```
You are a data analyst. Never export customer PII. 
Always cite sources. Tools: query_database(sql), plot(type, data)
```
**Cost**: One-time per session, ~10x cheaper via KV-cache (~200 tokens)

### Layer 2: Session State (Semi-stable)
Conversation summaries, user profile, decision log, open todos
```
SESSION: User Alice (manager), Last query: Q4 sales trends
Open: [1] Compare regions, [2] Export report
Budget: 4K tokens remaining
```
**Refresh**: Every 5-10 turns or when approaching limit (~100-150 tokens)

### Layer 3: Per-Turn Retrieval (Dynamic)
Retrieved docs (RAG), recent tool outputs, memory search results, current query
```python
relevant_docs = retrieve_top_k(user_query, k=5)
memory = search_memory(user_query, limit=3, age_weight=0.5)
recent_tools = get_last_n_outputs(n=2)
```
**Selection**: Hybrid lexical + semantic retrieval, ranked by relevance + recency (~500-1000 tokens per turn)

### Layer 4: External & Just-in-Time (References only)
File paths, database queries, memory IDs (not full content)
```
FILE: /reports/sales_q4.csv
QUERY: SELECT revenue FROM sales WHERE year = 2024
MEMORY: mem-id-12345
```
**Load**: On-demand by agent (identifiers, URLs, query names only)

---

## 🎯 Selection Strategies

**Four Core Moves** (LangChain):
1. **Write** – Save context outside window (too large/static)
2. **Select** – Pull relevant subset (query-specific)
3. **Compress** – Keep only necessary tokens (approaching limit)
4. **Isolate** – Split across agents (sensitivity/security varies)

**Selection Criteria** (in order):
1. Relevant to current task? → Use hybrid retrieval (lexical + semantic)
2. Recent? → Prioritize recent, age-weight older
3. High-signal? → Exclude noise, conflicting info, redundancy
4. Trustworthy? → Untrusted sources get labels + delimiters

**Example**:
```python
# Score = relevance × recency factor
score = relevance * exp(-age_days / half_life)
# Keep only high-signal results
filtered = [r for r in results if r['score'] > threshold]
```

**Quick Checklist**:
- [ ] Is query clear or ambiguous? (affects retrieval width)
- [ ] Tool results stale? (prune old outputs)
- [ ] Info conflicts? (keep most recent/authoritative)
- [ ] Too many tool defs? (use tool-selection RAG for 100+ tools)
- [ ] Memory overloaded? (search, don't dump)
- [ ] History too long? (summarize turns >5, keep recent 3 verbatim)

---

## 🔄 Context Ordering & Attention

**Lost in the Middle Problem**: Models attend best to start and end of context, worst in middle (U-curve).

**Optimal Order**:
```
1. SYSTEM PROMPT + RULES (stable, start, highest attention)
2. TOOL DEFINITIONS (stable)
3. SESSION STATE (summaries, profile)
4. SUPPORTING DATA (retrieved docs)
5. CURRENT TURN + TASK (end, highest attention)
```

**Example**:
```
[SYSTEM PROMPT] - who you are, tools, rules
  ↓
[USER PROFILE] - customer history, name, tier
  ↓
[CONVERSATION SUMMARY] - turns 1-2 condensed
  ↓
[RETRIEVED DOCS] - product docs matching query
  ↓
[CURRENT TURN] - User: "I still don't understand..."
  ^ HIGHEST ATTENTION
```

---

## 💾 Token Budget Management

**Budget by component**:
```python
# Example: 8K token window
budget = {
    "system_prompt": 500,       # 6%  → cached
    "tools": 300,               # 4%  → cached
    "session_summary": 400,     # 5%
    "memory_search": 1200,      # 15%
    "retrieved_docs": 3000,     # 37%
    "conversation_history": 1500,  # 19%
    "current_turn": 800,        # 10%
    "buffer": 300,              # 4%  → emergency overflow
}
```

**Measuring each component**:
```python
from tiktoken import encoding_for_model
enc = encoding_for_model("gpt-4")
tokens = len(enc.encode(text))
```

**Triggering compaction**: When context > 75% of window (e.g., 6K of 8K)
- Summarize old turns
- Clear stale tool results
- Extract key facts to memory
- Reload context

**KV-cache stability tradeoff**:
- Stable prefix: 10x cheaper, less dynamic context
- Tool-selection RAG: More context per turn, cache misses
→ Use stable prefix for core tools, tool-selection RAG for extended tools

---

## 🔄 Multi-Turn Patterns

**Turn lifecycle**:
```
Reuse cached prefix
  ↓
Append session summary (from turns 1..N-1)
  ↓
Append memory search results
  ↓
Append last 2 tool outputs
  ↓
Append current user query
  ↓
Execute → store output + observations
```

**Compacting history**:
- **Recent** (keep verbatim): Last 3 turns
- **Older** (summarize): "User asked X, assistant found Y, decision: Z"
- **Savings**: 60-80% of tokens for older turns

**Example**:
```
[Recent turns, verbatim]
Turn 13: User: "Show me Q4 numbers"
         Assistant: [Executed query] 2.3M revenue

Turn 14: User: "Compare to Q3?"
         Assistant: [Retrieved Q3] +15% growth

[Older turns, condensed]
SUMMARY (Turns 1-12):
- Analyst for North America, refined query 3x
- Requested export twice (once declined, approved)
- Key decision: Use semantic search
```

**Conflict resolution**:
```python
def update_memory(key, new_fact, timestamp):
    old_fact = memory.get(key)
    if old_fact and new_fact["confidence"] > old_fact["confidence"]:
        memory[key] = new_fact
        # Keep audit trail of what was superseded
```

---

## 🛡️ Security & Prompt Injection

**Attack Vectors**:
1. **Direct**: Malicious user input
2. **Indirect**: Hidden instructions in retrieved docs
3. **Persistent**: Poisoned memory across sessions

**All sources form one token stream** → OWASP LLM01:2026 (Prompt Injection)

**Defense Checklist**:
- [ ] Label all untrusted sources (docs, tool output)
- [ ] Use clear delimiters between sources
- [ ] Sanitize tool output (no URLs, scripts)
- [ ] Least-privilege tools (can't access sensitive systems)
- [ ] Approval gates for sensitive actions
- [ ] Validate memory writes before persisting
- [ ] Isolate high-privilege tasks (sub-agents for untrusted retrieval)
- [ ] Monitor outputs (reject leaked secrets, hidden commands)

**Example: Secure retrieval**:
```python
def add_retrieved_to_context(docs, source_name):
    formatted = []
    for doc in docs:
        formatted.append(f"""[RETRIEVED FROM {source_name}]
Source: {doc['file']}
Updated: {doc['date']}
Confidence: {doc['score']:.2%}
---
{doc['text']}
[END RETRIEVED]""")
    return "\n\n".join(formatted)
```

---

**Testing & Evaluation**

**Needle-in-haystack tests**:
```python
test = {
    "query": "What was Q3 revenue for North America?",
    "answer": "2.1M USD",
    "noise_level": "high",  # 90% irrelevant
    "position": "middle"
}
context = build_context(test["query"], noise=test["noise_level"])
result = agent.run(test["query"], context)
success = result == test["answer"]
```

**Retrieval metrics** (Anthropic research):
- Baseline embeddings: 5.7% failure rate
- With context: 3.7% (-35%)
- With BM25: 2.9% (-49%)
- With reranking: 1.9% (-67%)

**Production metrics**:
```python
metrics = {
    "tokens_per_task": 1500,      # Target: 1-3K
    "kv_cache_hit_rate": 0.80,    # Target: 70%+
    "latency_ms": 450,             # Target: <500ms
    "success_rate": 0.92,
}
```

---

## ⚠️ Common Pitfalls

| Pitfall | Fix |
|---------|-----|
| **Dumping everything** | Use selection (relevance, recency) + compression |
| **Information in middle** | Reorder: system + stable first, task last |
| **Stale tool outputs** | Prune results >3 turns old, extract key fact to memory |
| **Conflicting memories** | Update atomically, keep audit trail |
| **Overlapping tool descriptions** | Use tool-selection RAG for 100+ tools |
| **Broken KV-cache** | Keep stable prefix, only append per-turn data |
| **No fallback for overflow** | Plan compaction at 75%, test with 90% load |
| **Prompt injection via docs** | Label all untrusted sources, isolate high-privilege |
| **Over-aggressive compression** | Compress for precision first, recall second |
| **No measurement** | Measure tokens/component, success rate, latency |

---

## 🛠️ MAF + Azure AI Foundry

**Two-tier strategy**:

**Tier 1: Persistent** (Azure AI Foundry Memory Store)
- Semantic search via text-embedding-3-small
- Automatic summarization (Chat Model gpt-5.2)
- Per-user isolation via {{$userId}}
- TTL/lifecycle management

**Tier 2: Ephemeral** (Agent Context Window)
- Load relevant memories at turn start
- Append tool outputs, retrieved docs
- Discard after turn (unless saved back to Tier 1)

**Code example**:
```python
from azure.ai.foundry.agents import Agent, Tool
from azure.ai.foundry.memory import SearchableMemoryStore

memory_store = SearchableMemoryStore(
    endpoint="https://<search>.search.windows.net",
    api_key="<key>",
    index_name="agent_memory"
)

async def search_memory(query: str, user_id: str, limit: int = 5):
    """Search persistent memory + get recent context."""
    results = memory_store.search(
        query=query,
        filter=f"user_id eq '{user_id}'",
        top=limit,
        search_mode="semantic"
    )
    return [r["content"] for r in results]

async def run_agent(user_id: str, user_message: str):
    # Tier 1: Search persistent memory
    memory_results = await search_memory(user_message, user_id, limit=3)
    
    # Tier 2: Build dynamic instructions
    instructions = f"""Your context:
{user_message}

Related past interactions:
{chr(10).join(memory_results)}
"""
    
    agent = Agent(
        model="gpt-5.2",
        instructions=instructions,
        tools=[Tool(search_memory, description="Search past interactions")]
    )
    
    response = await agent.run(user_message)
    return response
```

**Best practices**:
- Use text-embedding-3-small (10x cheaper than large, 97% quality)
- Enable automatic summarization (Chat Model)
- Respect per-user isolation ({{$userId}})
- Monitor memory size (TTL prevents unbounded growth)
- Batch search requests (once per turn, not multiple)

---

## ✅ Deployment Checklist

**Layer 1: Stable Prefix**
- [ ] System prompt concise (<500 tokens)
- [ ] Tool descriptions clear
- [ ] Rules explicit, not implied
- [ ] Prefix deterministic (enables caching)

**Layer 2: Session State**
- [ ] Session summary exists (after 5+ turns, trigger rewrite)
- [ ] User profile loaded correctly
- [ ] Open items tracked
- [ ] Decisions logged (audit trail)

**Layer 3: Per-Turn Retrieval**
- [ ] Uses hybrid retrieval (lexical + semantic)
- [ ] Top-K tuned (5-10 docs usually optimal)
- [ ] Results ranked (relevance score shown)
- [ ] Stale results pruned (<3 turns old)

**Layer 4: External**
- [ ] File paths / URLs included, not full content
- [ ] Database queries ready (not executed)
- [ ] Memory IDs accessible

**Security**
- [ ] All untrusted sources labeled
- [ ] Clear delimiters between source blocks
- [ ] Tool outputs sanitized
- [ ] Agent has least-privilege access

**Performance**
- [ ] Token budget tracked per component
- [ ] KV-cache hit rate >70%
- [ ] Latency measured (<500ms target)
- [ ] Cost per query calculated

**Testing**
- [ ] Needle-in-haystack tests pass
- [ ] Retrieval recall@5 and @10 measured
- [ ] Edge cases tested (ambiguous queries, conflicts)
- [ ] Production metrics collected

---

## 🎯 Key Takeaways

✅ **Context is a systems problem** – Manage 4 layers, not just the prompt

✅ **Order matters** – Start with stable, end with task (attention U-curve)

✅ **Less is more** – Focused 300 tokens beat unfocused 113K

✅ **Selection over dumping** – Retrieve relevant subset, don't load everything

✅ **Security by default** – Label untrusted sources, isolate high-privilege

✅ **Measure everything** – Tokens, cache hits, success rate, latency

✅ **Compress before truncating** – Summarize old turns, keep links to originals

✅ **KV-cache is key** – Stable prefix is 10x cheaper

✅ **Test realistically** – Needle-in-haystack with noise and position variation

✅ **Plan for overflow** – Trigger compaction at 75%, have fallbacks

---

## 🔗 Related Modules

- [Module 1.10: Prompt Engineering for Agents](./10-PROMPT-ENGINEERING.md) — Write clear instructions
- [Module 1.6: Memory Management](./06-MEMORY.md) — Persistent context storage
- [Module 1.7: Tools & MCP Servers](./07-TOOLS.md) — Tool outputs enter context

---

**Research Sources**:
- Anthropic: Effective context engineering, Contextual Retrieval
- LangChain: Context engineering framework (write, select, compress, isolate)
- Chroma: Context Rot study
- Liu et al.: Lost in the Middle (arXiv 2307.03172)
- OWASP LLM01:2026: Prompt Injection via context pooling
