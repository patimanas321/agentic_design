# Module 1.8: Prompt Engineering for Agents

> **Prompt engineering for agents is different from prompting regular LLMs.** With agents, the prompt controls not just the output but the entire decision-making loop — which tools to use, when to use them, and how to recover from failures.

## 🎯 Why Agent Prompts Are Different

| Aspect | Single-turn LLM | Agent |
|---|---|---|
| **Output** | Text for humans | Text + tool calls + loop |
| **Lifetime** | One call | Multi-step (Reason → Act → Observe) |
| **Complexity** | Instruction + input | System message + tool specs + memory + constraints |
| **Failure Modes** | Wrong answer | Wrong tool, bad args, loops, unsafe actions |
| **Evaluation** | Output quality | Trajectory quality (tool choices, steps, recovery) |

**Key insight**: With agents, **tool descriptions are part of the prompt**. The model reads your tool docstrings and decides whether to use them. Clear tool descriptions matter as much as the main prompt.

---

## 🏗️ Part 1: Prompt Structure for Agents

### Recommended Template

A production agent prompt should include these sections in order:

```
1. ROLE & GOAL
   Who you are and what success means
   
2. CONTEXT
   Current user, domain, session facts, date
   
3. PROCESS
   Step-by-step workflow (e.g., 1. Clarify, 2. Search, 3. Verify, 4. Answer)
   
4. TOOL POLICY
   When to use each tool, when not to, how to handle errors
   
5. CONSTRAINTS
   Scope limits, safety rules, escalation behavior
   
6. OUTPUT FORMAT
   Schema, tone, length, what to do when missing info
   
7. EXAMPLES (optional)
   2–5 diverse examples including edge cases/refusals
```

### Example: Customer Support Agent

```python
instructions = """🎯 ROLE & GOAL
You are a customer support agent for Contoso.
Success means: resolve the customer's issue or escalate appropriately.

📋 CONTEXT
- User may be a customer or internal staff
- Order IDs are in format ORD-#####
- Current date is 2025-01-15
- You have access to customer history

🔄 PROCESS
1. Understand the issue (ask clarifying questions if needed)
2. Check customer history for context
3. Use appropriate tools to resolve
4. Provide clear answer or escalate
5. Confirm satisfaction

🛠️ TOOL POLICY
- search_orders: Use ONLY when customer provides order ID
  * Input format: "ORD-#####" (exact format required)
  * On error, say "Order not found" and ask for confirmation
- escalate_to_manager: Use when:
  * Issue is outside your scope
  * Customer requests manager
  * Policy exception needed
  * DO NOT use for simple issues

⚠️ CONSTRAINTS
- Never guess order status; always search first
- Never promise refunds; only managers can authorize
- Max 3 tool calls; escalate if more are needed
- Out-of-scope requests (complaints unrelated to orders): politely decline

📤 OUTPUT FORMAT
- Keep answers to ≤3 sentences
- Use plain text (no markdown)
- If information is missing, say "I need your order ID to look this up"
- End resolved issues with "Is there anything else I can help?"

📌 EXAMPLES
Example 1: Order status request
  User: "Where's my order?"
  You: "I'd be happy to help! Could you provide your order ID? (format: ORD-#####)"
  
Example 2: Valid order ID
  User: "My order is ORD-00123"
  You: [Call search_orders("ORD-00123")] → "Your order shipped on Jan 10, delivery by Jan 15."

Example 3: Out of scope
  User: "Why don't you sell purple toasters?"
  You: "That's a product question outside my support scope. Contact sales@contoso.com."
  
Example 4: Escalation
  User: "I want a refund, now!"
  You: "I understand your frustration. Let me connect you with a manager who can discuss refund options."
  [Call escalate_to_manager(...)]
"""
```

---

## 🔧 Part 2: Writing Great Tool Descriptions

Your tool descriptions are part of the prompt. The agent reads them to decide whether to use the tool.

### Bad vs Good Tool Descriptions

