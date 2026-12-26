# 16. Data Modeling

**Four questions: what records, how they connect, where they live, who can see them.**

## The records almost every agent needs

```mermaid
erDiagram
    USER ||--o{ REQUEST : makes
    REQUEST ||--o{ DECISION : gets
    DECISION ||--o| APPROVAL : "may need"
    DECISION ||--o| ACTION : "may cause"
    REQUEST ||--o{ FEEDBACK : receives
```

| Record | Key fields |
|--------|------------|
| **Request** | id, user id, channel, text (masked), status, created |
| **Decision** | id, request id, category, recommendation, reason, sources, agent version |
| **Approval** | id, decision id, approver, result, decided at, expires at |
| **Action** | id, decision id, type, amount, **unique key**, result |
| **Feedback** | id, request id, rating, was it reopened, corrected answer |

Add the business records from the question: order, ticket, invoice, patient.

**For RAG, each chunk has:** text, embedding, title, link, updated date, **allowed groups**.

## Never act twice

Give each action a **unique key**, such as `refund-order1234`. Save it before acting. If the same key comes again, return the first result. That makes retries safe, even for payments.

If a payment call times out, **ask the payment system what happened** before trying again.

## Status

`new → classified → waiting for approval → approved → done`, plus `rejected`, `expired` and `failed`. It tells you what to do after a crash.

## Where it lives

| Data | Store |
|------|-------|
| Requests, decisions, approvals | Cosmos DB |
| Documents to search | Azure AI Search |
| Files | Blob Storage |
| Orders, customers | **Stay in their own system.** Read them when needed |
| Audit | Storage that can't be edited |

## Privacy

Mask before saving. Keep only what you need, set how long, and be able to delete one person's data everywhere: chats, memory, cache and traces.

## What goes wrong

- Copying customer data into the search index
- No agent version saved, so you can't explain an old decision
- Marking a request "done" when only a link was sent

> **Say:** "The main records are request, decision, approval and action. Every action has a unique key, so a retry never pays twice."
