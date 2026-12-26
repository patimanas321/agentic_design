# 2. Workflow or Agent?

**A workflow follows steps you wrote. An agent decides its own steps.**

```mermaid
flowchart TD
    Q{{"Can I draw every<br/>step in advance?"}} -->|yes| W["Workflow<br/>code only"]
    Q -->|"mostly, but some<br/>steps need judgment"| H["Workflow with<br/>agent steps"]
    Q -->|no| A["Agent"]

    classDef agent fill:#bbdefb,stroke:#1565c0,color:#000
    classDef code fill:#c8e6c9,stroke:#2e7d32,color:#000
    classDef gate fill:#fff9c4,stroke:#f57f17,color:#000
    class A,H agent
    class W code
    class Q gate
```

**Default: workflow with agent steps.**

| | Workflow | Agent |
|--|----------|-------|
| **Good for** | Known steps, money, rules | Open questions, investigation |
| **Cost and speed** | Cheap, fast | More model calls, slower |
| **Testing** | Easy, same result each time | Harder, results vary |
| **Example** | Pay an approved refund | Find out why sales dropped |

## How an agent works (ReAct)

**Think → act (call a tool) → look at the result → repeat, until done.** MAF runs this loop for you. Limit the number of steps.

**An agent is:** model + instructions + tools + memory.

## Agent types in Foundry

| Type | What it is | Use it for |
|------|------------|------------|
| **Prompt agent** | Settings only, no code | Simple Q&A |
| **Voice prompt agent** | The same, for live speech | Phone support |
| **Hosted agent** | Your MAF code, run by Foundry | Custom logic. **Our default** |

Workflows run in **Azure Functions**.

## What goes wrong

- An agent for something an `if` could do
- No step limit, so it loops
- Letting the agent approve its own risky action

> **Say:** "The steps are mostly known, so I'd use a workflow and put an agent only where judgment is needed. Agents recommend, code decides."
