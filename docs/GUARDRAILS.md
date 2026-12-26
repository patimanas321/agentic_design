# Guardrails for Agents and Workflows

The reference for every design. Researched December 2026; check preview status before relying on it.

For what runs on each request (large or junk input, passwords, personal data), see [runtime guardrails](./GUARDRAILS-RUNTIME.md).

---

## 1. The Short Answer

Use controls in this order. Each step is cheaper or more reliable than the ones after it.

1. **Remove the risk.** Give agents no tool that can do harm.
2. **Decide in code.** Gates in the workflow approve every risky action.
3. **Turn on what Foundry includes.** Deployment guardrail and network egress rules.
4. **Add Foundry agent and Toolbox guardrails** (preview) at the agent boundary.
5. **Pay per call only to fill a gap.** Standalone safety APIs, on the risky path only.
6. **Send high-risk cases to a person.**

Content filters are probabilistic and can fail open. Never let one be the only thing between a model and an action.

---

## 2. Where Each Control Sits

```mermaid
flowchart TD
    IN([Request]) --> EDGE["Intake<br/>size and rate limits"]
    EDGE --> MODEL["Deployment guardrail<br/>harms and prompt attacks"]
    MODEL --> AGENT["Agent guardrail<br/>input, tools, output"]
    AGENT --> EGRESS["Egress rules<br/>allowed hosts only"]
    EGRESS --> GATE{{Code gate}}
    GATE -->|passes| ACT([Action or reply])
    GATE -->|fails| HUMAN([Person])

    classDef foundry fill:#bbdefb,stroke:#1565c0,color:#000
    classDef gate fill:#fff9c4,stroke:#f57f17,color:#000
    classDef exec fill:#c8e6c9,stroke:#2e7d32,color:#000
    class MODEL,AGENT,EGRESS foundry
    class GATE gate
    class EDGE exec
```

Blue is a Foundry service; green and yellow are our code.

**Foundry guardrails protect models and agents, not workflows.** A workflow in Azure Functions is protected by its own gates and by the guardrails on whatever it calls.

---

## 3. What Foundry Provides

| Service | Stops | Status | Extra cost |
|---------|-------|--------|------------|
| **Deployment guardrail** (`Microsoft.DefaultV2`) | Harmful content, jailbreaks, protected material | Default on | No separate charge found (confirm on your bill) |
| **Indirect attack detection** | Instructions hidden in documents | **Off by default** | As above |
| **Agent guardrail** | The same risks at user input, tool call, tool response and output | Preview | Not documented |
| **Toolbox guardrail** | Harmful tool inputs and outputs | Not stated; treat as preview | Not documented |
| **Network egress rules** | Data sent to hosts you did not allow | Generally available (hosted agents) | None documented |
| **Entra Agent ID** | Over-privileged agents; high-risk permissions are blocked | Available | None documented |
| **Task adherence** | Tool calls that do not match what the user asked | Preview | Not documented |
| **Azure Policy** | Agents deployed without the required rules | Preview for egress | None documented |
| **AI Red Teaming Agent and evaluators** | Gaps found before release | Available | Per use |
| **Defender for Cloud (AI)** | Alerts on live attacks and data leaks | Available | Per token scanned |

Do not use groundedness detection for new designs: it retires in April 2027.

---

## 4. Baseline for Every Design

### Agents

| Control | Setting |
|---------|---------|
| Tools | Read-only; only what this agent needs |
| Identity | Its own agent identity with least privilege |
| Customer or employee ID | Set by code, never chosen by the model |
| Deployment guardrail | Default, plus indirect attack detection |
| Agent guardrail (`rai_config`) | On for user input and output; add tool points where tools are supported |
| Egress | **Deny by default**, allow only the hosts the tools need |
| Instructions | Scope and refusal rules. Helpful, but not a security control |

### Workflows

| Control | Setting |
|---------|---------|
| Intake | Size limit, file checks, rate limit per caller (API Management) |
| Gates | Every risky action checked against the system of record |
| Actions | Idempotent, with a value limit and a kill switch |
| Failure | When a check cannot run, go to a person |
| Logs | No message content or personal data in telemetry |

---

## 5. Add More Only When the Risk Is Higher

| Risk | Example | Add |
|------|---------|-----|
| **Low** | Internal FAQ answers | The baseline |
| **Medium** | Customer-facing replies | Citation check, sampled quality review |
| **High** | Money, access, legal | Code gate with limits, human approval, Defender alerts |
| **Untrusted content feeds a tool** | Email or document text | Screen it for indirect attacks, or keep it away from agents that can act |