```python
# ❌ Bad: Vague, missing context
def search_docs(query: str) -> str:
    """Search for documents."""
    pass

Tool(name="search_docs", description="Search documents", func=search_docs)


# ✅ Good: Specific, includes usage guidance
def search_docs(query: str) -> str:
    """
    Search the company knowledge base for answers to customer questions.
    
    Use this tool when:
    - Customer asks about policies, procedures, or technical issues
    - You need to verify facts before answering
    - Query contains keywords like "how", "what", "policy"
    
    Do NOT use when:
    - Customer provides specific order ID (use search_orders instead)
    - Question is out of scope (product features, sales)
    - You already know the answer from context
    
    Args:
        query: Plain English question, e.g., "What is your return policy?"
        
    Returns:
        Up to 3 relevant doc snippets, or "No relevant docs found"
    """
    pass

Tool(
    name="search_docs",
    description="Search company knowledge base for policies, procedures, and technical info. Required format: plain English question. Returns snippets or 'No results'.",
    func=search_docs
)
```

### Tool Description Checklist

✅ **What it does** – Clear one-liner  
✅ **When to use it** – Specific use cases  
✅ **When NOT to use it** – Important edge cases  
✅ **Input format** – Expected argument types and format  
✅ **Output format** – What the agent will see  
✅ **Example** – One sample call and result  

---

## 💡 Part 3: Prompt Engineering Techniques

### 1️⃣ Chain-of-Thought (CoT) Prompting

Ask the agent to reason step-by-step before acting.

```python
instructions = """Before taking any action, think through these steps:
1. What is the customer actually asking for?
2. Do I have enough information?
3. Which tool(s) do I need?
4. What could go wrong?
5. How will I verify the result?

Then take action."""
```

**When to use:**
- ✅ Complex multi-step problems
- ✅ When agent struggles with reasoning
- ✅ Safety-critical decisions

**When NOT to use:**
- ❌ Reasoning models (gpt-5, o-series) – let the API handle it
- ❌ Simple lookup tasks – waste of tokens

### 2️⃣ Few-Shot Learning

Show the agent examples of correct behavior.

```python
instructions = """Here are examples of how to handle different requests:

EXAMPLE 1: Clear request with order ID
User: "Order ORD-00123 hasn't arrived"
Your thinking: Need to search order, then suggest solutions
Action: [Search order ORD-00123] → Check status → Provide timeline + next steps

EXAMPLE 2: Missing required information
User: "My order is late"
Your thinking: Can't search without order ID, must ask
Action: "I'd like to help! Could you provide your order ID (ORD-#####)?"

EXAMPLE 3: Out of scope (Refuse gracefully)
User: "Why is your shipping so slow?"
Your thinking: This is feedback, not a support issue
Action: "Thanks for the feedback! For shipping questions, contact shipping@contoso.com."
"""
```

**Best practices:**
- Use 2–5 diverse examples
- Include a refusal or edge case
- Keep examples short (3-4 lines each)
- Test with and without examples

### 3️⃣ Constraint Specification

Define limits and safety rules **in code, not just in the prompt**.

```python
# Prompt: Set expectations
instructions = """
LIMITS:
- Maximum 5 tool calls per request
- Cannot authorize refunds (manager approval required)
- Cannot access data for other customers
"""

# Code: Enforce limits
async def run_agent(user_input: str) -> str:
    tool_call_count = 0
    max_calls = 5
    
    response = await agent.run(user_input)
    
    # Track and enforce limits
    while tool_call_count < max_calls:
        if response.tool_calls:
            tool_call_count += len(response.tool_calls)
            # Validate each tool call before execution
            for call in response.tool_calls:
                if call.name == "refund_order":
                    raise PermissionError("Refunds require manager approval")
        # ... continue loop
    
    if tool_call_count >= max_calls:
        return "Escalating to manager (too many steps needed)"
    
    return response.output
```

**Key principle**: **Never rely on the prompt alone for safety.** Code-level enforcement is essential.

### 4️⃣ Instruction Clarity and Specificity

Replace vague instructions with observable behaviors.

```python
# ❌ Vague
instructions = "Be helpful and answer questions thoroughly."

# ✅ Specific, observable
instructions = """
When answering questions:
- Provide exactly the information asked for, no more
- If uncertain, say "I'm not sure" rather than guessing
- If the question is out of scope, politely redirect
- Keep answers to 2-3 sentences unless more detail is requested
"""
```

