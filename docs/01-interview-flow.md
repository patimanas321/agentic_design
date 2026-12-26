# 1. Interview Flow

**4 requirements → 1 split → 2 designs → loop → close.** 55 minutes, plus 5 for their questions.

| # | Step | Cover | Min |
|---|------|-------|-----|
| 1 | **Functional** | Goal, users, functionality, out of scope, **one success number** | 4 |
| 2 | **Technical** | Scale and peak, P95 response time, accuracy | 3 |
| 3 | **Compliance** | Role-based access, privacy, cost of a mistake | 2 |
| 4 | **Data** | Existing systems, main records and fields | 3 |
| | *Recap in 20 seconds* | | |
| 5 | **Agents and workflows** | Each step: code, agent or human. Who approves the risky one? | 8 |
| 6 | **Prototype design** | Draw one request, start to end | 10 |
| 7 | **Production design** | Guardrails, evals, observability, scale, failures, cost | 15 |
| 8 | **Feedback loop** | Signals, fixes, rollout | 5 |
| 9 | **Close** | Biggest trade-off, biggest risk, what I'd build first | 5 |

## Steps 1-4: ask, don't tell

1. Who uses this, and what do they do today?
2. How many requests, and when is the peak?
3. How fast, and how accurate, does it need to be?
4. Who may see what? Any legal limits?
5. What does a wrong answer cost?
6. Where is the data, and can I query it directly?
7. What should it never do without a person?

## Recap

> "[Users] wait [how long] for [what]. I'll build [what], [target] correct, in under [time]. It must never [risk]. Out of scope: [what]. I'll include guardrails, evals and observability by default."

## Steps 6-7: one drawing, not two

Draw the prototype first. Then add the production parts to the **same** diagram in another colour.

| Prototype | Production adds |
|-----------|-----------------|
| User → agent → tools → answer | Sign-in, guardrails, queue, approval, retries, traces, evals |

## What goes wrong

| Mistake | Instead |
|---------|---------|
| Missing a hint ("legal worries about something else...") | Ask about it straight away |
| Promising 99% accuracy | "95% when it answers, and it says so when it isn't sure" |
| Listing guardrails like a checklist | Say where each one sits in *this* design |
| Going deep on one box | Finish the whole flow, then ask where to go deeper |

**Have ready:** one real project you worked on. Mention it where it fits.
