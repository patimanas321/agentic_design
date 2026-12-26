# Runtime Guardrails: Inputs, Passwords and Personal Data

What runs on every request, and where. Working code is in [examples/guardrails](../examples/guardrails/). Policy and Foundry services are in the [guardrails guide](./GUARDRAILS.md).

**Do we need masking? Yes.** Card numbers and passwords are masked before any model, log or database sees them. Foundry's PII guardrail cannot do this: it only scans model output, and only flags or blocks.

---

## 1. Layout

```mermaid
flowchart TD
    IN([Email / Chat / Form]) --> L0["0. Edge<br/>spam, bots, rate limits"]
    L0 --> L1["1. Workflow PRE<br/>clean, size, junk, mask"]
    L1 --> L2["2. Agent PRE<br/>mask again, attack shields"]
    L2 --> L3["3. Tool<br/>allow-list, mask results"]
    L3 --> L4["4. Agent POST<br/>scan the reply"]
    L4 --> L5{{"5. Workflow POST<br/>code gates"}}
    L5 -->|passes| OUT([Reply or action])
    L5 -->|fails| HUMAN([Person])

    classDef foundry fill:#bbdefb,stroke:#1565c0,color:#000
    classDef gate fill:#fff9c4,stroke:#f57f17,color:#000
    classDef exec fill:#c8e6c9,stroke:#2e7d32,color:#000
    class L2,L3,L4 foundry
    class L5 gate
    class L0,L1 exec
```

Chat that goes straight to an agent skips levels 1 and 5. That is why level 2 repeats the masking and size checks.

---

## 2. The Guardrail Set

| Level | Check | Built with | If it fails |
|-------|-------|------------|-------------|
| **0. Edge** | Email spam and malware | Exchange Online Protection / Defender for Office 365 | Quarantine |
| | Bots and web attacks | Front Door WAF | Block |
| | Too many requests from one caller | API Management `rate-limit-by-key` | HTTP 429 |
| **1. Workflow PRE** | Auto-replies and mail loops | `is_auto_reply` | Drop |
| | HTML, quoted history, hidden characters | `clean` | Removed |
| | Cards, CVV, passwords, keys | `mask_secrets` | Masked |
| | Junk and size | `check_input` | Ask, or person |
| **2. Agent PRE** | Size and secrets | `InputGuard` middleware | Blocked, no model call |
| | Jailbreaks and hidden instructions | Foundry guardrail (enable indirect attack detection) | Blocked |
| **3. Tool** | Only listed tools run | `ToolGuard` middleware | "Tool not allowed" |
| | Secrets and size in results | `ToolGuard` middleware | Masked, trimmed |
| | Whose data is read | Customer ID set by code | Model cannot change it |
| **4. Agent POST** | Secrets, other people's emails, unknown links, length | `OutputGuard` middleware | Blocked, goes to a person |
| | Harmful content | Foundry output guardrail | Blocked |
| **5. Workflow POST** | Answer cites a retrieved article | Code gate | Person |
| | Refund rules and limit | Code gate | Person |
| | No message content in telemetry | `mask_for_logs` | Masked |

---

## 3. Large Inputs

Limits are starting points; tune them on real tickets.

| Size (after cleaning) | Action |
|-----------------------|--------|
| Over 1 MB raw | Person; nothing is processed |
| Over 20,000 characters | Person; no model call |
| 8,000 to 20,000 | Keep the first 6,000 and last 2,000, and mark it trimmed |
| Under 8,000 (about 2,000 tokens) | Process |
| Attachments | Never sent to the model |

Also cap output tokens, tool iterations and request time on the agent.

---

## 4. Junk Input

| Input | Action |
|-------|--------|
| Auto-reply or bulk mail | Drop, never answer |
| Empty, or only a word or two | Ask for details, no model call |
| Mostly symbols | Person |
| 20+ repeated characters | Collapsed |
| Same message again | Merge, using the returned `digest` |
| Off-topic or an attack | Not detectable by rules: Foundry shields and the classifier handle it |

---

## 5. Passwords and Personal Data

| Data | Before the model | In logs and test sets |
|------|------------------|-----------------------|
| Password, PIN, API key, token | **Mask** | **Mask** |
| Card number, CVV | **Mask** (keep last 4) | **Mask**; never store CVV |
| Email, phone | Keep | **Mask** |
| Name, address, government ID | Keep only if the task needs it | **Mask** with Azure Language PII |

- **Masking is one-way.** The model never needs the real password or card number.
- **Identity comes from code.** The customer is identified by ID, so the model does not need to read it from the message.
- **If a customer sends a password,** process the masked text and tell them to change it.
- **Keep message content out of telemetry.** This is the cheapest protection.

### When to pay for Azure Language PII

It finds names, addresses and IDs that patterns cannot, at about **$1 per 1,000 records of 1,000 characters**. A 1,600-character ticket costs $0.002, twice Q1's $0.001 limit.

| Use it | Skip it |
|--------|---------|
| Building test sets or analytics | Every live ticket in a cost-limited design |
| Text leaving your trust boundary | |
| Health, finance or government data | |

`mask_pii_azure` fails closed: if detection errors, the text is not passed on.

---

## 6. Wiring It In

```python
# Workflow: first executor of WF1
workflow = build_guarded_intake(classify, ask, human, drop)

# Agent: inside the hosted agent container
agent = Agent(
    client=client,
    tools=[search_faq, get_customer_context],
    middleware=[
        InputGuard(),
        ToolGuard({"search_faq", "get_customer_context"}, max_result_chars=12_000),
        OutputGuard({"help.contoso.com", "contoso.com"}),
    ],
)
```

---

## 7. What This Does Not Catch

| Gap | Cover |
|-----|-------|
| A password with no marker ("my password Summer2024 fails") | Azure Language PII (`Password` category, preview) |
| Names and addresses | Azure Language PII |
| Rephrased or multilingual attacks | Foundry shields, read-only tools, code gates |
| Streamed replies | `OutputGuard` skips them; use the Foundry output guardrail |
| Images and attachments | Not processed |

**Status:** the code passes its tests with a fake model, including routing, masking and blocking. It has not run against Azure, and the edge services and `mask_pii_azure` are untested.
