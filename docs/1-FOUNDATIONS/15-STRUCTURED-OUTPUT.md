# Module 1.15: Structured Output

**In one line:** make the model fill in a form instead of writing free text, so your code can use the result.

```
Free text:   "This looks like a billing issue, probably quite urgent."
Structured:  { "category": "billing", "priority": "high", "order_id": "1234" }
```

---

## Why It's Needed

An agent rarely works alone. Its answer feeds a workflow, a database or a rule. Code can't branch on "probably quite urgent".

| Use it for | Don't use it for |
|------------|------------------|
| Classifying and routing | Normal chat replies |
| Extracting data from documents | Long explanations |
| Handing a decision to a code check | |

---

## How It Works

```mermaid
flowchart TD
    A["Define the form<br/>fields and allowed values"] --> B["Agent fills it in"]
    B --> C{{"Right shape?"}}
    C -->|yes| D{{"Makes sense?<br/>your own checks"}}
    C -->|no| F([Person or retry])
    D -->|yes| E([Workflow continues])
    D -->|no| F

    classDef agent fill:#bbdefb,stroke:#1565c0,color:#000
    classDef code fill:#c8e6c9,stroke:#2e7d32,color:#000
    classDef gate fill:#fff9c4,stroke:#f57f17,color:#000
    class B agent
    class A code
    class C,D gate
```

**The key point:** structured output guarantees the **shape**, not the **truth**. The model can fill in the form perfectly and still be wrong. You always need the second check.

---

## In Code

```python
from typing import Literal
from pydantic import BaseModel, Field, ValidationError
from agent_framework import Agent

class Triage(BaseModel):
    category: Literal["billing", "access", "hardware", "unclear"]
    priority: Literal["low", "normal", "high"]
    order_id: str | None = Field(description="Order number if mentioned, otherwise null")
    reason: str = Field(description="One short sentence")

async def triage(agent: Agent, ticket: str) -> Triage | None:
    result = await agent.run(ticket, options={"response_format": Triage})
    try:
        form = result.value                    # raises if the shape is wrong
    except ValidationError:
        return None                            # send to a person
    if form is None or form.category == "unclear":
        return None
    if form.order_id and not order_exists(form.order_id):
        return None                            # right shape, wrong content
    return form
```

`order_exists` is your own lookup.

---

## Design Tips

| Tip | Why |
|-----|-----|
| **Use fixed choices, not free text** | Code can't handle "Billing", "billing issue" and "Payments" |
| **Always include "unclear"** | Otherwise the model is forced to guess |
| **Allow null for missing data** | Otherwise it invents an order number |
| **Keep it small and flat** | Fewer fields, fewer mistakes |
| **Describe each field** | The description is part of the prompt |
| **Don't trust a "confidence" field** | The model's own score isn't reliable. Decide in code |

**Limits in Azure OpenAI:** every field must be listed as required (use null for optional ones), and strict tool schemas don't work with parallel tool calls.

---

## Structured Output, JSON Mode or Tool Calling?

| | What you get |
|--|--------------|
| **Asking for JSON in the prompt** | Usually JSON. Can break at any time |
| **JSON mode** | Valid JSON, but not necessarily your fields |
| **Structured output** | Your exact fields and allowed values. **Use this** |
| **Tool calling** | The same idea, for the inputs of a tool |

---

## In the Interview

> "Whenever the agent's answer feeds code, I use structured output with fixed choices, including 'unclear', so it never has to guess. That guarantees the shape but not the truth, so code still checks things like whether the order exists before anything happens."

| Follow-up | Answer |
|-----------|--------|
| What if the output doesn't fit the form? | Catch it, retry once, then send it to a person. Never continue with half a form |
| Can you stream it? | Yes, but use it only once it's complete |
| Does it stop made-up answers? | No. It can put a made-up value in a perfect form |

---

**Related:** [Prompt Engineering](./10-PROMPT-ENGINEERING.md) · [Tools](./07-TOOLS.md) · [Guardrails](../GUARDRAILS.md)

**Sources:** [Structured output in MAF](https://learn.microsoft.com/en-us/agent-framework/agents/structured-output) · [Structured outputs and limits in Azure OpenAI](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/structured-outputs)
