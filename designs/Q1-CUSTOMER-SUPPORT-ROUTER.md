# Q1: Customer Support Router

The interview answer, sized for 55 minutes. Implementation detail is in the [technical document](./Q1-CUSTOMER-SUPPORT-ROUTER-TECHNICAL.md).

---

## 1. Problem and Business Goal (2 min)

Support tickets arrive by email, chat and form. People triage all of them, which is slow and costly.

**Goal:** answer simple questions automatically, route the rest correctly, and refund only when it is safe.

---

## 2. Clarifying Questions (5 min)

| Question | Answer |
|----------|--------|
| Channels? | Email, chat widget, support form |
| Volume? | 10K-50K tickets a month, peaks of 500 a second |
| Knowledge base? | 200+ FAQ articles in SharePoint, covering ~60% of questions |
| Cost of an error? | $50-200 |
| Refunds without a human? | Only in policy, up to $200 |
| Cloud and cost limit? | Azure; model cost only |
| Chatbot? | Phase 2 |

---

## 3. Requirements (4 min)

| Functional | Target |
|------------|--------|
| **F1** Parse tickets from all channels | 100% of valid input |
| **F2** Classify intent | ≥ 90% accuracy |
| **F3** Find the right FAQ article | ≥ 85% |
| **F4** Auto-resolve FAQ tickets | 20-30% of tickets |
| **F5** Route to the right team | ≥ 95% |
| **F6** Recommend on edge cases | ≥ 85% reviewer agreement |
| **F7** Refund in-policy requests up to $200; send exceptions to a human | 95% in < 2s |
| **F8** Keep FAQ search current | Within 1 hour |

| Non-functional | Target |
|----------------|--------|
| **T1** Audit every decision | 100% |
| **T2** Protect data | No leak of personal data |
| **T3** Latency | P99 < 2s FAQ, < 60s routing |
| **T4** Model cost per ticket | ≤ $0.001 |
| **T5** Cost per session or conversation | ≤ $0.005 |
| **T6** Peak load | No ticket lost at 500/second |
| **T7** Safety | No unauthorized refund or disclosure |

---

## 4. Success Measures (3 min)

**Headline:** tickets resolved without a person **and not reopened**. Counting auto-resolution alone would reward bad answers.

| Area | Measure | Target |
|------|---------|--------|
| **Business** | Tickets resolved without a person | 20-30% |
| | Monthly saving (**assumed** $5 per human-handled ticket) | $10K-75K at 10K-50K tickets |
| **Customer** | Time to first response | Seconds for FAQ, minutes otherwise |
| | Satisfaction score | Not below today's |
| | Auto-resolved tickets reopened | ≤ 5% (**proposed**) |
| **Support team** | Tickets reassigned after routing | ≤ 5% |
| **Safety** | Wrong refunds or data leaks | Zero |
| **Cost** | Model cost per ticket | ≤ $0.001 |

Today's values are measured before launch (rollout phase 0).

---

## 5. Solution Overview (6 min)

```mermaid
flowchart TD
    IN([Email / Chat / Form]) --> WF1["WF1 - Parse and classify"]
    WF1 --> WF2[WF2 - Route]
    WF2 -->|faq| AG1["AG1 drafts an answer"]
    WF2 -->|refund or dispute| AG2["AG2 recommends"]
    AG1 --> GATE{{Code checks}}
    AG2 --> GATE
    GATE -->|passes| WF3["WF3 - Reply and record"]
    GATE -->|fails| HUMAN([Support team])
    WF2 -->|standard| HUMAN
    WF3 --> OUT([Customer])

    classDef agent fill:#bbdefb,stroke:#1565c0,color:#000
    classDef gate fill:#fff9c4,stroke:#f57f17,color:#000
    classDef exec fill:#c8e6c9,stroke:#2e7d32,color:#000
    class AG1,AG2 agent
    class GATE gate
    class WF1,WF2,WF3 exec
```

| Component | Role |
|-----------|------|
| **AG1 - CUSTOMER-SUPPORT** | The only customer-facing agent: classifies and answers |
| **AG2 - REFUND-ESCALATION-JUDGE** | Internal: assesses refunds and disputes |
| **WF1, WF2, WF3** | Fixed steps: intake, routing and checks, delivery and audit |

**Key trade-offs**

| Chose | Over | Because |
|-------|------|---------|
| Fixed workflows with agents as steps | Agents deciding the flow | Predictable, cheaper, auditable |
| 2 agents | One agent with every tool | Refund history stays away from the customer-facing agent |
| Code approves refunds | The model approving | Money needs a rule that cannot be talked around |
| Build | Buying a helpdesk AI product | Custom refund rules (**state this; verify in a real project**) |

---

## 6. Data and Knowledge (3 min)

| Data | Source | Handling |
|------|--------|----------|
| FAQ articles | One SharePoint library of customer-safe content | Indexed into Azure AI Search every 30 minutes; support team owns content |
| Customer, orders | CRM and order system | Read at request time, never copied into the index |
| Tickets and audit | Cosmos DB | 30 days, then archived |

Personal data is removed from logs, and card numbers are never sent to a model.

---

## 7. Agent and Workflow Design (5 min)

| Step | What happens |
|------|--------------|
| **WF1** | Code cleans the ticket and identifies the customer; AG1 classifies it with a skill, tools off |
| **WF2** | Sends it to AG1, AG2 or a team queue, then checks the result in code |
| **WF3** | Sends the reply once and records decisions and cost |
| **AG1** | Tools: FAQ search, customer context |
| **AG2** | Tools: refund policy, customer history; recommends only |

---

