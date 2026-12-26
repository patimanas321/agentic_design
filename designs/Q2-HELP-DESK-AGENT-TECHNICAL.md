# Q2: Help Desk Agent - Technical Details

Implementation detail behind the [interview answer](./Q2-HELP-DESK-AGENT.md), which holds the requirements, guardrails, evaluation and feedback loop. IDs such as F2 and T4 refer to it.

---

## 1. Low-Level Design

### 1.1 WF1 - REQUEST-INTAKE-CLASSIFICATION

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
| **parse_executor** | Code only: clean, limit size, remove passwords, find the employee; unverified senders are escalated |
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

### 1.2 WF2 - REQUEST-RESOLUTION-DISPATCH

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

### 1.3 WF3 - RESPONSE-DELIVERY-LOGGING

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

### 1.4 Chat Function

A small Teams bot in Azure Functions sits between Teams and AG1.

```mermaid
flowchart TD
    T([Teams message]) --> V["Validate sign-in<br/>get employee ID"]
    V --> M["Limit size<br/>remove passwords"]
    M --> A["AG1 - EMPLOYEE-SUPPORT<br/>chat mode"]
    A --> R([Reply])

    classDef agent fill:#bbdefb,stroke:#1565c0,color:#000
    classDef exec fill:#c8e6c9,stroke:#2e7d32,color:#000
    class A agent
    class V,M exec
```

- **Passes the employee ID** to Foundry in the `x-ms-user-identity` header. AG1's tools read it from the request context, never from the message.
- **One session per employee,** so chats stay private.
- **Needs a custom role** with `UserIdentityImpersonation/action`; no built-in role includes it.

**Why not publish AG1 straight to Teams?** Foundry supports it, but its documentation does not say how the employee's ID reaches a Responses agent's tools. The function also removes passwords before Foundry stores the conversation.

### 1.5 AG1 - EMPLOYEE-SUPPORT

| Mode | Used by | Tools | Output |
|------|---------|-------|--------|
| **classify** | WF1 | Off | `{ category, route, priority }` |
| **answer** | WF2 | `search_it_knowledge`, `search_catalog` | `{ answered, source_id, reply, reasoning }` |
| **chat** | Teams | The two searches, `get_my_tickets`, `create_ticket` | Conversation |

- Never asks for a password. Sends the reset page instead.
- `create_ticket` opens a ServiceNow incident for the signed-in employee only, then queues it for AG2 through WF2.

### 1.6 AG2 - IT-TRIAGE

| Tools (all read-only) | Output |
|-----------------------|--------|
| `get_user_devices`, `get_sign_in_activity`, `search_incidents`, `get_service_health` | `{ summary, likely_cause, suggested_steps, priority }` |

It takes no action and never talks to the employee. The summary goes only to IT staff.

### 1.7 Permissions (T2)

| Identity | Allowed |
|----------|---------|
| AG1 | Read the search indexes; create and read the employee's own ServiceNow tickets |
| AG2 | Read devices, sign-in activity, service health and incidents |
| Function App | Call the agents; read user profiles; create and update incidents; send replies |

### 1.8 Guardrails in Detail

The six layers are in the [interview answer](./Q2-HELP-DESK-AGENT.md) and the [guide](../docs/08-guardrails.md). What is specific here:

| Point | Detail |
|-------|--------|
| **Passwords** | Local patterns remove them in `parse_executor` and the chat function, before any service sees them. Patterns can miss one, so AG1 also never asks |
| **Personal data** | Azure Language PII masks government IDs and card numbers. Names and work emails stay, because IT needs them |
| **Links** | Email and portal: `reply_gate_executor`. Chat has no workflow gate, so AG1's output middleware runs the same check |
| **Hidden instructions** | Past incidents contain text written by anyone. AG2's tools are custom, so call the Prompt Shields API on incident text before AG2 reads it |
| **Teams copy** | Teams keeps the original message, so ask the employee to delete it as well as change the password |

### 1.9 Knowledge and Catalog Pipeline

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

### 1.10 Model Cost (T4)

`gpt-6-luna`: $0.10 per 1M input tokens, $0.50 per 1M output. Token counts and mix are estimates.

| Step | Calls | Input / output tokens | Cost |
|------|-------|-----------------------|------|
| Classify | 1 | 2,000 / 50 | $0.000225 |
| AG1 answer | 2 | 3,100 / 360 | $0.00049 |
| Teams conversation (4 turns) | 8 | 20,000 / 1,200 | $0.0026 |
| AG2 triage | 4 | 12,000 / 800 | $0.0016 |

