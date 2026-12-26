# Designs

| Q | Interview answer | Detail |
|---|------------------|--------|
| **1** | [Customer support router](./Q1-CUSTOMER-SUPPORT-ROUTER.md) | [Technical](./Q1-CUSTOMER-SUPPORT-ROUTER-TECHNICAL.md) |
| **2** | [Help desk agent](./Q2-HELP-DESK-AGENT.md) | [Technical](./Q2-HELP-DESK-AGENT-TECHNICAL.md) |
| **3** | [Document processing](./Q3-DOCUMENT-PROCESSING.md) (draft, not yet restructured) | |

Concepts: [revision guide](../docs/README.md). More problems: [practice questions](../docs/DESIGN-QUESTIONS.md).

## Rules these designs follow

- Workflows run in Azure Functions. Agents are MAF agents hosted in Foundry.
- One agent talks to users. Agents that see internal data stay separate.
- Agents recommend. Code decides, and a person approves what's risky.
- If a platform already owns an action and its approval, such as Entra, send the user there.
- Domain knowledge lives in skills, not in long prompts.
- Estimates and assumptions are marked as such.
- Names: `WF1 - NAME` for workflows, `AG1 - NAME` for agents.