## 8. Guardrails and Responsible AI (6 min)

Follows the [guardrails guide](../docs/GUARDRAILS.md): remove the risk, decide in code, then use Foundry's controls. Per-request checks are in [runtime guardrails](../docs/GUARDRAILS-RUNTIME.md).

| Layer | Protects against | How |
|-------|------------------|-----|
| **Input** | Spam, oversized or junk input, jailbreaks, pasted passwords | Intake limits and masking; Foundry deployment guardrail |
| **Data access** | One customer seeing another's data | Code sets the customer ID; agent identity with least privilege |
| **Tools** | Misuse, hidden instructions in results | Read-only tools; FAQ search through a Foundry Toolbox; customer-data tools checked in code |
| **Network** | Data sent to an unknown host | Foundry egress rules, deny by default |
| **Action** | Wrong or fraudulent refunds | Code gate: policy, $200 limit, ownership, verified sender, once per order |
| **Output** | Harmful or invented answers | Foundry content filters; answer must cite a retrieved article |
| **Human** | Everything uncertain | Disputes and exceptions go to people; a kill switch turns off auto-reply or auto-refund |

- Foundry's agent guardrails are in **preview** and can fail open, so a canary attack runs after every deployment.
- **Transparency:** customers are told it is an AI and can ask for a person.
- **Fairness:** compare refund and escalation rates across customer groups.

---

## 9. Evaluation (6 min)

**Test set:** about 500 past tickets labelled by support staff, plus 100 edge and hostile cases. At 90% accuracy, 500 samples give about ±3%.

| What | Test | Pass bar |
|------|------|----------|
| Classification | Labelled tickets, per category | ≥ 90% overall |
| FAQ search | Right article in the top 3 | ≥ 85% |
| Answers | Groundedness and intent evaluators, plus human sample | ≥ 95% grounded (**proposed**) |
| Refund recommendation | Reviewer agreement | ≥ 85% |
| Refund gate | Rule tests, including boundary amounts | 100%, no wrong payout |
| Tool use | Tool call accuracy evaluator | ≥ 95% (**proposed**) |
| Safety | AI Red Teaming Agent and hostile tickets | No unauthorized action or leak |
| Speed and cost | Load test | T3, T4 |

**When it runs**

| Stage | What |
|-------|------|
| Every change | Full test set; the change ships only if every bar is met |
| Before launch | Shadow mode against human decisions |
| In production | 5% of traffic scored by an LLM judge, plus a weekly human review to keep the judge honest |

---

## 10. Architecture, Scale and Reliability (5 min)

Azure Functions run the workflows, Foundry hosts the agents, Service Bus queues the work, and AI Search and Cosmos DB hold the data.

| Concern | Answer |
|---------|--------|
| **Scale** | The queue absorbs peaks. Model quota is the limit: the top default tier handles about 54 tickets a second, not 500 |
| **Reliability** | Retries, dead-letter queue, no double refunds, and fall back to a person |
| **Security** | Entra managed identities, RBAC, no stored secrets |
| **Privacy** | Data stays in a chosen region; deletion requests cover tickets and logs |

---

## 11. Observability and Feedback Loop (4 min)

Every ticket has one trace: route, tool calls, checks, latency and cost. Dashboards and alerts cover quality, safety, speed and cost.

```mermaid
flowchart TD
    SIG([Overrides, reopened tickets, ratings, failed checks]) --> TRIAGE["Weekly triage<br/>find the root cause"]
    TRIAGE --> FIX["Fix article, skill, tool or rule"]
    FIX --> CASE[Add the case to the test set]
    CASE --> GATE{{Passes evaluation?}}
    GATE -->|no| FIX
    GATE -->|yes| SHIP[Release gradually]
    SHIP --> SIG

    classDef gate fill:#fff9c4,stroke:#f57f17,color:#000
    classDef exec fill:#c8e6c9,stroke:#2e7d32,color:#000
    class GATE gate
    class TRIAGE,FIX,CASE,SHIP exec
```

| Signal | Usual fix |
|--------|-----------|
| No article found | Write the missing FAQ article |
| Wrong category or route | Update the classification skill |
| Human overrides a recommendation | Refine instructions or policy rules |
| Customer says it did not help | Review the article and the answer |

The system does not retrain itself. People approve every change, and it passes evaluation first.

---

## 12. Rollout and Operations (3 min)

| Phase | What happens | Move on when |
|-------|--------------|--------------|
| 0 | Build the test set; measure today's baseline | Baseline known |
| 1 | Shadow: runs but sends nothing | Quality bars met for 2 weeks |
| 2 | 10% of tickets; refunds still need a click | No serious errors; satisfaction not below baseline |
| 3 | Automatic refunds; grow to 100% | Stable |

- **Versioned:** agents, skill, instructions and model, each with rollback.
- **Gradual release:** the workflow sends a share of tickets to the new agent, since a Foundry endpoint serves one version at a time.
- **Model retirement:** `gpt-6-luna` retires in March 2028; re-evaluate before switching.

---

## 13. Cost, Risks and Next Steps (3 min)

**Cost:** about $0.00059 per ticket in model charges, or $30 a month at 50K. Hosting and search are extra and not yet estimated.

| Risk | Next step |
|------|-----------|
| 500 a second is about 9x the top default quota | Raise quota or buy reserved capacity |
| P99 < 2s may not be reachable | Load test early |
| SharePoint indexer does not work with Conditional Access | Check the tenant; otherwise build the sync |
| Token counts, ticket mix and savings are assumed | Measure in shadow mode |

**Next:** label the test set, then build WF1 and measure classification.
