# Module 1.8: Prompt Engineering for Agents

> **Prompt engineering for agents is different from prompting regular LLMs.** The prompt controls the entire decision-making loop: which tools to use, when to use them, and how to recover from failures. **Tool descriptions ARE part of the prompt**—they guide tool selection.

## 🎯 Key Difference vs Regular LLM Prompts

| Aspect | LLM | Agent |
|--------|-----|-------|
| **Output** | Text | Text + tool calls + loop |
| **Lifetime** | One call | Multi-step (Reason → Act → Observe) |
| **Failure impact** | Wrong answer | Wrong tool, infinite loops, unsafe actions |
| **Evaluation** | Output quality | Trajectory quality (path, not just destination) |

---

## 🏗️ Core Template (7 Sections)

A production agent prompt should include:

```
1. ROLE & GOAL → Who you are, what success means
2. CONTEXT → User, domain, session facts, date
3. PROCESS → Step-by-step workflow (max 5 steps)
4. TOOL POLICY → When/when-not to use each tool
5. CONSTRAINTS → Scope limits, safety rules, escalation
6. OUTPUT FORMAT → Schema, tone, length
7. EXAMPLES → 2–5 diverse cases (include refusals)
```

**Example template:**
```python
instructions = """ROLE: You are a customer support agent for Contoso.

PROCESS:
1. Understand the issue
2. Search order history
3. Resolve or escalate

TOOL POLICY:
- search_orders: Use when customer provides order ID (ORD-#####)
- escalate_to_manager: Use for refunds, policy exceptions

CONSTRAINTS:
- Never guess order status (always search first)
- Never promise refunds (managers only)
- Max 3 tool calls per request

EXAMPLES:
User: "Where's my order?"
You: "Could you provide your order ID (ORD-#####)?"

User: "I want a refund!"
You: "I'll connect you with a manager."
[Call escalate_to_manager]
"""
```

---

## 🔧 Writing Tool Descriptions

Tool descriptions are **part of the prompt**. Agents read them to decide whether to use tools.

```python
# ❌ Bad: Too vague
"""Search for documents."""

# ✅ Good: Specific, includes when/when-not
"""
Search company knowledge base.
USE when: Customer asks policy questions
DON'T use when: Order ID provided (use search_orders)
Input: Plain English question
Output: Snippets or "No results"
Example: "What is your return policy?" → Returns policy docs
"""
```

**Checklist:**
- ✅ What it does (one-liner)
- ✅ When to use (specific cases)
- ✅ When NOT to use (edge cases)
- ✅ Input/output format
- ✅ Example call + result  

---

## 💡 Techniques

### 1. Chain-of-Thought (CoT)

Ask agent to reason before acting:
```python
instructions = """Before taking action, think through:
1. What is being asked?
2. Do I have enough info?
3. Which tool(s) do I need?
"""
```

**When to use:**
- ✅ Complex multi-step problems
- ✅ Safety-critical decisions

**When NOT to use:**
- ❌ Reasoning models (gpt-5, o-series) – let the API handle it
- ❌ Simple lookup tasks – waste of tokens

### 2. Few-Shot Examples

Show 2–5 concrete examples (include edge cases):
```python
examples = """
EXAMPLE 1 - Clear request with order ID:
  User: "Order ORD-00123 hasn't arrived"
  Action: [Search] → Check status → Provide timeline

EXAMPLE 2 - Missing info:
  User: "My order is late"
  Action: "Could you provide your order ID (ORD-#####)?"

EXAMPLE 3 - Refusal (out of scope):
  User: "Why is your shipping slow?"
  Action: "Thanks for feedback. Contact shipping@contoso.com"
"""
```

### 3. Constraint Specification

**Define limits in BOTH prompt and code:**
```python
# Prompt: Set expectations
instructions = """
LIMITS:
- Maximum 5 tool calls per request
- Cannot authorize refunds (manager approval required)
"""

# Code: Enforce limits
async def run_agent(user_input):
    tool_calls = []
    if len(tool_calls) >= 5:
        return "Escalating to manager (too many steps needed)"
```

**Key principle**: Never rely on prompt alone for safety. Code-level enforcement is essential.

### 4. Positive + Negative Instructions

```python
instructions = """
DO:
- Ask for order ID in format ORD-#####
- Use tools to verify facts
- Escalate when uncertain

DON'T:
- Guess order status without searching
- Promise refunds or discounts
- Access other customers' data
"""
```

---

## 🧪 Testing & Iteration

### 1. Build a Test Set

Create cases covering happy path, edge cases, refusals:
```python
test_cases = [
    {"input": "Order ORD-00123?", "expect_tool": "search_orders"},
    {"input": "Where's my order?", "expect_response": "order ID"},
    {"input": "Why don't you sell green widgets?", "expect_refusal": True},
    {"input": "I want a refund!", "expect_tool": "escalate_to_manager"},
]
```