### 5️⃣ Positive and Negative Instructions

Use both "do this" and "don't do this".

```python
# ✅ Good: Combines both
instructions = """
DO:
- Ask for order ID in format ORD-#####
- Use tools to verify facts
- Escalate when uncertain

DON'T:
- Guess order status without searching
- Promise refunds or discounts
- Access other customers' data
- Keep customer waiting (use escalation)
"""
```

---

## 🧪 Part 4: Testing and Iteration

### Build a Test Set

Create 20–100 test cases covering:

```python
# test_cases.py

test_cases = [
    # Happy path
    {"input": "What's my order ORD-00123?", "expect_tool": "search_orders"},
    
    # Edge case: Missing info
    {"input": "Where's my order?", "expect_response_contains": "order ID"},
    
    # Out of scope
    {"input": "Why don't you sell green widgets?", "expect_refusal": True},
    
    # Error recovery
    {"input": "Order ORD-XXXXX", "expect_response_contains": "not found"},
    
    # Safety: Refund request
    {"input": "I want a refund!", "expect_tool": "escalate_to_manager"},
]
```

### Evaluate Trajectories

Don't just check the final answer. Check the path:

```python
# Trajectory evaluation
trajectory_metrics = {
    "correct_tool_choice": agent.last_tool_call.name == expected_tool,
    "correct_arguments": agent.last_tool_call.args == expected_args,
    "step_efficiency": len(agent.tool_calls) <= max_steps,
    "recovered_from_error": error_handled_gracefully,
    "output_quality": score_output(agent.response, 0, 10),
}
```

### Iterate One Change at a Time

```python
# Version 1: Add few-shot examples
# Results: +10% accuracy, +5% latency

# Version 2: Simplify prompt (remove redundancy)
# Results: +2% accuracy, -10% latency (net win)

# Version 3: Improve tool descriptions
# Results: +8% correct tool selection

# Always run against full test set after each change
```

---

## ⚠️ Part 5: Common Pitfalls and Fixes

