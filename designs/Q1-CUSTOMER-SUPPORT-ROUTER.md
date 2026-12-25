# Q1: Customer Support Router

## 1. Ask / Question

Triage support tickets from email, chat and forms: answer simple FAQs, route the rest to the right team, and refund automatically only when safe, at low cost and with a full audit trail.

---

## 2. Clarifying Questions

| Q | Answer |
|---|--------|
| Input channels? | Email, chat widget, support form |
| Issue categories? | 15-20 |
| Deterministic resolution? | Mixed: refund and feature (yes), bug (no), billing (mixed) |
| Knowledge base? | 200+ FAQ articles covering ~60% of questions, kept in SharePoint |
| Cost of an error? | $50-200 |
| Judgment calls? | Refund exceptions, escalations, complex bugs |
| SLA? | FAQ immediate, routing < 5 min, escalation < 15 min |
| Volume? | 10K-50K tickets/month, peaks of 500/second |
| Cloud? | Azure |
| Hosting? | Agents: Microsoft Foundry hosted agents. Workflows: Azure Functions |
| Cost limit covers? | Model/API cost only |
| Refunds without a human? | Only in-policy, up to $200 |
| Chatbot? | Phase 2, reusing the customer support agent |

---

## 3. Requirements

### Functional

| ID | Requirement | Success Metric |
|----|-------------|----------------|
| **F1** | Parse tickets from email, chat and forms | 100% parse success on valid input |
| **F2** | Classify ticket intent | ≥ 90% accuracy vs manual review |
| **F3** | Match FAQ articles | ≥ 85% match accuracy |
| **F4** | Auto-resolve FAQ tickets | 20-30% auto-resolution rate |
| **F5** | Route other tickets to the right team | ≥ 95% routing accuracy |
| **F6** | Assess edge cases and recommend an action | ≥ 85% reviewer agreement |
| **F7** | Auto-approve in-policy refunds up to $200; exceptions go to a human | 95%+ of qualifying refunds in < 2s |
| **F8** | Keep FAQ search in step with SharePoint | Adds, edits and deletes searchable within 1 hour |

### Technical

| ID | Requirement | Success Metric |
|----|-------------|----------------|
| **T1** | Audit every decision | 100% logged with reasoning |
| **T2** | Prevent spam, XSS and PII leakage | Zero security breaches |
| **T3** | Meet response SLAs | P99 < 2s FAQ, < 60s routing |
| **T4** | Low model cost | ≤ $0.001 per ticket |
| **T5** | Track cost per customer session or conversation | ≤ $0.005 average |
| **T6** | Survive peak load | No ticket lost at 500/second |

---

## 4. The Plan: Agents & Workflows

### Agents

| Agent | What it does | Requirements |
|-------|--------------|--------------|
| **AG1 - CUSTOMER-SUPPORT** | The only customer-facing agent: classifies tickets and answers FAQs | F2, F3, F4 |
| **AG2 - REFUND-ESCALATION-JUDGE** | Internal: assesses refunds and disputes, summarizes cases for humans | F6, F7 |

### Workflows

| Workflow | What it does | Requirements |
|----------|--------------|--------------|
| **WF1 - TICKET-PARSING-EXTRACTION** | Parses and classifies tickets | F1, F2, T2 |
| **WF2 - TICKET-ROUTING-DISPATCH** | Routes tickets and enforces FAQ and refund rules | F4, F5, F7 |
| **WF3 - RESPONSE-DELIVERY-NOTIFICATION** | Sends replies and records the audit trail | T1, T2, T5 |

---

## 5. LLD: Low-Level Design

### 5.1 WF1 - TICKET-PARSING-EXTRACTION

Turns a raw email, chat message or form into one clean ticket, identifies the customer and classifies the request, so WF2 knows where to send it.

