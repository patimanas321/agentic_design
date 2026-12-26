# 9. Human Approval and Audit

**The AI recommends. Code checks. A person approves what's risky.**

## Who decides?

| Risk | Example | Decided by |
|------|---------|------------|
| **Low** | How-to answer, order status | Agent, checked by code |
| **Medium** | Refund under $200, within policy | Code rules |
| **High** | Access, large payment, delete, legal | **A person** |
| **Unsure** | Missing data, failed check, user asks | **A person** |

## How approval works when it takes two days

```mermaid
flowchart TD
    A["Agent recommends"] --> B["Save the request<br/>notify the approver"]
    B --> C["Workflow pauses<br/>nothing keeps running"]
    C --> D{{"Person decides"}}
    D -->|approve| E["Check again,<br/>then act once"]
    D -->|reject| F["Tell the user why"]
    D -->|no reply| G["Remind, then backup<br/>approver, then expire"]

    classDef agent fill:#bbdefb,stroke:#1565c0,color:#000
    classDef code fill:#c8e6c9,stroke:#2e7d32,color:#000
    classDef human fill:#ffe0b2,stroke:#e65100,color:#000
    class A agent
    class B,C,E,F,G code
    class D human
```

| Option | Use it when |
|--------|-------------|
| **MAF Durable Extension** on Azure Functions | The workflow must wait and continue. No compute is used while waiting |
| **Another system owns it** (Entra, ServiceNow) | The approval already exists there. Send the user to it |

**Check again after approval.** Two days later, the order may already be refunded.

## Make approval easy

Show the approver: what will happen, why, the evidence, and the cost. Give two buttons. Otherwise people approve without reading.

## Audit record

Who asked, what the agent recommended, what code checked, who approved, what was done, when, and which agent version. It must be complete and unchangeable. **A trace is for debugging. An audit log is the official record.**

## What goes wrong

- Everything needs approval, so people click yes without looking
- No plan for "nobody replied"
- Counting a request as solved while it still waits

> **Say:** "Low risk is automatic, high risk needs a person. The workflow pauses without cost, and checks the rules again before acting."
