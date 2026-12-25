# Module 1.8: Prompt Engineering for Agents

> **Prompt engineering for agents is fundamentally different from prompting regular LLMs.** With agents, the prompt controls the entire decision-making loop: which tools to use, when to use them, how to recover from failures. The prompt IS the agent's brain.

---

## Key Concept: What Makes Agent Prompts Different

| Aspect | LLM | Agent |
|--------|-----|-------|
| **Flow** | One shot: input → output | Multi-step loop: Reason → Act → Observe → Reason again |
| **Complexity** | Generate text | Generate text + decide which tool to call + handle tool results + decide next action |
| **Failure cost** | Wrong answer | Wrong tool, infinite loops, unsafe actions, cascading errors |
| **Evaluation** | Output quality | Trajectory quality (Did it take the right path? Make safe decisions?) |

---

## 🏗️ Core Prompt Structure (7 Sections)

A production agent prompt should include these 7 elements:

```
1. ROLE & GOAL       → Who you are, what success means
2. CONTEXT           → User, domain, session facts, constraints
3. PROCESS           → Step-by-step workflow (max 5 steps)
4. TOOL POLICY       → Which tools to use, when, and when NOT to
5. CONSTRAINTS       → Safety rules, scope limits, escalation triggers
6. OUTPUT FORMAT     → Response schema, tone, length
7. EXAMPLES          → 2–5 diverse test cases (include refusals)
```

**Example:**

```python
instructions = """
ROLE: You are a customer support agent for Contoso.
GOAL: Resolve customer issues quickly and accurately.

CONTEXT: You have access to order and billing systems.
DATE: 2025-01-15

PROCESS:
1. Listen carefully to the customer's issue
2. Search the order/billing system to gather facts
3. Provide a clear solution or escalate to a manager

TOOL POLICY:
- search_orders: Use ONLY when customer provides order ID
- check_billing: Use for invoice and payment questions
- escalate_to_manager: Use for refunds, policy exceptions, angry customers

CONSTRAINTS:
- Never guess order status (always search first)
- Never promise refunds (managers only)
- Max 2 tool calls per request
- If unsure, escalate to manager

OUTPUT FORMAT:
- Keep responses under 100 words
- Be friendly and professional
- End with clear next steps

EXAMPLES:
  User: "Where's my order?"
  You: "I'd be happy to help! Could you provide your order ID (ORD-#####)?"
  
  User: "I want a refund!"
  You: "I understand your frustration. Let me connect you with a manager who can help."
  [Call escalate_to_manager]
"""
```

---

## Why Tool Descriptions Matter

Tool descriptions are what agents read to decide which tool to use. They must be:

1. **Clear**: What does the tool actually do?
2. **Searchable**: Will the agent find it when needed? (uses BM25 search)
3. **Bounded**: When to use it, when NOT to use it
4. **Specific**: Include input/output format, example calls

**Bad example:**
```python
# ❌ Vague, not searchable
def cancel_order(order_id: str) -> dict:
    """Cancel an order."""
```

**Good example:**
```python
# ✅ Clear, searchable, bounded
def cancel_order(order_id: str) -> dict:
    """Cancel a customer order and issue refund.
    
    Use when: Customer wants to cancel, unsatisfied with purchase
    Not for: Modifying order contents (use modify_order instead)
    
    Args:
        order_id: Order ID (e.g., ORD-00123)
    
    Returns:
        Cancellation status and refund info
    
    Example:
        Input: order_id="ORD-00123"
        Output: {"status": "cancelled", "refund_amount": 99.99}
    
    Keywords: cancel, refund, undo order, money back
    """
    pass
```

---

## Tool Search for Scalable Systems

When you have 10+ tools, enable **Tool Search** so agents discover tools dynamically:

**Agent workflow with Tool Search:**
1. Agent reads: `tool_search` meta-tool + 2-3 pinned core tools
2. Agent needs something: Calls `tool_search("customer needs refund")`
3. Foundry searches across all tools → returns matching tools only
4. Agent calls the specific tool it needs
5. Result fed back to agent

**Benefits:**
- ✅ Scales to 50+ tools without overwhelming context
- ✅ Saves tokens (only needed tools shown)
- ✅ Faster prompt caching (smaller initial context)
- ✅ Easier to add/remove tools (no agent redeploy)

**📚 For complete Tool Search details**, see [Module 1.7: Tools](./07-TOOLS.md#understanding-tool-search)

---

## Two System Prompts: With vs Without Tool Search

### Without Tool Search (all tools visible, <10 tools):

```python
instructions = """ROLE: Customer support agent.

TOOLS AVAILABLE:
- search_orders: Look up order status by ID
- check_billing: Check invoice and payment info
- escalate_to_manager: Connect customer with manager

PROCESS:
1. Listen to the issue
2. Pick the right tool
3. Provide answer

TOOL RULES:
- search_orders: Use when customer has order ID
- check_billing: For invoice/payment questions
- escalate_to_manager: For refunds or policy exceptions
"""
```

### With Tool Search (deferred discovery, 10+ tools):

```python
instructions = """ROLE: Customer support agent using an AI Foundry toolbox.

PROCESS:
1. Listen to the customer's issue
2. SEARCH FOR TOOLS: Call tool_search("what you need") to discover tools
3. Use discovered tool via call_tool(tool_name, args)
4. Provide answer or escalate

TOOL SEARCH TIPS:
- Describe capabilities naturally: "Find order status", "Process refund"
- If tool_search returns nothing, try rephrasing
- Once a tool is found, use it

CONSTRAINTS:
- Max 3 tool calls per request
- Always search before acting
- Escalate if uncertain
"""
```

---

## Enforcement: Prompt Alone Is Not Enough

The prompt *guides* agent behavior, but **safety must be enforced in code**:

```python
# Prompt says "max 2 tool calls" but code must enforce it
async def run_agent(user_input):
    tool_calls = []
    
    while len(tool_calls) < 2:  # Code-level enforcement
        result = await agent.step(user_input)
        if result.tool_called:
            tool_calls.append(result)
        if result.done:
            break
    
    if len(tool_calls) >= 2:
        return "Escalating to manager (too many steps needed)"
    
    return result.text
```

**Key principle**: Never rely on prompt alone for safety. Code-level guards are essential.

---

## 🎯 Key Takeaways

✅ **Agent prompts control the multi-step loop** – Role, Process, Tool Policy, Constraints, Examples all matter

✅ **Structure matters** – Use the 7-section template consistently

✅ **Tool descriptions are critical** – Agents use them to decide which tools to call

✅ **Tool Search enables scaling** – Use for 10+ tools, enable in production

✅ **Enforce constraints in code** – Prompt alone cannot guarantee safety

✅ **Test trajectories, not just outputs** – Measure the path the agent takes, not just the final answer

✅ **Iterate one change at a time** – Change one element, re-test, measure impact

---

## 🔗 Related Modules

- [Module 1.7: Tools & Tool Search](./07-TOOLS.md) — How to build and discover tools
- [Module 1.9: Context Engineering](./09-CONTEXT-ENGINEERING.md) — Design what agents see
- [Module 1.6: Memory Management](./06-MEMORY.md) — Persistent context for agents

---

**Next**: Learn about [Context Engineering](./09-CONTEXT-ENGINEERING.md) — how to design what information agents have access to.

**Official Docs**: [Azure AI Foundry System Messages](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/system-message)