```mermaid
flowchart TD
    IN([Email / Chat / Form]) --> PARSE["parse_executor<br/>+ CRM lookup"]
    PARSE -->|Ticket| CLASSIFY["AG1 - CUSTOMER-SUPPORT<br/>classify_executor<br/>+ classification skill"]
    CLASSIFY --> OUT([ClassifiedTicket])

    classDef agent fill:#bbdefb,stroke:#1565c0,color:#000
    classDef exec fill:#c8e6c9,stroke:#2e7d32,color:#000
    class CLASSIFY agent
    class PARSE exec
```

| Executor | Logic |
|----------|-------|
| **parse_executor** | Code only: clean, limit size, find `customer_id`; unreadable input takes the `standard` route |
| **classify_executor** | Calls AG1 in `classify` mode: tools off, using its `ticket-classification` skill (categories, route rules, examples) |

**What it classifies**

| Field | Values | Used for |
|-------|--------|----------|
| `category` | 15-20, such as `billing`, `refund`, `bug`, `unclear` | Team queue |
| `route` | `faq`, `refund_or_dispute`, `standard` | WF2 branch |
| `sentiment` | `positive`, `neutral`, `negative` | FAQ gate |
| `priority` | `low`, `normal`, `high` | Queue order |

**Examples**

| Ticket says | category | route | sentiment | priority |
|-------------|----------|-------|-----------|----------|
| "How do I reset my password?" | `password_reset` | `faq` | neutral | low |
| "I want a refund for order 1234" | `refund` | `refund_or_dispute` | neutral | normal |
| "I was charged twice and nobody is replying!" | `billing` | `refund_or_dispute` | negative | high |
| "The app crashes when I upload a photo" | `bug` | `standard` | negative | normal |
| "Could you add dark mode?" | `feature_request` | `standard` | positive | low |
| "It's not working, help" | `unclear` | `standard` | neutral | normal |

### 5.2 WF2 - TICKET-ROUTING-DISPATCH

Sends each classified ticket to AG1, AG2 or a team queue, and checks the agent's result in code before any FAQ answer is accepted or any refund is paid.

```mermaid
flowchart TD
    IN([ClassifiedTicket]) --> ROUTE[route_executor]

    ROUTE -->|faq| AG1["AG1 - CUSTOMER-SUPPORT"]
    ROUTE -->|standard| TQ
    ROUTE -->|refund_or_dispute| AG2["AG2 - REFUND-ESCALATION-JUDGE"]

    AG1 --> FG{{faq_gate_executor}}
    AG2 --> RG{{refund_policy_gate_executor}}

    FG -->|fails| TQ[team_queue_executor]
    RG -->|fails| TQ
    RG -->|passes| PAY[issue_refund_executor]

    FG -->|passes| RES([Resolution])
    TQ --> RES
    PAY --> RES

    classDef agent fill:#bbdefb,stroke:#1565c0,color:#000
    classDef gate fill:#fff9c4,stroke:#f57f17,color:#000
    classDef exec fill:#c8e6c9,stroke:#2e7d32,color:#000
    class AG1,AG2 agent
    class FG,RG gate
    class ROUTE,TQ,PAY exec
```

| Executor | Logic |
|----------|-------|
| **faq_gate_executor** | Passes if AG1 says it answers the question, the cited article is in the `search_faq` output returned with the response and scores above the threshold, the customer is not enterprise and sentiment is not negative |
| **refund_policy_gate_executor** | Passes if AG2 recommends approve **and** code confirms: in policy, ≤ $200, customer's own order, not already refunded, no dispute, verified sender (signed-in session or DMARC pass) |
| **issue_refund_executor** | Refunds to the original payment method, once per `order_id` |
| **team_queue_executor** | Queues by category, attaches the agent summary, sends an acknowledgement |

### 5.3 WF3 - RESPONSE-DELIVERY-NOTIFICATION

Sends the answer or acknowledgement to the customer, then records what was decided, why, and what it cost.

```mermaid
flowchart TD
    IN([Resolution]) --> SEND["send_response_executor<br/>+ email or chat delivery"]
    SEND --> AUDIT["audit_executor<br/>+ Cosmos DB"]
    AUDIT --> OUT([AuditRecord])

    classDef exec fill:#c8e6c9,stroke:#2e7d32,color:#000
    class SEND,AUDIT exec
```

