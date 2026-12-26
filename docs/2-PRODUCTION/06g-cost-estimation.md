# Chapter 7: Cost Estimation

**In one line:** cost per request × number of requests, plus what you pay even when nobody is using it.

Interviewers don't want an exact number. They want to see that you know **what drives the cost**.

---

## The Formula

```
Monthly cost = (model + hosting) per request × requests
             + fixed monthly services
```

| Part | How to work it out |
|------|--------------------|
| **Model** | (input tokens × input price) + (output tokens × output price), for **every** model call |
| **Hosting** | Session time, *including idle time* × CPU and memory price |
| **Fixed** | Search, Redis, databases, monitoring |

### Quick token guide

- 1 token is about 4 characters. 100 words is about 130 tokens.
- Output costs about 5 times more than input for the models below.
- An agent that uses a tool makes **at least 2 model calls**, and each one sends the whole conversation again.
- Reasoning models also charge for their hidden thinking, as output.

---

## Worked Example

**IT help desk chat:** 50,000 chats a month. Each has 4 questions and lasts 5 minutes.

### Model

8 model calls per chat, adding up to 20,000 input and 1,200 output tokens:

| Model | Price per 1M (in / out) | Per chat | Per month |
|-------|-------------------------|----------|-----------|
| **Small** (`gpt-6-luna`) | $0.10 / $0.50 | $0.0026 | **$130** |
| **Large** (`gpt-6-sol`) | $2 / $10 | $0.052 | **$2,600** |

### Hosting

Foundry hosted agent with 0.5 CPU and 1 GB memory: about $0.0615 an hour.

| Idle time before it stops | Billed per chat | Per month |
|---------------------------|-----------------|-----------|
| 15 minutes (default) | 20 minutes | **$1,025** |
| 2 minutes | 7 minutes | **$359** |

### Total, with the small model and 2-minute idle time

| Part | Per month |
|------|-----------|
| Model | $130 |
| Hosting | $359 |
| Azure AI Search (Basic, 2 copies) | $147 |
| **Total** | **about $640, or 1.3 cents a chat** |

Monitoring, Functions, storage and licences are extra.

**The surprise:** with a small model, **hosting costs more than the model**. One setting, the idle time, saves $666 a month.

Prices are US list prices from December 2026. Token counts and chat length are assumptions. Always check current prices.

---

## How to Cut Cost

| Do this | Effect |
|---------|--------|
| **Use a small model where it's good enough** | Up to 20 times cheaper in this example. See [Model Routing](../1-FOUNDATIONS/13-MODEL-ROUTING.md) |
| **Fewer model calls** | Use code where code is enough |
| **Shorter idle time** | Less paid waiting |
| **Send less text** | Top 5 search results, not 20. Summarize long chats |
| **Shorter answers** | Output is the expensive part |
| **Fixed text first in the prompt** | Repeated input is discounted (prompt caching) |
| **Reuse answers** | See [Semantic Caching](../1-FOUNDATIONS/12-SEMANTIC-CACHING.md) |
| **Batch for overnight work** | Half price at OpenAI's list prices, if you can wait up to a day |

---

## Is It Worth It?

Always compare with what it replaces:

```
50,000 chats × 40% solved without a person × $15 per request  =  $300,000 saved
Running cost                                                  =      $640
```

- The $15 and 40% are assumptions. Ask the customer for theirs.
- The real cost is usually **people**: building, testing and maintaining the agent.
- A wrong answer also has a cost. Include it when mistakes are expensive.

---

## Keep It Under Control

- **Set limits:** maximum tokens, maximum steps per request, and a cap per user.
- **Alert on cost per request.** A sudden jump often means the agent is stuck in a loop.
- **Set a budget alert** in Azure Cost Management.
- **Track cost per *solved* request,** not per request. A cheap agent that solves nothing is expensive.

---

## In the Interview

> "I'd estimate cost per request first: model calls times tokens times price, plus hosting time. Then I multiply by volume and add fixed services like search. For 50,000 chats on a small model that's about $640 a month, and hosting is the biggest part, not the model. I'd compare that with the cost of people doing it today, and track cost per solved request."

| Follow-up | Answer |
|-----------|--------|
| What if traffic grows 10 times? | Model and hosting grow with it. Search grows in steps. Then check quota and reserved capacity |
| What's the biggest cost risk? | A loop: the agent keeps calling tools. Limit the number of steps |
| Would you use the best model everywhere? | No. Start small, and move up only where the tests fail |

---

**Related:** [Model Routing](../1-FOUNDATIONS/13-MODEL-ROUTING.md) · [Streaming and Speed](../1-FOUNDATIONS/16-STREAMING-AND-SPEED.md) · [Tracing and Monitoring](./06f-tracing-and-monitoring.md)

**Sources:** [Hosted agent pricing](https://azure.microsoft.com/en-us/pricing/details/foundry-agent-service/) · [How each part is billed](https://learn.microsoft.com/en-us/azure/foundry/concepts/billing-concepts) · [Model prices](https://developers.openai.com/api/docs/pricing) · [Ways to reduce cost](https://learn.microsoft.com/en-us/azure/foundry/concepts/optimize-costs) · [Azure pricing calculator](https://azure.microsoft.com/pricing/calculator/)
