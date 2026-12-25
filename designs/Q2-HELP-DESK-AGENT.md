# Q2: Help Desk Agent

## 1. Ask / Question

Resolve common IT requests for employees (password, software, access, how-to) quickly and without IT staff where safe, and hand complex issues to IT with the groundwork done.

---

## 2. Clarifying Questions

| Q | Answer |
|---|--------|
| Channels? | Microsoft Teams chat, email, self-service portal |
| Identity system? | Microsoft Entra ID, with Entra Agent ID for agents |
| Ticketing? | ServiceNow |
| Resolve without IT staff? | Knowledge answers, password reset and unlock, pre-approved software, access after manager or owner approval |
| Knowledge base? | SharePoint |
| Size? | 100,000+ employees |
| Request volume? | 100,000 a month, peak 10/second (**assumed**) |
| Cloud and hosting? | Azure. Agents: Foundry hosted agents. Workflows: Azure Functions |

---

## 3. Requirements

### Functional

| ID | Requirement | Success Metric |
|----|-------------|----------------|
| **F1** | Accept requests from Teams, email and portal | Every request gets a ServiceNow record |
| **F2** | Classify the request | ≥ 90% accuracy |
| **F3** | Answer how-to questions from IT articles | ≥ 85% match accuracy |
| **F4** | Reset and unlock through self-service only | No password ever requested or stored |
| **F5** | Get pre-approved software installed | Request needs no IT staff |
| **F6** | Get access after manager or owner approval | No access without an approval |
| **F7** | Escalate to IT with a summary | ≥ 85% of summaries rated useful by IT |
| **F8** | Resolve without IT staff | ≥ 40% of requests |
| **F9** | Keep articles and catalog current | Changes searchable within 1 hour |

### Technical

| ID | Requirement | Success Metric |
|----|-------------|----------------|
| **T1** | Audit every decision | 100% logged |
| **T2** | Least privilege | No agent can change users, groups or roles |
| **T3** | Fast first response | P95 < 5s in Teams, < 5 min for email and portal |
| **T4** | Low model cost | ≤ $0.01 per request (**proposed**) |
| **T5** | Survive peaks | No request lost at 10/second |

---

## 4. The Plan: Agents & Workflows

### Agents

| Agent | What it does | Requirements |
|-------|--------------|--------------|
| **AG1 - EMPLOYEE-SUPPORT** | The only employee-facing agent: classifies, answers, points to reset and request pages, opens tickets | F2, F3, F4, F5, F6 |
| **AG2 - IT-TRIAGE** | Internal: investigates escalations and writes the summary for IT staff | F7 |

### Workflows

| Workflow | What it does | Requirements |
|----------|--------------|--------------|
| **WF1 - REQUEST-INTAKE-CLASSIFICATION** | Parses and classifies email and portal requests | F1, F2 |
| **WF2 - REQUEST-RESOLUTION-DISPATCH** | Resolves or escalates each request | F3, F4, F5, F6, F7 |
| **WF3 - RESPONSE-DELIVERY-LOGGING** | Replies and records the outcome | F1, F8, T1 |

Teams chats go straight to AG1. A ticket opened from chat enters WF2.

---

## 5. LLD: Low-Level Design

### Who makes changes

Our system changes nothing in the directory. It sends the employee to the Microsoft service that owns the action.

| Need | Done by | Approval |
|------|---------|----------|
| Password reset, unlock | Entra self-service password reset | Employee's registered sign-in methods |
| Pre-approved software | Entra access package → group → Intune installs | Automatic |
| Access | Entra access package | Manager or resource owner |

The employee submits the access package request themselves from a link, so its approval policy always applies.

### 5.1 WF1 - REQUEST-INTAKE-CLASSIFICATION

Turns an email or portal request into a clean request, identifies the employee and classifies it.

```mermaid
flowchart TD
    IN([Email / Portal]) --> PARSE["parse_executor<br/>+ Entra user lookup"]
    PARSE -->|Request| CLASSIFY["AG1 - EMPLOYEE-SUPPORT<br/>classify_executor<br/>+ classification skill"]
    CLASSIFY --> OUT([ClassifiedRequest])

    classDef agent fill:#bbdefb,stroke:#1565c0,color:#000
    classDef exec fill:#c8e6c9,stroke:#2e7d32,color:#000
    class CLASSIFY agent
    class PARSE exec
```

| Executor | Logic |
|----------|-------|
| **parse_executor** | Code only: clean, remove anything that looks like a password, find the employee; unverified senders are escalated |
| **classify_executor** | Calls AG1 in `classify` mode: tools off, using the `it-request-classification` skill |

**What it classifies**

| Field | Values | Used for |
|-------|--------|----------|
| `category` | `password`, `software`, `access`, `hardware`, `network`, `how_to`, `security`, `unclear` | IT assignment group |
| `route` | `knowledge`, `password`, `catalog`, `escalate` | WF2 branch |
| `priority` | `low`, `normal`, `high` | Queue order |

**Examples**

