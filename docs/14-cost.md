# 14. Cost

**(Model + hosting) per request × volume, plus fixed services.**

| Part | How |
|------|-----|
| **Model** | Input and output tokens × price, for **every** model call |
| **Hosting** | Session time, **including idle time** |
| **Fixed** | Search, database, monitoring |

**Rules of thumb:** 100 words ≈ 130 tokens. Output costs about 5 times input. An agent with a tool makes at least 2 model calls.

## Example: 50,000 help desk chats a month

Each chat: 20,000 input and 1,200 output tokens, 5 minutes long.

| Part | Per month |
|------|-----------|
| Model, small (`gpt-6-luna`, $0.10 / $0.50 per 1M) | $130 |
| Hosting, half a CPU, stops after 2 idle minutes | $359 |
| Azure AI Search, 2 copies | $147 |
| **Total** | **about $640, or 1.3 cents a chat** |

- With a large model (`gpt-6-sol`, $2 / $10), the model alone is **$2,600**.
- With the default 15 idle minutes, hosting is **$1,025**.

**Surprise:** with a small model, hosting costs more than the model.

Prices are from December 2026. Chat length and tokens are assumptions.

## Cut cost

Small model first → fewer calls → shorter idle time → less text in → shorter answers → caching → batch for overnight work.

## Is it worth it?

50,000 chats × 40% solved without a person × $15 each = **$300,000 saved**, against $640. The 40% and $15 are assumptions: ask for theirs. The real cost is the people who build and maintain it.

## What goes wrong

- A loop that burns tokens: limit steps, and alert on cost per request
- Forgetting hosting and idle time
- Tracking cost per request instead of **cost per solved request**

> **Say:** "About one cent a chat, mostly hosting. I'd track cost per solved request."