With 60% Teams, 40% email or portal and 35% escalated, the average is about **$0.0023 per request**, or $235 a month. If 60% are escalated (F8's minimum), it is about $0.0027.

**Hosting (outside T4):** a hosted agent with 0.5 CPU and 1 GB costs about $0.0615 an hour, including idle time.

| Part | Calculation | Per month |
|------|-------------|-----------|
| **Teams chats** | 60,000 × 7 minutes (5 of chat, 2 idle) | $430 |
| **Workflow calls** | One shared session per agent, always on: 2 × 730 hours | $90 |
| **Total** | | **$520** |

With the default 15 idle minutes, the chats alone would cost $1,230. This covers average load, so load test the size and count. Azure AI Search (Basic, 2 copies) adds $147. US list prices, December 2026.

---

## 2. High-Level Design

### 2.1 Deployment

```mermaid
flowchart TD
    MAIL([Email / Portal]) --> INTAKE["Azure Functions<br/>intake"]
    INTAKE --> SB["Azure Service Bus<br/>queues"]
    SB --> FN["Azure Function App<br/>WF1, WF2, WF3"]
    TEAMS([Teams chat]) --> BOT["Chat function"]
    BOT --> AGENTS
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
    class INTAKE,FN,SYNC,BOT exec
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
| Chat function | Teams bot in its own Function App, so workflow load cannot slow chat |
| AG1, AG2 | Foundry hosted agents, called over the Responses protocol |
| Sync pipeline | Timer-triggered function |

**Sessions:** set the idle timeout to 2 minutes. At 6 new chats a second lasting 5 minutes, the 15-minute default needs about 7,200 sessions, over the 5,000 limit (East US 2); 2 minutes needs about 2,500. Workflow calls reuse a session pool, so agents keep no employee data in memory or files.

### 2.2 Capacity at 10 Requests per Second (T5)

About 19,000 tokens per request, so the peak needs about 11M tokens per minute.

| `gpt-6-luna` default quota | Tokens/min | Requests/sec |
|----------------------------|------------|--------------|
| Tier 1 | 250K | ~0.2 |
| Tier 4 | 7M | ~6 |
| Tier 6 | 15M | ~13 |

The peak needs Tier 6 or a quota increase. Email and portal requests wait in the queue; Teams chats are throttled first, so tell the user and offer a ticket.

### 2.3 Failure Handling

| Failure | Behavior |
|---------|----------|
| Model or agent throttled or out of sessions | Retry; email and portal redeliver |
| Worker crash | Redeliver; no duplicate tickets or replies |
| Safety check unavailable | Do not send the text on; open a ServiceNow incident |
| Repeated failure | Dead-letter queue, then IT staff |
| Search or agent down | Open a ServiceNow incident |
| ServiceNow down | Keep the request queued |

### 2.4 Monitoring

Alert on: resolved-without-IT below 40%, classification below 90%, Teams latency above 5s, cost above $0.01 per request, security-category spikes, dead-lettered messages, overdue sync.

---

## 3. Technical Risks

| Risk | Next step |
|------|-----------|
| The chat function is one more service to run, and adds latency to Teams replies | Prototype first; measure against T3 |
| 5,000 concurrent agent sessions could be reached at peak | Shorten the idle timeout; request a higher limit |
| Hosted agent sessions are billed while idle | Estimated at $520 a month (1.10). Keep the idle timeout at 2 minutes, and confirm the size in a load test |
| AG2's read permissions are not confirmed for agent identities | Test the grants |
| Intune installs are not instant | Say so in the reply |
| MAF hosting packages are release candidates | Pin versions |
| Volume, peak, request mix and token counts are assumed | Replace with ServiceNow history and measurements |

**Sources:** [Pass a user identity to a hosted agent](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/isolate-sessions-per-user) · [Publish to Teams](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/publish-copilot) · [Access package links](https://learn.microsoft.com/en-us/entra/id-governance/entitlement-management-request-access) · [Employee Self-Service agent](https://learn.microsoft.com/en-us/copilot/employee-self-service/declarative-agent-overview) · [Agent evaluators](https://learn.microsoft.com/en-us/azure/foundry/concepts/evaluation-evaluators/agent-evaluators)