| Request says | category | route | priority |
|--------------|----------|-------|----------|
| "I forgot my password" | `password` | `password` | normal |
| "How do I connect to the VPN?" | `how_to` | `knowledge` | normal |
| "I need Visio" | `software` | `catalog` | low |
| "Can I get access to the finance reports?" | `access` | `catalog` | normal |
| "My laptop won't turn on" | `hardware` | `escalate` | high |
| "I clicked a strange link and entered my password" | `security` | `escalate` | high |

### 5.2 WF2 - REQUEST-RESOLUTION-DISPATCH

Resolves the request with an answer or a link where possible, and otherwise has AG2 prepare it for IT.

```mermaid
flowchart TD
    IN([ClassifiedRequest]) --> ROUTE[route_executor]

    ROUTE -->|password| PW[password_link_executor]
    ROUTE -->|knowledge, catalog| AG1["AG1 - EMPLOYEE-SUPPORT"]
    ROUTE -->|escalate| AG2["AG2 - IT-TRIAGE"]

    AG1 --> GATE{{reply_gate_executor}}
    GATE -->|fails| AG2
    AG2 --> ASSIGN[assign_incident_executor]

    PW --> RES([Resolution])
    GATE -->|passes| RES
    ASSIGN --> RES

    classDef agent fill:#bbdefb,stroke:#1565c0,color:#000
    classDef gate fill:#fff9c4,stroke:#f57f17,color:#000
    classDef exec fill:#c8e6c9,stroke:#2e7d32,color:#000
    class AG1,AG2 agent
    class GATE gate
    class ROUTE,PW,ASSIGN exec
```

| Executor | Logic |
|----------|-------|
| **password_link_executor** | Sends the self-service reset link; no model call |
| **reply_gate_executor** | Passes if AG1 says it answered, the cited article or catalog item is in the returned search results above the threshold, and every link is on the approved list |
| **assign_incident_executor** | Creates or updates the ServiceNow incident with AG2's summary and maps category to an IT group |

### 5.3 WF3 - RESPONSE-DELIVERY-LOGGING

Tells the employee the outcome and records it.

```mermaid
flowchart TD
    IN([Resolution]) --> SEND["send_reply_executor<br/>+ email, Teams or portal"]
    SEND --> RECORD["record_executor<br/>+ ServiceNow and Cosmos DB"]
    RECORD --> OUT([AuditRecord])

    classDef exec fill:#c8e6c9,stroke:#2e7d32,color:#000
    class SEND,RECORD exec
```

| Executor | Logic |
|----------|-------|
| **send_reply_executor** | Sends once per request ID |
| **record_executor** | Records resolution, whether IT staff were needed (F8), tool calls, tokens and cost |

### 5.4 AG1 - EMPLOYEE-SUPPORT

| Mode | Used by | Tools | Output |
|------|---------|-------|--------|
| **classify** | WF1 | Off | `{ category, route, priority }` |
| **answer** | WF2 | `search_it_knowledge`, `search_catalog` | `{ answered, source_id, reply, reasoning }` |
| **chat** | Teams | The two searches, `get_my_tickets`, `create_ticket` | Conversation |

- Never asks for a password. Sends the reset page instead.
- Gives only links that come from the catalog or the approved list. In chat, where no WF2 gate runs, agent middleware enforces this and removes pasted passwords before storage.
- The employee's ID comes from the channel sign-in, never from the message text.

### 5.5 AG2 - IT-TRIAGE

| Tools (all read-only) | Output |
|-----------------------|--------|
| `get_user_devices`, `get_sign_in_activity`, `search_incidents`, `get_service_health` | `{ summary, likely_cause, suggested_steps, priority }` |

It is an agent because what it checks next depends on what it finds. It takes no action and never talks to the employee.

### Agent permissions (T2)

| Identity | Allowed |
|----------|---------|
| AG1 | Read the search indexes; create and read the employee's own ServiceNow tickets |
| AG2 | Read devices, sign-in activity, service health and incidents |
| Function App | Read user profiles; create and update incidents; send replies |

### 5.6 Knowledge and Catalog Pipeline

A timer-triggered function keeps both search indexes in step with SharePoint (F9). Q1's managed SharePoint indexer does not work with Conditional Access, which a tenant this size very likely uses.

```mermaid
flowchart TD
    SP([SharePoint articles and catalog list]) --> DELTA["Read changes and deletions<br/>Graph delta query"]
    DELTA --> CHUNK["Chunk"]
    CHUNK --> EMBED["Embed<br/>text-embedding-3-small"]
    EMBED --> INDEX([Search indexes])

    classDef exec fill:#c8e6c9,stroke:#2e7d32,color:#000
    class DELTA,CHUNK,EMBED exec
```

| Index | Holds |
|-------|-------|
| `it-knowledge` | Articles from one library that all employees may read |
| `it-catalog` | Software and access items: name, description, access package link, approver |

Runs every 30 minutes. Vector search only.

### 5.7 Model Cost (T4)

