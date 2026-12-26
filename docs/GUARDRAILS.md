# Guardrails Standard for Enterprise Agents

## Say This

> **Input. Agent. Output. Monitor.**

| | One line |
|--|----------|
| **1. Input** | Limit size, drop junk, mask sensitive data, block prompt attacks |
| **2. Agent** | Only the permissions and tools it needs |
| **3. Output** | Check the reply, let code approve actions, send risky cases to a person |
| **4. Monitor** | Attack it before release, watch it in production |

---

## If They Ask More

Details: [runtime guide](./GUARDRAILS-RUNTIME.md) · [code](../examples/guardrails/)

### 1. Input

| Do | With |
|----|------|
| Authenticate, rate limit, block bots and spam | Entra ID, API Management, Front Door WAF, Defender for Office 365 |
| Clean, limit size, drop junk | Code |
| Mask passwords, cards and keys | Code |
| Mask personal data in logs | Presidio or Azure Language PII |
| Block prompt attacks, including hidden ones (turn indirect detection on) | Foundry guardrail |

### 2. Agent

| Do | With |
|----|------|
| Own identity, least privilege | Entra Agent ID, RBAC |
| Read-only tools; user ID set in code | Tool code |
| Only listed tools; mask and trim results | MAF middleware |
| Guardrail on model and agent | Foundry (`rai_config`, preview) |
| Allow only needed outbound hosts | Foundry egress rules |

### 3. Output

| Do | With |
|----|------|
| Block secrets, personal data, unknown links and harmful content | MAF middleware, Foundry output guardrail |
| Require a source for factual answers | Code |
| Check every action against the system of record, with limits | Workflow code |
| Run each action only once, with a kill switch | Workflow code |
| Send high-risk or unchecked cases to a person | Approval queue |

### 4. Monitor

| Do | With |
|----|------|
| Run attack tests before release | AI Red Teaming Agent |
| Send a test attack after each deployment; it must be blocked | Canary test |
| Audit decisions; keep content out of telemetry | Audit store, Application Insights |
| Alert on attacks, track overrides, review monthly | Defender for Cloud |
