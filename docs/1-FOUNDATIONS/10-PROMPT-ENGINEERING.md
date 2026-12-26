# Module 1.10: Prompt Engineering for Agents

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

## ✍️ Seven Simple Techniques

The structure above says *what* to include. These say *how* to word it.

| # | Technique | Instead of | Write |
|---|-----------|------------|-------|
| 1 | **Be specific** | "Summarize the ticket" | "Summarize the ticket in 2 sentences: the problem, then what was tried" |
| 2 | **Give the reason** | "Never use jargon" | "Readers are not technical, so use plain words" |
| 3 | **Say what to do, not what to avoid** | "Don't write long answers" | "Answer in 3 sentences or fewer" |
| 4 | **Show 3 to 5 examples** | A long description of the format | Real examples, including one hard case |
| 5 | **Label each part with tags** | Rules, documents and question mixed together | `<rules>`, `<documents>`, `<question>` |
| 6 | **Long text first, question last** | Question, then 20 pages | 20 pages, then the question |
| 7 | **Quote first, then answer** | "Answer from the document" | "First copy the lines that answer this, then answer using only those" |

**Quick test for technique 1:** give your prompt to a colleague who doesn't know the task. If they're confused, the model will be too.

### All seven together

```python
instructions = """
You are an IT help desk agent. Employees read your answers on their phones
between meetings, so keep each answer to 3 sentences or fewer.

<rules>
- First copy the lines from the documents that answer the question into <quotes>.
- Then answer in <answer>, using only those lines.
- If no line answers it, say "I don't have that information" and offer a ticket.
</rules>

<examples>
  <example>
    Question: How do I connect to the VPN?
    <quotes>Open Company Portal, install VPN Client, then sign in.</quotes>
    <answer>Install VPN Client from Company Portal, then sign in with your work account.</answer>
  </example>
  <example>
    Question: Can you raise my laptop budget?
    <quotes>none</quotes>
    <answer>I don't have that information. Would you like me to open a ticket?</answer>
  </example>
</examples>
"""

prompt = f"""
<documents>
{documents}
</documents>

<question>
{question}
</question>
"""
```

Your code shows only the `<answer>` part to the user, and can check that each quote really appears in the document. Add one or two more examples from real tickets.

### Two things to watch

- **Don't shout.** Newer models follow instructions closely. "CRITICAL: you MUST always use this tool" can make them overuse it. "Use this tool when the user gives an order number" works better.
- **Tags are not security.** They help the model tell parts apart, but a document can still contain hidden instructions. You still need [guardrails](../GUARDRAILS.md).

These come from Anthropic's guide for Claude, but the ideas are general. Models differ, so try them on your own [test set](../2-PRODUCTION/06e-evaluation.md) before relying on them.

**Source:** [Anthropic: Prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)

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

## Using Skills in Prompts: Reusable Behavioral Guidance

**Skills** (covered in [Module 1.8: Skills](./08-SKILLS.md)) are a powerful way to decouple reusable behavioral guidance from task-specific prompt text.

### How Skills Enhance Prompts

| Approach | Prompt Engineering Only | With Skills |
|----------|------------------------|------------|
| **Where rules live** | Hardcoded in prompt | Centralized SKILL.md files |
| **Reuse across agents** | Copy-paste (duplicated) | Reference by name + version |
| **Update a rule** | Edit 50+ agent definitions | Update 1 SKILL.md file |
| **Versioning** | Implicit (no history) | Explicit semantic versions |
| **Testing** | Manual per agent | Test skill, deploy once |

### Three Patterns: Integrating Skills Into Prompts

#### Pattern 1: Reference Skills in CONSTRAINTS

Instead of hardcoding compliance rules:

```python
# ❌ Without Skills (duplicated across all agents)
instructions = """
CONSTRAINTS:
- Never promise refunds without manager approval
- For GDPR data requests, escalate to legal
- Always cite sources
- Acknowledge within 2 hours
"""

# ✅ With Skills (centralized, versioned)
instructions = """
CONSTRAINTS:
Follow these skills:
- escalation-policy v2.1.0: Approval thresholds and SLA management
- gdpr-compliance v1.0.0: Data handling and privacy requirements
- citation-standards v1.0.0: Source attribution best practices
- response-time-sla v1.0.0: Acknowledgment and resolution timelines
"""
```

#### Pattern 2: Reference Skills in TOOL POLICY

Skills can guide which tools to use and when:

```python
# ✅ With Skills
instructions = """
TOOL POLICY:
- search_orders: Use when customer has order ID [per customer-support-escalation v2.1.0]
- check_billing: For invoice questions [per gdpr-compliance v1.0.0: redact sensitive data]
- escalate_to_manager: When refund > $500 [per escalation-policy v2.1.0]
"""
```

#### Pattern 3: Reference Skills in PROCESS

Skills standardize multi-step workflows:

```python
# ✅ With Skills
instructions = """
PROCESS:
1. Listen to customer [follow tone-empathetic v1.0.0: be warm and understanding]
2. Search for context [use search_orders, then check_billing]
3. Provide solution [follow response-time-sla v1.0.0: respond within SLA window]
4. Escalate if needed [follow escalation-policy v2.1.0: approval thresholds]
5. Document interaction [follow gdpr-compliance v1.0.0: redact sensitive data]
"""
```

### Complete Example: Before & After

**Before (duplicated rules):**