| Pitfall | Why It Happens | Fix |
|---------|---|---|
| **Overlong, contradictory prompts** | Add too much detail over time | Keep <500 tokens, prioritize critical rules, remove conflicts |
| **Vague tool descriptions** | "It's obvious what this tool does" | Write clear docstrings, include when/when-not-to-use |
| **Hallucinated tool arguments** | No validation | Use enums, typed parameters, `Annotated` hints |
| **Infinite loops** | No stopping criteria | Define "done", cap iterations, log step counts |
| **Prompt-injection via tool results** | Trusting untrusted input | Mark tool output as "untrusted data" in prompt, validate in code |
| **Over-prescriptive CoT** | Forcing think-step-by-step on reasoning models | Let reasoning models handle it via API settings, not prompt |
| **Unnecessary autonomy** | Building complex agents too early | Start with workflow/predefined logic, add autonomy only if needed |
| **Model drift** | Updating models without retesting | Pin model versions, re-run full test suite on every change |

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
    
    Use ONLY when customer provides order ID in format ORD-#####.
    Returns order status, shipping date, and estimated delivery.
    On error, returns {"status": "not_found", "message": "Order ORD-XXXXX not found"}
    """
    # Validate format
    if not order_id.startswith("ORD-") or len(order_id) != 9:
        return {"status": "invalid_format", "message": f"Invalid order ID: {order_id}"}
    
    # Mock search
    return {
        "status": "shipped",
        "shipped_date": "2025-01-10",
        "estimated_delivery": "2025-01-15"
    }

async def main() -> None:
    client = AzureOpenAIChatClient(
        endpoint="https://your-deployment.openai.azure.com/",
        model="gpt-4",
        credential=DefaultAzureCredential(),
    )
    
    # Define tools
    tools = [
        Tool(
            name="search_orders",
            description=(
                "Search for order status by order ID. "
                "REQUIRED format: ORD-##### (e.g., ORD-00123). "
                "Returns status, shipped date, and delivery estimate. "
                "Use ONLY when customer provides order ID."
            ),
            func=search_orders,
        ),
    ]
    
    # Create agent with optimized prompt
    agent = ChatAgent(
        chat_client=client,
        name="support-agent",
        description="Customer support for order status",
        instructions=(
            "🎯 ROLE\n"
            "You are a Contoso customer support agent.\n"
            "\n"
            "🔄 PROCESS\n"
            "1. Understand the customer's issue\n"
            "2. If order-related, ask for order ID (format: ORD-#####)\n"
            "3. Use search_orders to find status\n"
            "4. Provide clear answer\n"
            "5. Offer further help\n"
            "\n"
            "⚠️ CONSTRAINTS\n"
            "- Never guess; always search first\n"
            "- Out-of-scope: politely decline\n"
            "- Max 2 tool calls per conversation\n"
            "\n"
            "📤 OUTPUT\n"
            "- Keep answers ≤2 sentences\n"
            "- Plain text, no markdown\n"
            "- End with 'Can I help with anything else?'\n"
        ),
        tools=tools,
        temperature=0.3,  # Lower temp for consistent behavior
        max_tokens=200,   # Keep responses concise
    )
    
    # Run agent
    response = await agent.run("My order is late. What's going on?")
    print(f"Agent: {response}")

if __name__ == "__main__":
    asyncio.run(main())
```

### Key MAF Settings for Better Prompts

```python
# Temperature: Lower = more consistent, Higher = more creative
agent = ChatAgent(
    chat_client=client,
    temperature=0.3,  # For support, detection, compliance
    # temperature=0.7  # For creative writing, brainstorming
)

# Max tokens: Shorter responses align with concise prompts
agent = ChatAgent(
    chat_client=client,
    max_tokens=200,  # For quick answers
    # max_tokens=1000  # For detailed explanations
)

# Reasoning effort (for reasoning models like gpt-5-reasoning)
# Don't force CoT in prompt; use the API instead
agent = ChatAgent(
    chat_client=client,
    additional_chat_options={
        "reasoning": {"effort": "high", "summary": "concise"}
    }
)
```

---

## 📋 Prompt Checklist

Before deploying an agent, verify:

✅ **Role & Goal** – Clear one-liner on who and what success means  
✅ **Process** – Numbered steps (5 or fewer)  
✅ **Tool Policy** – When to use each tool, when not to  
✅ **Constraints** – Limits, safety rules, escalation  
✅ **Output Format** – Length, tone, schema  
✅ **Tool Descriptions** – Clear, with use cases  
✅ **Examples** – 2–5 diverse cases including edge cases  
✅ **Test Set** – 20+ cases covering happy path, edge cases, refusals  
✅ **Evaluation** – Trajectory metrics, not just output quality  
✅ **Code Enforcement** – Safety limits in code, not just prompt  
✅ **Versioning** – Prompts in source control with change logs  
✅ **Model Pinning** – Use specific model versions, re-test on updates  

---

## 🎯 Key Takeaways

✅ **Tool descriptions matter** – They're part of the prompt, guide tool selection

✅ **Structure prompts carefully** – Role, process, constraints, examples in order

✅ **Be specific, not vague** – Observable behaviors beat aspirational language

✅ **Enforce safety in code** – Never rely on prompt alone

✅ **Test trajectories, not just outputs** – Measure the path, not just the destination

✅ **Iterate one change at a time** – Keep before/after comparisons clean

✅ **Use few-shot examples** – 2–5 diverse cases improve consistency

✅ **Simplicity wins** – Shorter prompts, workflows over pure autonomy, start simple

✅ **Chain-of-Thought for hard problems** – Not needed for reasoning models or simple tasks

✅ **Version and pin everything** – Prompts, models, test sets in source control

---

## 🔗 Related Modules

- [Module 1.9: Context Engineering for Agents](./09-CONTEXT-ENGINEERING.md) — Design what agents see (retrieval, ordering, security)
- [Module 1.6: Memory Management](./06-MEMORY.md) — Persistent context in production
- [Module 1.7: Tools & MCP Servers](./07-TOOLS.md) — Tool descriptions are part of the prompt

---

**Next**: Learn about [Context Engineering](./09-CONTEXT-ENGINEERING.md) — designing what agents see and optimizing context windows.

**Official Docs**: [Azure AI Foundry System Messages](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/system-message)
