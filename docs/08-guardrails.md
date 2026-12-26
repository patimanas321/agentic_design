# 8. Guardrails

**Two settings in Foundry, three checks around the agent, one gate in my backend. Then I attack it before release.**

```mermaid
flowchart TD
    U([User]) --> A["1. Entry<br/>sign-in, rate, size"]
    A --> B["2. Foundry guardrail<br/>attacks, harmful content"]
    B --> C["3. Input check<br/>limits, mask PII"]
    C --> D["Agent + model"]
    D <--> E["4. Tool check<br/>allow-list, inputs"]
    D --> F["5. Output check<br/>format, data leaks"]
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

| # | Where | What I set up | If it fails |
|---|-------|---------------|-------------|
| 1 | **API Management** | Sign-in check, rate limit, size limit | Rejected |
| 2 | **Foundry** | Turn on **indirect attack** detection. Attach the guardrail to the model **and** the hosted agent (preview) | Blocked |
| 3 | **MAF input middleware** | Token limit, mask personal data | Ask again, or person |
| 4 | **MAF tool middleware** | Allowed tools only, user ID from sign-in | Tool not run |
| 5 | **MAF output middleware** | Check format and data leaks | Safe message, or person |
| 6 | **Backend code** | Business rules, approval, no duplicates | Person |

**Already on by default (model):** hate, sexual, violence, self-harm, and direct prompt attacks.

## Hiding personal data

| Option | Pick it when |
|--------|--------------|
| **Azure Language PII** | Default. Managed masking |
| **Presidio** | Text must stay in our container |
| **Microsoft Purview** | The company has data-loss rules. It **blocks**, it doesn't mask |

Catch passwords and keys with local patterns first. Masking misses some, so also limit what tools return.

## What goes wrong

- A wrong policy ID deploys fine but filters nothing: **test that a bad prompt is blocked**
- If the safety service is down, content can pass through: steps 4 and 6 must hold on their own
- Foundry scans only supported tools: for others, call the Prompt Shields API on the result

> **Say:** "Filters reduce risk, but the real protection is that the agent can't do anything dangerous. Code and people control the risky step."