```python
# Agent 1
instructions_saas = """
ROLE: SaaS support agent
GOAL: Resolve issues quickly

PROCESS:
1. Listen to customer
2. Search order/billing
3. Provide solution or escalate

CONSTRAINTS:
- Refunds > $500 need manager approval
- Never promise guarantees without escalation
- Document all interactions
- Handle GDPR requests carefully
- Acknowledge within 2 hours
- Always cite sources

TOOL POLICY:
- search_orders: Use when order ID provided
- check_billing: For payment questions
- escalate_to_manager: For refunds, policy exceptions
"""

# Agent 2
instructions_mobile = """
ROLE: Mobile support agent
GOAL: Resolve issues quickly

PROCESS:
1. Listen to customer
2. Search order/billing
3. Provide solution or escalate

CONSTRAINTS:
- Refunds > $500 need manager approval  [DUPLICATED]
- Never promise guarantees without escalation  [DUPLICATED]
- Document all interactions  [DUPLICATED]
- Handle GDPR requests carefully  [DUPLICATED]
- Acknowledge within 2 hours  [DUPLICATED]
- Always cite sources  [DUPLICATED]

TOOL POLICY:
- search_orders: Use when order ID provided
- check_billing: For payment questions
- escalate_to_manager: For refunds, policy exceptions
"""
# ... repeated for 50+ agents!
```

**After (with Skills):**

```python
# Agent 1
instructions_saas = """
ROLE: SaaS support agent
GOAL: Resolve issues quickly

PROCESS:
1. Listen to customer [follow tone-empathetic v1.0.0]
2. Search order/billing [use search_orders, then check_billing]
3. Provide solution or escalate [follow escalation-policy v2.1.0]

SKILLS TO FOLLOW:
- escalation-policy v2.1.0
- gdpr-compliance v1.0.0
- citation-standards v1.0.0
- response-time-sla v1.0.0
- tone-empathetic v1.0.0

TOOL POLICY:
- search_orders: Use when order ID provided [per escalation-policy v2.1.0]
- check_billing: For payment questions [per gdpr-compliance v1.0.0]
- escalate_to_manager: For refunds, policy exceptions [per escalation-policy v2.1.0]
"""

# Agent 2 (mobile) - SAME SKILLS!
instructions_mobile = """
ROLE: Mobile support agent
GOAL: Resolve issues quickly

PROCESS:
1. Listen to customer [follow tone-empathetic v1.0.0]
2. Search order/billing [use search_orders, then check_billing]
3. Provide solution or escalate [follow escalation-policy v2.1.0]

SKILLS TO FOLLOW:
- escalation-policy v2.1.0  [Same versions!]
- gdpr-compliance v1.0.0
- citation-standards v1.0.0
- response-time-sla v1.0.0
- tone-empathetic v1.0.0

TOOL POLICY: [Identical to SaaS agent]
...
"""

# Update escalation policy once: escalation-policy v2.1.0 → v2.2.0
# ALL agents automatically use v2.2.0 on next session
```

### When to Use Skills vs Hardcode

**Use Skills when:**
- ✅ Rules apply to 2+ agents
- ✅ Rules change occasionally (versioning helps)
- ✅ Compliance/governance requires audit trail
- ✅ Domain experts manage rules (not engineers)
- ✅ You want consistent behavior across teams

**Hardcode in prompt when:**
- ✅ Rule is task-specific (not reusable)
- ✅ Single agent only
- ✅ Prototype/MVP phase
- ✅ Rule changes rarely or never

### Integration with Prompt Structure

Skills work seamlessly with the 7-section template:

```
1. ROLE & GOAL       → Task-specific
2. CONTEXT           → Task-specific
3. PROCESS           → Reference skills for behavioral patterns
4. TOOL POLICY       → Reference skills for tool usage patterns
5. CONSTRAINTS       → Reference skills (most of these move here)
6. OUTPUT FORMAT     → Task-specific
7. EXAMPLES          → Task-specific, may reference skills
```

**📚 For complete Skills guide**, including:
- Creating and versioning SKILL.md files
- Three deployment modes (Reference, Toolbox, Direct Injection)
- Real examples (50+ agent scenario)
- Best practices and governance

👉 **See [Module 1.8: Skills](./08-SKILLS.md)**

---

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

✅ **Wording matters** – Be specific, give the reason, show examples, and put the question last

✅ **Tool descriptions are critical** – Agents use them to decide which tools to call

✅ **Tool Search enables scaling** – Use for 10+ tools, enable in production

✅ **Enforce constraints in code** – Prompt alone cannot guarantee safety

✅ **Test trajectories, not just outputs** – Measure the path the agent takes, not just the final answer

✅ **Iterate one change at a time** – Change one element, re-test, measure impact

---

## 🔗 Related Modules

- [Module 1.8: Skills](./08-SKILLS.md) — Reusable behavioral guidance (complements prompts)
- [Module 1.7: Tools & Tool Search](./07-TOOLS.md) — How to build and discover tools
- [Module 1.11: Context Engineering](./11-CONTEXT-ENGINEERING.md) — Design what agents see
- [Module 1.6: Memory Management](./06-MEMORY.md) — Persistent context for agents

---

**Next**: Learn about [Context Engineering](./11-CONTEXT-ENGINEERING.md) — how to design what information agents have access to.

**Official Docs**: [Azure AI Foundry System Messages](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/system-message)
