# 4. Tools, MCP and Skills

**Tools are what an agent can do. Skills are how it should do it.**

| | Tool | Skill |
|--|------|-------|
| **What** | A function it can call | Written guidance (`SKILL.md`) |
| **Example** | `get_order(order_id)` | "How to classify a support ticket" |
| **Reuse** | Shared through MCP | Shared and versioned across agents |

## Where a tool lives

| Option | Use it when |
|--------|-------------|
| **Function in the agent's code** | Only this agent needs it |
| **MCP server** | Several agents need it, or another team owns it |
| **Foundry Toolbox** | You want one managed place for tools, sign-in and versions |

**More than 10-15 tools?** Turn on **tool search**. The agent looks up the tool it needs instead of reading the full list every time.

## A good tool

| Rule | Example |
|------|---------|
| **One clear job** | `get_order`, not `manage_orders` |
| **Say when to use it, and when not** | "For order status. Not for refunds" |
| **Few, simple inputs** | An ID, a date |
| **Small output** | 5 fields, not the full record |
| **Clear errors** | "Order not found", not a stack trace |
| **Flexible, not one per question** | `get_metric(metric, region, dates)` |

## Risk decides the control

| Tool does | Control |
|-----------|---------|
| **Reads** | Allow, limited to what this user may see |
| **Writes something small** | Allow, with checks in code |
| **Money, access, deletes** | Agent only *requests* it. Code checks, a person approves |

**The user's identity comes from sign-in,** never as an input the model fills in.

## What goes wrong

- The tool times out: retry reads, but never repeat a payment blindly ([page 16](./16-data-modeling.md))
- The result contains hidden instructions: treat tool results as untrusted
- Letting the agent write free SQL on production data

> **Say:** "I'd give it a few read-only tools. Anything risky is a request that code checks first."
