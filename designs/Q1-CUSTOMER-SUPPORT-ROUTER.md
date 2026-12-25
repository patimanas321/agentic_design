# Q1: Customer Support Router

## 1. Ask / Question

**Problem**: Incoming support tickets (email, chat, forms) need to be triaged. Some can be answered from the FAQ, some need a specific team, and some involve refunds or disputes.

**Goal**: Build a system that:
- Resolves simple FAQ questions automatically
- Routes everything else to the right team
- Refunds automatically only when it is safe to do so
- Keeps model cost low
- Keeps a full audit trail

---

## 2. Clarifying Questions

| Q | Answer |
|---|--------|
| **Q2.1**: What are the input channels? | Email, chat widget, support form |
| **Q2.2**: How many issue categories? | 15-20 (refund, bug, feature, billing, password reset, etc.) |
| **Q2.3**: Is the resolution path deterministic? | Mixed: refund (yes), bug (no), feature (yes), billing (mixed) |
| **Q2.4**: Do we have a knowledge base? | Yes, 200+ FAQ articles covering ~60% of questions |
| **Q2.5**: Cost of an error? | Medium ($50-200 per error) |
| **Q2.6**: Are judgment calls needed? | Yes (refund exceptions, escalations, complex bugs) |
| **Q2.7**: SLA? | FAQ: immediate, routing: < 5 min, escalation: < 15 min |
| **Q2.8**: Volume? | 10K-50K tickets/month, with real peaks of 500 tickets/second |
| **Q2.9**: Which cloud? | Azure |
| **Q2.10**: What does the cost limit cover? | Model/API cost only, not infrastructure |
| **Q2.11**: What can be refunded without a human? | Only in-policy refunds up to $200. Every exception goes to a human |
| **Q2.12**: Will there be a chatbot? | Yes, in a later phase (phase 2). It reuses the customer support agent |

---

## 3. Requirements

### Functional Requirements

| ID | Requirement | Success Metric |
|----|-------------|----------------|
| **F1** | Parse tickets from email, chat and forms | 100% parse success on valid input |
| **F2** | Classify ticket intent into predefined categories | ≥ 90% accuracy vs manual review |
| **F3** | Search the FAQ and match relevant articles | ≥ 85% match accuracy |
| **F4** | Auto-resolve FAQ matches without a human | 20-30% auto-resolution rate |
| **F5** | Route non-FAQ tickets to the correct team queue | ≥ 95% routing accuracy |
| **F6** | Assess edge cases and recommend an action | ≥ 85% reviewer agreement on reasoning |
| **F7** | Auto-approve in-policy refunds up to $200; send exceptions to a human | 95%+ of qualifying refunds approved in < 2s |

### Technical Requirements

| ID | Requirement | Success Metric |
|----|-------------|----------------|
| **T1** | Audit trail for every decision | 100% of decisions logged with reasoning |
| **T2** | Prevent spam, XSS and PII leakage | Zero security breaches in audit |
| **T3** | Meet response SLAs | P99 < 2s FAQ, < 60s routing |
| **T4** | Keep model cost low per ticket | ≤ $0.001 per ticket (model/API only) |
| **T5** | Track cost per customer session or chat conversation | Average session (multi-ticket) or conversation ≤ $0.005 |
| **T6** | Survive peak load | No ticket lost at 500 tickets/second |

---

## 4. The Plan: Agents & Workflows

### Agents

| Agent | What it does | Requirements |
|-------|--------------|--------------|
| **AG1 - CUSTOMER-SUPPORT** | The only agent that talks to customers. Classifies tickets, searches the FAQ and drafts replies. Powers the chatbot in phase 2 | F2, F3, F4 |
| **AG2 - REFUND-ESCALATION-JUDGE** | Internal only. Reads a refund or dispute, gathers policy and history, recommends approve or escalate, and summarizes the case for the human | F6, F7 |

### Workflows

| Workflow | What it does | Requirements |
|----------|--------------|--------------|
| **WF1 - TICKET-PARSING-EXTRACTION** | Turns any channel's input into one clean ticket and has AG1 classify it | F1, F2, T2 |
| **WF2 - TICKET-ROUTING-DISPATCH** | Sends the ticket to AG1, AG2 or a team queue, and enforces the FAQ and refund rules | F4, F5, F7 |
| **WF3 - RESPONSE-DELIVERY-NOTIFICATION** | Sends the reply and records the audit trail and cost | T1, T2, T5 |

