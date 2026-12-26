# Guardrails Standard for Enterprise Agents

## Say This

> **Input. Agent. Output. Monitor.**

| | Built in: just mention | We build: discuss |
|--|------------------------|-------------------|
| **1. Input** | Spam filtering, web firewall, rate limits, prompt attack shields | Size limits, junk handling, masking |
| **2. Agent** | Agent identity, content guardrails, outbound network rules | Read-only tools, user ID set in code |
| **3. Output** | Harmful content filters | Code gates, value limits, human approval |
| **4. Monitor** | Tracing, security alerts, red teaming tool | Pass bar, test attack after release, override reviews |

**The opening line:** "Foundry and Azure give us the content filters, prompt shields, agent identity and monitoring. What we design is..."

---

## Names, If Asked

| Built in | Service |
|----------|---------|
| Spam, firewall, rate limits | Defender for Office 365, Front Door WAF, API Management |
| Prompt shields and content filters | Foundry guardrails (turn indirect attack detection on) |
| Agent identity | Entra Agent ID |
| Agent guardrail | `rai_config` (preview) |
| Outbound network rules | Foundry egress rules |
| Alerts, tracing, red teaming | Defender for Cloud, Application Insights, AI Red Teaming Agent |

For what we build: [runtime guide](./GUARDRAILS-RUNTIME.md) · [code](../examples/guardrails/)
