# 1. Interview Flow

**Understand → Design → Make it real → Close.** 55 minutes, plus 5 for their questions.

| Part | Min | Cover |
|------|-----|-------|
| **Understand** | 10 | Problem in one line. Who are the users, and how is it done today? Volume and peak. Systems and data. Cost of a mistake. Legal limits. Out of scope. **One success number** |
| **Design** | 25 | Draw one request from start to end. Mark each step: code, agent or human. Each agent's tools and output. Who approves the risky step. Main records and fields. Who can see what |
| **Make it real** | 15 | Guardrails. Testing. What breaks first at peak. What happens on failure. Monitoring and feedback. Rollout. Rough cost |
| **Close** | 5 | Biggest trade-off, biggest risk, what I'd build first |

## Questions to open with

1. Who uses this, and what do they do today?
2. How many requests, and when is the peak?
3. Where is the data, and can I query it directly?
4. What does a wrong answer cost? What about a late one?
5. Any legal or privacy limits?
6. What should it never do without a person?

## Before drawing, recap in 20 seconds

> "[Users] wait [how long] for [what]. I'll build [what], [target] correct, in under [time]. It must never [risk]. Out of scope: [what]."

## What goes wrong

| Mistake | Instead |
|---------|---------|
| Missing a hint ("legal worries about something else...") | Ask about it straight away |
| Promising 99% accuracy | "95% when it answers, and it says so when it isn't sure" |
| Drawing before asking | Recap first |
| Listing features | Start with the user's problem |
| Going deep on one box | Finish the whole flow, then ask where to go deeper |

**Have ready:** one real project you worked on. Mention it where it fits.
