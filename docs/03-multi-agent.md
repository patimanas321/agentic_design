# 3. Multi-Agent Patterns

**Start with one agent. Add another only for a clear reason.**

| Good reason to split | Example |
|----------------------|---------|
| Different data access | Sign-in logs kept away from the employee-facing agent |
| Different job and tools | One answers customers, one judges refunds |
| Too many tools for one agent | It keeps picking the wrong one |

## The five patterns in MAF

| Pattern | How it works | Use it for |
|---------|--------------|------------|
| **Sequential** | A → B → C | Extract, check, summarize |
| **Concurrent** | A, B and C at once, then combine | Review for security, style and speed |
| **Handoff** | One passes the user to a specialist | Support: general → billing |
| **Group chat** | Agents discuss in turns | Writer and reviewer |
| **Magentic** | A manager plans and assigns work | Open-ended research |

**Writer and reviewer:** one drafts, one checks, repeat at most 2-3 times. Good for quality, but costs more.

## Working together

| Question | Answer |
|----------|--------|
| **What do they pass on?** | A short structured result, not the whole chat |
| **Who talks to the user?** | One agent only |
| **What if they disagree?** | A code rule decides, or a person |
| **Different teams or systems?** | **A2A**: a standard way for agents to call each other |

**MCP connects an agent to tools. A2A connects an agent to another agent.**

## What goes wrong

- Every agent adds model calls, time and cost
- Two agents wait for each other or loop: set time and turn limits
- An early mistake spreads: check the result between steps

> **Say:** "I'd start with one agent. I'm adding a second because it needs data the first one shouldn't see."
