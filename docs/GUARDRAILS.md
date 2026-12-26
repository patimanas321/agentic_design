# Guardrails: Securing a MAF Agent Hosted in Foundry

**Say this:** "Two config changes in Foundry, three middlewares in MAF, and one gate in my backend. Then I attack it before release."

```mermaid
flowchart TD
    U([User]) --> A["1. API Management<br/>login, rate, size"]
    A --> B["2. Foundry guardrail<br/>attacks, harmful content"]
    B --> C["3. Input middleware<br/>limits, mask PII"]
    C --> D["Agent + model"]
    D <--> E["4. Tool middleware<br/>allow-list, check arguments"]
    D --> F["5. Output middleware<br/>format, data leaks"]
    F --> G{{"6. Backend gate<br/>rules, approval"}}
    G -->|pass| OUT([Reply or action])
    G -->|fail| H([Person])

    classDef azure fill:#bbdefb,stroke:#1565c0,color:#000
    classDef code fill:#c8e6c9,stroke:#2e7d32,color:#000
    classDef gate fill:#fff9c4,stroke:#f57f17,color:#000
    class A,B azure
    class C,E,F code
    class G gate
```

Blue is configuration, green is MAF code, yellow is backend code. Foundry also scans the final output.

---

## The Six Steps

| # | Where | What I set up | If it fails |
|---|-------|---------------|-------------|
| 1 | **API Management** | `validate-jwt`, `rate-limit-by-key`, `validate-content` | 401, 429, 400 |
| 2 | **Foundry** | Custom guardrail with **indirect attacks turned on**, attached to the model and the agent | Blocked |
| 3 | **MAF input** | Token limit, then PII masking | Ask again, or person |
| 4 | **MAF tools** | Allowed tools only; user ID comes from the login, not the model | Tool not run |
| 5 | **MAF output** | Schema check, PII check | Safe message, or person |
| 6 | **Backend** | Business rules, human approval, idempotency key | Person |

---

## Step 2: Attach the Foundry Guardrail

| Already on (model) | I turn on |
|--------------------|-----------|
| Hate, sexual, violence, self-harm filters | Indirect (document) attacks |
| User prompt attacks (jailbreak) | Guardrail on the hosted agent (preview) |

```python
HostedAgentDefinition(
    ...,
    rai_config=RaiConfig(rai_policy_name=RAI_POLICY_ID),  # full resource ID
)
```

In the same policy, allow outbound network access only to the hosts the agent needs.

---

## Steps 3 to 5: Add the MAF Middleware

```python
agent = Agent(
    client=client,
    tools=[search_faq, get_customer_context],
    middleware=[
        InputGuard(),    # limits, masking
        ToolGuard({"search_faq", "get_customer_context"}),
        OutputGuard({"contoso.com"}),
    ],
)
```

The three guards are our own classes: [sample code](../examples/guardrails/middleware.py). To finish the sample:

- Plug in one of the masking services below; it only uses patterns today
- Add tool argument checks and a reply schema check
- Handle streamed replies, which its output guard skips

### Which masking option?

| Option | Does | Pick it when |
|--------|------|--------------|
| **Azure Language PII** | Masks, managed service | Default |
| **Presidio** | Masks, runs in our container | Text must not leave our container, or custom patterns |
| **Microsoft Purview** | **Blocks**, does not mask | Company already has DLP policies (needs M365 E5) |

**Passwords and keys:** catch them with local patterns first, before calling any service.

---

## Before Release

- Send a known bad prompt and confirm it is **blocked**: a wrong policy ID deploys fine but filters nothing
- Run the Foundry **AI Red Teaming Agent**
- Test a hidden instruction in a document, a password, a huge input, and another user's ID
- Log decisions to Application Insights, never raw prompts
- Have a kill switch

---

## If They Push Deeper

| Question | Answer |
|----------|--------|
| What if the safety service is down? | Foundry can let content through, so steps 4 and 6 must hold on their own |
| Does Foundry scan every tool? | No, only supported ones. For custom tools, call the Prompt Shields API on the result |
| Does masking catch everything? | No, so also limit what the tools can return |
| What about streaming? | Use the default (synchronous) mode; async can show text before it is checked |

**Sources:** [Hosted agent guardrails](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/add-hosted-agent-guardrails) · [Default policies](https://learn.microsoft.com/en-us/azure/foundry/guardrails/default-safety-policies) · [Supported tools](https://learn.microsoft.com/en-us/azure/foundry/guardrails/intervention-points) · [Prompt Shields](https://learn.microsoft.com/en-us/azure/ai-services/content-safety/quickstart-jailbreak) · [Language PII](https://learn.microsoft.com/en-us/azure/ai-services/language-service/personally-identifiable-information/how-to/redact-text-pii) · [Presidio](https://presidio.dataprivacystack.org/) · [Purview](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/middleware/purview)
