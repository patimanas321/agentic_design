# 7. Prompts and Structured Output

## What goes in an agent's instructions

**Role → rules → when to use each tool → what to do when unsure → output format → examples.**

## Seven techniques

| # | Technique | Example |
|---|-----------|---------|
| 1 | **Be specific** | "2 sentences: the problem, then what was tried" |
| 2 | **Give the reason** | "Readers are not technical, so use plain words" |
| 3 | **Say what to do, not what to avoid** | "Answer in 3 sentences or fewer" |
| 4 | **Show 3-5 examples** | Include one hard case |
| 5 | **Label the parts** | `<rules>`, `<documents>`, `<question>` |
| 6 | **Long text first, question last** | 20 pages, then the question |
| 7 | **Quote first, then answer** | Copy the matching lines, then answer only from those |

A prompt is guidance, **not security**. Limits must be enforced in code.

## Structured output

**The model fills in a form, so code can use the answer.** Use it whenever the result feeds a workflow.

```
{ "category": "billing", "priority": "high", "order_id": null, "reason": "Charged twice" }
```

| Tip | Why |
|-----|-----|
| Fixed choices, not free text | Code can't handle "Billing" and "Payments issue" |
| Always include "unclear" | Otherwise it guesses |
| Allow null | Otherwise it invents an order number |
| Ignore "confidence" from the model | Not reliable. Let code decide |

**It guarantees the shape, not the truth.** So check twice:

1. Does it fit the form? If not, retry once, then send to a person.
2. Does it make sense? For example, does that order exist?

## What goes wrong

- "CRITICAL: you MUST use this tool" makes newer models overuse it
- Changing a prompt without running the tests
- Trusting a perfect-looking form with a made-up value inside

> **Say:** "The agent returns fixed fields, including 'unclear'. Code then checks the values before anything happens."