MAF also has **FIDES**, which labels content as trusted or untrusted and blocks risky tool calls deterministically. It is experimental, so watch it rather than depend on it.

---

## 6. Cost

| Option | Price | For a support ticket |
|--------|-------|----------------------|
| Code gates, egress rules, identity | No per-call charge | $0 |
| Deployment guardrail | No separate charge found | $0 (assumed) |
| Prompt Shields, standalone API | $0.375 per 1,000 records of 1,000 characters | About $0.0011 if input and output are all screened |
| PII detection, Azure Language | $1 per 1,000 records | About $0.001 per record |
| Model cost, for comparison (Q1) | | $0.00059 |

**Screening everything with standalone APIs can cost more than the model.** Use the built-in guardrails, and call an API only for content they cannot see.

**Latency:** by default, output is held until it has been screened. An asynchronous mode streams sooner but may show content before blocking it.

---

## 7. Traps

| Trap | What to do |
|------|------------|
| Guardrails **fail open** on a wrong policy name or a service error | After every deployment, send a test attack and expect a block |
| Without `rai_config`, a hosted agent has **no** agent guardrail | Require it with policy and check it in the pipeline |
| Tool screening covers only **supported tools**, not custom Python tools | Use Toolbox tools where safe; otherwise check in code |
| OpenAPI tools cannot pass the end user's identity | Keep per-customer tools in code, so the model cannot pick the customer |
| The Toolbox search tool defaults to **semantic hybrid**, which bills per query | Set the query type to vector or vector hybrid |
| Agent guardrails can only block, not just flag | Do not block personal data on replies that must include it |
| OpenAPI inline managed identity stops working on 8 January 2027 | Use a project connection |

---

## 8. Test and Watch

| When | What |
|------|------|
| Before release | AI Red Teaming Agent and hostile test cases; pass bar is no unauthorized action or leak |
| After deployment | Canary attack against each agent and Toolbox |
| In production | Block rates, false blocks, gate failures, human overrides |
| Monthly | Review false positives and tune thresholds |

---

## 9. Threats Covered

Mapped to the OWASP Top 10 for Agentic Applications (2026).

| Threat | Main control |
|--------|--------------|
| ASI01 Goal hijack | Prompt attack detection; fixed workflow paths |
| ASI02 Tool misuse | Read-only tools; code gates |
| ASI03 Identity and privilege abuse | Agent identity; code-set customer ID |
| ASI04 Supply chain | Pinned versions; reviewed skills and tools |
| ASI05 Unexpected code execution | No code or shell tools |
| ASI06 Memory and context poisoning | Controlled knowledge sources; no self-learning |
| ASI07 Insecure agent communication | Agents do not call each other; workflows pass typed data |
| ASI08 Cascading failures | Retries with limits, dead-letter queue, kill switch |
| ASI09 Misplaced human trust | Show reviewers the evidence, not just a recommendation |
| ASI10 Rogue agents | Egress rules, monitoring, version rollback |

---

## 10. Say This in an Interview

> I first limit what an agent can do, then let code approve anything risky. On top of that I use Foundry's built-in guardrails and egress rules, add agent and Toolbox screening while knowing it is in preview and can fail open, and pay for extra API checks only where the built-in ones cannot see. Then I prove it with red teaming and canary tests.

---

## Sources

- [Guardrails overview](https://learn.microsoft.com/en-us/azure/foundry/guardrails/guardrails-overview) and [intervention points](https://learn.microsoft.com/en-us/azure/foundry/guardrails/intervention-points)
- [Default safety policies](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/default-safety-policies) and [Prompt Shields](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/content-filter-prompt-shields)
- [Hosted agent guardrails](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agent-guardrails) and [egress controls](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/add-hosted-agent-guardrails)
- [Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox), [OpenAPI tools](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/openapi) and [search tool](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/ai-search)
- [MAF security (FIDES)](https://learn.microsoft.com/en-us/agent-framework/agents/security)
- [Defender for Cloud AI protection](https://learn.microsoft.com/en-us/azure/defender-for-cloud/ai-threat-protection)
- [OWASP agentic top 10](https://genai.owasp.org/top-10-for-agentic-applications-2026/)
- Prices: Azure Retail Prices API, East US 2