T3, T4 and T6 cut across all of these and are covered in the LLD cost section and the HLD.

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

| Executor | Input | Output | Logic |
|----------|-------|--------|-------|
| **parse_executor** | Raw email, chat or form | Ticket | Code only: normalize, strip markup, limit size, resolve sender to `customer_id`; unreadable input takes the `standard` route |
| **classify_executor** | Ticket | ClassifiedTicket | Runs AG1 once, with the classification skill, structured output and tools switched off |

**Classification skill**

The category definitions, route rules and examples live in one versioned MAF [Agent Skill](https://learn.microsoft.com/en-us/agent-framework/agents/skills):

```
skills/ticket-classification/
└── SKILL.md    # categories, route rules, examples
```

| Used by | How the skill is loaded |
|---------|-------------------------|
| **classify_executor** | Reads `SKILL.md` and passes it as this run's instructions, so a ticket takes one model call |
| **Chatbot (phase 2)** | Through `SkillsProvider`, which loads the full text only when needed. `load_skill` asks for approval by default, so approve it automatically |

```python
result = await ag1.run(
    ticket.text,
    options={
        "instructions": skill_text,
        "tool_choice": "none",
        "response_format": Classification,
    },
)
```

**What it classifies**

| Field | Values | Used for |
|-------|--------|----------|
| `category` | One of 15-20, such as `password_reset`, `billing`, `refund`, `bug`, `feature_request`, `unclear` | Choosing the team queue |
| `route` | `faq`, `refund_or_dispute`, `standard` | Choosing the WF2 branch |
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

Blue is an agent, yellow is a gate in code, green is any other executor.

```python
wf2 = (
    WorkflowBuilder(start_executor=route)
    .add_switch_case_edge_group(route, [
        Case(condition=lambda t: t.route == "faq", target=faq_agent),
        Case(condition=lambda t: t.route == "refund_or_dispute", target=judge),
        Default(target=team_queue),
    ])
    .add_edge(faq_agent, faq_gate)
    .add_edge(faq_gate, team_queue)  # faq_gate yields the Resolution itself when it passes
    .add_edge(judge, refund_gate)
    .add_edge(refund_gate, issue_refund, condition=lambda t: t.auto_refund)
    .add_edge(refund_gate, team_queue, condition=lambda t: not t.auto_refund)
    .build()
)
```

Each agent node is a small executor that runs the agent and attaches its structured result to the ticket.

**The agents recommend; code decides.**

| Executor | Passes only if |
|----------|----------------|
| **faq_gate_executor** | AG1 says it answers the question, the cited article really came back from search above the relevance threshold, the customer is not enterprise tier, and sentiment is not negative |
| **refund_policy_gate_executor** | AG2 recommends approve, **and** code re-reads the order and confirms: in policy, amount ≤ $200, order belongs to this customer, not already refunded, no dispute, and the sender is verified |

| Executor | Logic |
|----------|-------|
| **route_executor** | Entry node; the switch-case edges route on the ticket's `route` |
| **issue_refund_executor** | Records intent, then refunds to the original payment method with `order_id` as the idempotency key |
| **team_queue_executor** | Maps category to a team queue, attaches any agent summary, prepares the acknowledgement |

A verified sender means an authenticated chat or form session, or an email that passes DMARC. Otherwise a spoofed email could trigger a refund.

The relevance threshold is tuned on labelled tickets. The model's own confidence score is not used to gate anything.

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
| **send_response_executor** | Redacts PII and sends by email or chat; keyed on `ticket_id` so a retry does not send twice |
| **audit_executor** | Writes route, agent reasoning, tool calls, gate results, tokens and cost; totals cost per customer session (24h window) |

Failed runs never reach `audit_executor`, so traces and the dead-letter queue cover them (6.4).

### 5.4 AG1 - CUSTOMER-SUPPORT

One agent with a short base persona. Each run adds its own instructions and output schema.

| Run | Instructions | Tools | Output |
|-----|--------------|-------|--------|
| **Classify** (WF1) | `ticket-classification` skill | Off | `{ category, route, sentiment, priority }` |
| **Answer FAQ** (WF2) | Answer only from retrieved articles. If they do not fully answer the question, say so | On | `{ answers_question: bool, article_id: str, reply: str, reasoning: str }` |

| Tool | Returns |
|------|---------|
| **search_faq**(query) | Top articles with relevance scores |
| **get_customer_context**() | Tier and open tickets |

**Phase 2: chatbot.** The chat widget talks to the same AG1 over several turns, with its session stored in Cosmos DB. In phase 1, chat messages are processed as ordinary tickets.

| Added for chat | Behavior |
|----------------|----------|
| **submit_refund_request**(order_id, reason) | Creates a ticket that goes through WF1, WF2 and WF3 like any other, so the same refund gate applies. AG1 itself cannot approve or pay |

`faq_gate_executor` sits in WF2, so it does **not** cover live chat replies. Grounding checks, PII redaction and handoff to a human must be designed for chat before phase 2 ships.

### 5.5 AG2 - REFUND-ESCALATION-JUDGE

| Tool | Returns |
|------|---------|
| **check_refund_policy**(order_id) | Eligibility, amount, policy clauses |
| **get_customer_history**() | Past tickets, refunds and disputes |

**Output**: `{ recommendation: "approve" | "escalate", order_id: str, reasoning: str, case_summary: str }`

**Instructions**: Never promise a refund. Recommend escalation for any exception or doubt. The agent has no tool that moves money and cannot deny a claim; a human does that.

**Both agents**: code fixes `customer_id` from the ticket or signed-in session, so the model cannot ask for another customer's data, even if the text tells it to. Their tools are read-only; the one exception is AG1's phase 2 request tool, which only creates a ticket.

### 5.6 Data Passed Between Nodes

```json
{
  "ticket_id": "TKT-001",
  "customer_id": "C-42",
  "channel": "email",
  "sender_verified": true,
  "text": "...",
  "category": "refund",
  "route": "refund_or_dispute",
  "sentiment": "neutral",
  "priority": "normal",
  "agent_result": {},
  "gate_result": {},
  "auto_refund": false,
  "usage": { "input_tokens": 0, "output_tokens": 0 }
}
```

### 5.7 Model Cost (T4, T5)

`gpt-6-luna`, Global Standard, East US 2: **$0.10 per 1M input tokens, $0.50 per 1M output** (Azure Retail Prices API, December 2026). GPT-4o mini is not used because it retires in April 2027.

Token counts are **estimates** to be replaced by measurements.

| Path | Model calls | Input / output tokens | Cost per ticket |
|------|-------------|-----------------------|-----------------|
| Standard (classify only) | 1 | 2,000 / 50 | $0.000225 |
| FAQ (classify + answer) | 3 | 5,100 / 410 | $0.000715 |
| Refund (classify + AG2) | 3 | 5,000 / 450 | $0.000725 |
| **Average** (60% FAQ, 15% refund, 25% standard) | **2.5** | **4,310 / 326** | **$0.00059** |

The classify estimate covers AG1's persona, its tool definitions (sent even when tools are off), the skill and the ticket.

- **T4**: every path is under $0.001. Reasoning tokens bill as output, so keep reasoning effort at its lowest and cap output tokens.
- **T5**: about six tickets per session fit under $0.005.
- **Monthly**: about $6 at 10K tickets and $30 at 50K.
- `gpt-5.4-nano` ($0.20 / $1.25) averages about $0.00127 on the same estimates, over T4.

---

## 6. HLD: High-Level Design

### 6.1 Deployment

```mermaid
graph TD
    IN["Email / Chat / Form"] --> API["Azure Functions<br/>intake"]
    API --> SB["Azure Service Bus<br/>chat queue, email/form queue"]
    SB --> ACA["Azure Container Apps<br/>MAF workers<br/>WF1, WF2, WF3, AG1, AG2"]
    ACA --> AOAI["Azure OpenAI<br/>gpt-6-luna"]
    ACA --> SEARCH["Azure AI Search<br/>FAQ index"]
    ACA --> DB["Azure Cosmos DB<br/>tickets and audit"]
    ACA --> PAY["CRM, order and<br/>payment APIs"]
    ACA --> OUT["Azure Communication Services<br/>email, chat API"]
    ACA --> TEAM["Team queues<br/>human review"]
    ACA -.traces.-> MON["Application Insights"]
    DB -->|after 30 days| BLOB["Blob Storage"]
    CHAT["Chat widget<br/>phase 2"] -.-> BOT["Chat service<br/>AG1"]
    BOT -.-> AOAI
    BOT -.-> SEARCH
    BOT -.-> DB
    BOT -.->|refund request| SB
```

### 6.2 Where Each Component Runs

| Component | Runs in |
|-----------|---------|
| WF1, WF2, WF3 | One Container Apps image, run in-process per ticket |
| AG1 | Inside WF1 and WF2, in the same process; the skill ships in the same image |
| AG2 | Inside WF2, in the same process |
| Chat service (phase 2) | Separate Container App running AG1, so chat scales apart from the ticket workers |
| Models | Azure OpenAI deployment |
| Identity and secrets | Managed identity; Key Vault for third-party keys |

Workflows are short and never wait for a human: an escalation goes to a team queue and the run ends. Service Bus redelivery plus idempotent actions is enough for recovery. If we later want approval inside the workflow, move to the MAF Durable Extension.

### 6.3 Capacity at 500 Tickets per Second (T6)

**Model quota is the limit, not compute.** At 500 tickets/second the design needs about **139M tokens and 75,000 requests per minute**.

| `gpt-6-luna` Global Standard quota | Tokens/min | Requests/min | Sustained tickets/sec |
|------------------------------------|------------|--------------|-----------------------|
| Tier 1 default | 250K | 250 | ~1 |
| Tier 6 default | 15M | 15,000 | ~54 |

Real throughput will be somewhat lower, because rate limiting also counts the requested output tokens.

So the queue absorbs the peak and workers drain it at the quota rate:

| 60-second burst at 500/sec (30,000 tickets) | Time to drain |
|---------------------------------------------|---------------|
| Tier 1 | ~9 hours |
| Tier 6 | ~9 minutes |

- **No ticket is lost** (T6 is met).
- **T3 is not met during a burst** on default quota. See open risks.
- Chat is consumed before email and forms.
- Cap worker replicas to match the quota. More workers only produce `429` errors.
- Starting point: 2 replicas minimum, 10 maximum, 50 tickets in flight each. Confirm by load test.

### 6.4 Failure Handling

| Failure | Behavior |
|---------|----------|
| Model returns `429` or times out | Retry with backoff, then redeliver |
| Worker crashes | Service Bus redelivers; idempotency keys stop double refunds and replies |
| Message keeps failing | Dead-letter queue, audited and handled by a human |
| AI Search unavailable | FAQ tickets go to the team queue |
| Payment API unavailable | Retry; then team queue with the intent record attached |

### 6.5 Monitoring

| Signal | Alert when |
|--------|------------|
| Classification and routing accuracy (sampled review) | Below F2 / F5 targets |
| P99 latency by path | Above T3 |
| Oldest message age in each queue | Chat > 60s |
| Model cost per ticket | > $0.001 |
| Auto-refunds per hour and per customer | Unusual spike |
| Dead-letter count | > 0 |

---

## 7. Open Risks

| Risk | Impact | Options |
|------|--------|---------|
| 500/sec is about 9x the highest default quota | T3 fails during peaks | Request a quota increase; buy provisioned throughput (check against T4); or relax T3 during bursts |
| Ticket classification and chat share AG1 | A persona change made for chat can shift classification accuracy (F2) | Re-run a labelled ticket set on every change to AG1 or the skill |
| Three model calls in sequence on the FAQ and refund paths | P99 < 2s (T3, F7) may not be achievable | Load test early; if it fails, search before calling AG1, or check in-policy refunds in code before AG2 |
| Phase 2 chat shares the model quota with tickets and is not sized or costed | Chat and tickets can slow each other down | Separate deployment and quota for chat; measure cost per conversation (T5) |
| Token counts and ticket mix are estimates | Cost may differ | Measure on real tickets |
| 500/sec is large next to 50K/month (100 seconds of peak equals a month) | May pay for capacity that is rarely used | Confirm how long peaks last |