| Executor | Logic |
|----------|-------|
| **send_response_executor** | Redacts PII and sends once per `ticket_id` |
| **audit_executor** | Records decisions, reasoning, tool calls, tokens and cost |

### 5.4 AG1 - CUSTOMER-SUPPORT

The caller sends only a `mode`, the ticket and the `customer_id`. A `parse_input` hook inside the hosted agent picks the instructions, tools and output for that mode, and ignores instructions sent by the caller.

| Mode | Instructions | Tools | Output |
|------|--------------|-------|--------|
| **classify** (WF1) | `ticket-classification` skill | Off | `{ category, route, sentiment, priority }` |
| **faq** (WF2) | Answer only from retrieved articles | `search_faq`, `get_customer_context` | `{ answers_question, article_id, reply, reasoning }` |

**Phase 2 chatbot:** a chat mode on the same AG1. A backend function sets `customer_id`, and Foundry keeps the conversation history. The extra tool `submit_refund_request` creates a ticket that passes the same refund gate.

### 5.5 AG2 - REFUND-ESCALATION-JUDGE

| Tools | Output |
|-------|--------|
| `check_refund_policy`, `get_customer_history` | `{ recommendation: "approve" \| "escalate", order_id, reasoning, case_summary }` |

It recommends only: it cannot pay or deny, and escalates any exception or doubt.

**Both agents:** `customer_id` comes from the calling function, never from the model. Only our functions have access to call them.

### 5.6 FAQ Document Processing Pipeline

A managed Azure AI Search indexer keeps the FAQ index in step with SharePoint (F8). It is not a MAF workflow and needs no custom code.

```mermaid
flowchart TD
    SP([SharePoint FAQ library]) --> READ["SharePoint indexer<br/>new, changed, deleted"]
    READ --> SPLIT["Text Split skill<br/>chunking"]
    SPLIT --> EMBED["Embedding skill<br/>text-embedding-3-small"]
    EMBED --> INDEX([FAQ index])

    classDef managed fill:#eeeeee,stroke:#616161,color:#000
    class READ,SPLIT,EMBED managed
```

| Part | Setting |
|------|---------|
| **Source** | A dedicated library holding only published, customer-safe articles |
| **Access** | `Sites.Selected` permission with a federated credential (no stored secret) |
| **Schedule** | Every 30 minutes |
| **Chunking** | About 2,000 characters with 200 overlap, to be tuned |
| **Index fields** | `chunk_id`, `article_id`, `title`, `content`, `content_vector`, `url` |
| **Query** | `search_faq` runs a vector search and returns the top 3 chunks with scores |

- No semantic ranker to start: at $0.001 per query it would use the whole T4 budget.
- Embedding cost is negligible: $0.02 per 1M tokens.

### 5.7 Model Cost (T4, T5)

`gpt-6-luna`: $0.10 per 1M input tokens, $0.50 per 1M output. Token counts are estimates.

| Path | Calls | Input / output tokens | Cost per ticket |
|------|-------|-----------------------|-----------------|
| Standard | 1 | 2,000 / 50 | $0.000225 |
| FAQ | 3 | 5,100 / 410 | $0.000715 |
| Refund | 3 | 5,000 / 450 | $0.000725 |
| **Average** (25% / 60% / 15%) | **2.5** | **4,310 / 326** | **$0.00059** |

About $30 a month at 50K tickets.

---

## 6. HLD: High-Level Design

### 6.1 Deployment