### 2. Evaluate Trajectories (Not Just Outputs)

Check the path, not just the destination:
```python
# Good: Measure the path
correct_tool = agent.tool_calls[0].name == "search_orders"
correct_args = agent.tool_calls[0].args["order_id"] == "ORD-00123"
efficient = len(agent.tool_calls) <= 3
```

### 3. Iterate One Change at a Time

```
Version 1: Add few-shot examples → +10% accuracy
Version 2: Simplify prompt (remove redundancy) → +2% accuracy, -10% latency
Version 3: Improve tool descriptions → +8% correct tool selection
```

Always re-run full test set after each change.

---

## ⚠️ Common Pitfalls

| Pitfall | Fix |
|---------|-----|
| **Overlong, contradictory prompts** | Keep <500 tokens; remove conflicts |
| **Vague tool descriptions** | Write clear docs with when/when-not-to-use |
| **Hallucinated tool arguments** | Use typed parameters, enums, validation |
| **Infinite loops** | Define "done", cap iterations, log steps |
| **Prompt injection via tool results** | Mark tool output as "untrusted" in prompt |
| **Over-prescriptive CoT** | Reasoning models handle it via API settings |
| **Too much autonomy** | Start with workflows, add autonomy only if needed |
| **No testing on new models** | Pin model versions, re-test on updates |

---

## 🏗️ Part 6: MAF-Specific Guidance

### ChatAgent with Optimized Prompt

```python
import asyncio
from azure.identity import DefaultAzureCredential
from agent_framework import ChatAgent, Tool
from agent_framework.openai import AzureOpenAIChatClient

def search_orders(order_id: str) -> dict:
    """
    Search for a customer order by ID.
---

## 🏗️ MAF Implementation (Simple)

```python
import asyncio
from azure.identity import DefaultAzureCredential
from agent_framework import ChatAgent, Tool

def search_orders(order_id: str) -> dict:
    """Search order by ID (ORD-#####). Returns status or not_found."""
    if not order_id.startswith("ORD-"):
        return {"status": "invalid"}
    return {
        "status": "shipped",
        "shipped_date": "2025-01-10",
        "delivery_estimate": "2025-01-15"
    }

async def main():
    agent = ChatAgent(
        name="support-agent",
        instructions="""ROLE: Customer support agent.

PROCESS:
1. Understand issue
2. Ask for order ID (ORD-#####)
3. Search & provide status
4. Escalate if needed

CONSTRAINTS:
- Max 2 tool calls
- Never guess status
- Out-of-scope: politely decline""",
        tools=[Tool(
            name="search_orders",
            description="Search order status by ID (format: ORD-#####). "
                        "Use ONLY when customer provides order ID.",
            func=search_orders,
        )],
        temperature=0.3,  # Consistent behavior
        max_tokens=200,   # Concise responses
    )
    
    response = await agent.run("My order is late!")
    print(response)

asyncio.run(main())
```

---

## ✅ Deployment Checklist

**Structure**
- [ ] Role & Goal (clear one-liner)
- [ ] Process (5 or fewer steps)
- [ ] Tool Policy (use/don't-use cases)
- [ ] Constraints (limits, safety rules)
- [ ] Output Format (tone, length)

**Tools**
- [ ] Clear tool descriptions
- [ ] when/when-not-to-use guidance
- [ ] Input/output examples

**Testing**
- [ ] 20+ test cases (happy path, edge cases, refusals)
- [ ] Trajectory evaluation (path, not just output)
- [ ] One change at a time

**Code**
- [ ] Safety limits enforced in code
- [ ] Model pinned to specific version
- [ ] Prompts versioned in source control

---

## 🎯 Key Takeaways

✅ **Tool descriptions guide tool selection** – They're part of the prompt

✅ **Specific beats vague** – Observable behaviors win

✅ **Structure matters** – Role, process, constraints, examples in order

✅ **Enforce safety in code** – Never rely on prompt alone

✅ **Test trajectories** – Measure the path, not just the destination

✅ **Iterate one at a time** – Keep changes clean and measurable

✅ **Few-shot examples** – 2–5 diverse cases improve consistency

✅ **Simplicity wins** – Shorter prompts, workflows over autonomy

✅ **Don't use CoT for reasoning models** – Let the API handle it

✅ **Pin model versions** – Re-test on every update

---

## 🔗 Related Modules

- [Module 1.9: Context Engineering for Agents](./09-CONTEXT-ENGINEERING.md) — Design what agents see (retrieval, ordering, security)
- [Module 1.6: Memory Management](./06-MEMORY.md) — Persistent context in production
- [Module 1.7: Tools & MCP Servers](./07-TOOLS.md) — Tool descriptions are part of the prompt

---

**Next**: Learn about [Context Engineering](./09-CONTEXT-ENGINEERING.md) — designing what agents see and optimizing context windows.

**Official Docs**: [Azure AI Foundry System Messages](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/system-message)