`gpt-6-luna`: $0.10 per 1M input tokens, $0.50 per 1M output. Token counts and mix are estimates.

| Step | Calls | Input / output tokens | Cost |
|------|-------|-----------------------|------|
| Classify | 1 | 2,000 / 50 | $0.000225 |
| AG1 answer | 2 | 3,100 / 360 | $0.00049 |
| Teams conversation (4 turns) | 8 | 20,000 / 1,200 | $0.0026 |
| AG2 triage | 4 | 12,000 / 800 | $0.0016 |

With 60% Teams, 40% email or portal and 35% escalated, the average is about **$0.0023 per request**, or $235 a month.

---

## 6. HLD: High-Level Design

### 6.1 Deployment

```mermaid
flowchart TD
    MAIL([Email / Portal]) --> INTAKE["Azure Functions<br/>intake"]
    INTAKE --> SB["Azure Service Bus<br/>queues"]
    SB --> FN["Azure Function App<br/>WF1, WF2, WF3"]
    TEAMS([Teams chat]) --> AGENTS
    FN --> AGENTS
    AGENTS -->|ticket from chat| SB

    subgraph AGENTS ["Foundry hosted agents"]
        AG1["AG1 - EMPLOYEE-SUPPORT"]
        AG2["AG2 - IT-TRIAGE"]
    end

    SP([SharePoint]) --> SYNC["Sync function"]
    SYNC --> AI
    AGENTS --> AI
    AGENTS --> SYS
    FN --> SYS
    FN --> DATA

    subgraph AI ["AI"]
        AOAI["Azure OpenAI"]
        SEARCH["Azure AI Search"]
    end

    subgraph SYS ["IT systems"]
        SNOW["ServiceNow"]
        ENTRA["Entra ID and Intune"]
        COMM["Email"]
    end

    subgraph DATA ["Data and monitoring"]
        DB["Cosmos DB"]
        MON["Application Insights"]
    end

    classDef agent fill:#bbdefb,stroke:#1565c0,color:#000
    classDef exec fill:#c8e6c9,stroke:#2e7d32,color:#000
    classDef managed fill:#eeeeee,stroke:#616161,color:#000
    class AG1,AG2 agent
    class INTAKE,FN,SYNC exec
    class SB,AOAI,SEARCH,SNOW,ENTRA,COMM,DB,MON managed
    style AGENTS fill:#fafafa,stroke:#1565c0,color:#000
    style AI fill:#fafafa,stroke:#bdbdbd,color:#000
    style SYS fill:#fafafa,stroke:#bdbdbd,color:#000
    style DATA fill:#fafafa,stroke:#bdbdbd,color:#000
```

Blue is an agent, green is our code, grey is a managed service.

| Component | Hosted as |
|-----------|-----------|
| WF1, WF2, WF3 | One Function App |
| AG1, AG2 | Foundry hosted agents; AG1 also published to Teams |
| Sync pipeline | Timer-triggered function |

**Sessions:** set the idle timeout to 2 minutes. At 6 new chats a second lasting 5 minutes, the 15-minute default needs about 7,200 sessions, over the 5,000 limit (East US 2); 2 minutes needs about 2,500. Workflow calls reuse a session pool.

### 6.2 Capacity at 10 Requests per Second (T5)

About 19,000 tokens per request, so the peak needs about 11M tokens per minute.

| `gpt-6-luna` default quota | Tokens/min | Requests/sec |
|----------------------------|------------|--------------|
| Tier 1 | 250K | ~0.2 |
| Tier 4 | 7M | ~6 |
| Tier 6 | 15M | ~13 |

The peak needs Tier 6 or a quota increase. Email and portal requests wait in the queue; Teams chats are throttled first, so tell the user and offer a ticket.

### 6.3 Failure Handling

| Failure | Behavior |
|---------|----------|
| Model or agent throttled or out of sessions | Retry; email and portal redeliver |
| Worker crash | Redeliver; no duplicate tickets or replies |
| Repeated failure | Dead-letter queue, then IT staff |
| Search or agent down | Open a ServiceNow incident |
| ServiceNow down | Keep the request queued |

### 6.4 Monitoring

Alert on: resolved-without-IT below 40%, classification below 90%, Teams latency above 5s, cost above $0.01 per request, security-category spikes, dead-lettered messages, overdue sync.

---

## 7. Open Risks

| Risk | Next step |
|------|-----------|
| How a Teams user's identity reaches AG1's tools is not yet verified | Prototype first; ticket creation depends on it |
| Access packages need Entra ID P2 or Governance licences, and one package per item | Confirm licensing and who maintains the catalog |
| 40% depends on catalog coverage and employees registered for password self-service | Check registration and top request types |
| Intune installs are not instant | Say so in the reply |
| Employees must click a link to submit a request | If unacceptable, submit on their behalf with their own delegated token |
| AG2's read permissions not confirmed for agent identities | Test the grants |
| Volume, peak and token counts are assumed | Replace with ServiceNow history and measurements |