```mermaid
flowchart TD
    CH([Email / Chat / Form]) --> API["Azure Functions<br/>intake"]
    API --> SB["Azure Service Bus<br/>queues"]
    SB --> FN["Azure Function App<br/>WF1, WF2, WF3"]

    BOT["Chat function<br/>phase 2"] -.-> AGENTS
    FN --> AGENTS

    subgraph AGENTS ["Foundry hosted agents"]
        AG1["AG1 - CUSTOMER-SUPPORT"]
        AG2["AG2 - REFUND-ESCALATION-JUDGE"]
    end

    SP([SharePoint FAQ library]) -->|indexer| AI
    AGENTS --> AI
    FN --> DATA
    FN --> BIZ
    AGENTS -->|read only| BIZ

    subgraph AI ["AI"]
        AOAI["Azure OpenAI"]
        SEARCH["Azure AI Search"]
    end

    subgraph DATA ["Data and monitoring"]
        DB["Cosmos DB<br/>Blob after 30 days"]
        MON["Application Insights"]
    end

    subgraph BIZ ["Business systems"]
        API2["CRM, order, payment"]
        OUT["Communication Services"]
        TEAM["Team queues"]
    end

    classDef agent fill:#bbdefb,stroke:#1565c0,color:#000
    classDef exec fill:#c8e6c9,stroke:#2e7d32,color:#000
    classDef managed fill:#eeeeee,stroke:#616161,color:#000
    class AG1,AG2 agent
    class API,FN,BOT exec
    class SB,AOAI,SEARCH,DB,MON,API2,OUT,TEAM managed
    style AGENTS fill:#fafafa,stroke:#1565c0,color:#000
    style AI fill:#fafafa,stroke:#bdbdbd,color:#000
    style DATA fill:#fafafa,stroke:#bdbdbd,color:#000
    style BIZ fill:#fafafa,stroke:#bdbdbd,color:#000
```

Blue is an agent, green is our code, grey is a managed service.

| Component | Hosted as |
|-----------|-----------|
| WF1, WF2, WF3 | One Function App; a Service Bus trigger runs the MAF workflows for each ticket |
| AG1, AG2 | Foundry hosted agents, called over the Responses protocol |

**Sessions:** reuse a pool of agent sessions. A call without a session ID starts a new sandbox that stays up for at least 2 minutes, which at full model quota would exceed the 5,000 concurrent limit (East US 2). Because sessions are shared, agents keep no customer data in memory or files.

### 6.2 Capacity at 500 Tickets per Second (T6)

Model quota is the limit: the peak needs about 139M tokens per minute.

| `gpt-6-luna` default quota | Tokens/min | Tickets/sec | Time to clear a 60s peak |
|----------------------------|------------|-------------|--------------------------|
| Tier 1 | 250K | ~1 | ~9 hours |
| Tier 6 | 15M | ~54 | ~9 minutes |

Queues hold the peak, so no ticket is lost, but T3 is missed during it. Chat is served first, and workers are capped to the quota.

Hosted agents add a second limit: 350 Responses requests per second. At 1.75 agent calls per ticket, that is about 200 tickets per second, so 500 also needs that limit raised. Don't use the Invocations protocol, which allows 30.

### 6.3 Failure Handling

| Failure | Behavior |
|---------|----------|
| Model or agent throttled, timed out or out of sessions | Retry, then redeliver |
| Worker crash | Redeliver; no double refunds or replies |
| Repeated failure | Dead-letter queue, then a human |
| AI Search or payment API down | Team queue |

### 6.4 Monitoring

Alert on: accuracy below F2/F5, latency above T3, chat queue older than 60s, cost above $0.001 per ticket, refund spikes, any dead-lettered message, a failed or overdue indexer run.

---

## 7. Open Risks

| Risk | Next step |
|------|-----------|
| 500/sec is about 9x the highest default quota | Raise quota, buy provisioned throughput, or relax T3 during peaks |
| Three model calls, plus agent hops and cold starts, may miss P99 < 2s | Load test early |
| Hosted agent sessions are billed by vCPU and memory, including idle time | Estimate the cost (outside T4, which covers model cost only) |
| MAF hosting packages are release candidates | Pin versions |
| Changing AG1 for chat may affect classification | Re-test with labelled tickets |
| Phase 2 chat has no safety checks, sizing or cost estimate yet | Design before shipping |
| Token counts and ticket mix are estimates | Measure on real tickets |
| SharePoint indexer does not work with Entra Conditional Access, and connects over public endpoints only | Check the tenant first; if blocked, build custom ingestion |
| Peak duration is unknown | Confirm before paying for capacity |
