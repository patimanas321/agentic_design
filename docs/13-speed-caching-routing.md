# 13. Speed, Caching and Model Routing

**Streaming makes it feel fast. Fewer model calls make it be fast.**

## Make it really fast (in this order)

1. **Fewer model calls.** Use code where code is enough
2. **Shorter answers.** Writing the output is the slowest part
3. **Smaller model** for easy steps
4. **Reuse answers** (caching)
5. **Run tools at the same time**

## Make it feel fast

- **Stream** the answer. Don't stream if code must check it first
- **Show progress:** "Looking up your order..."
- **Over a minute?** Reply "I'm on it" and send the result later

## Caching

| | Semantic cache | Prompt cache |
|--|----------------|--------------|
| **Reuses** | The final answer to a *similar* question | The model's work on the *same* opening text |
| **Model called?** | No | Yes, at a lower input price |
| **Setup** | Azure Managed Redis, in code or API Management | Automatic. Put fixed text first |
| **Risk** | Wrong answer if the match is loose | None |

**Semantic cache rules:** strict match, separate by who may see it, set an expiry, clear it when documents change. Never cache personal answers or actions.

## Which model?

**Start small. Move up only where tests fail.**

| Way | Use it when |
|-----|-------------|
| **Fixed per step** | You know which step is hard. Default |
| **Foundry Model Router** | Easy and hard questions arrive mixed |
| **API Management** | Failover or sharing load between deployments |

Router modes: **Balanced**, **Quality**, **Cost**. It adds a fee, and may process data in other regions.

## Scale: what breaks first?

**Usually the model's token limit.** Requests per minute × tokens per request = tokens you need.

Then: queue the work, use a smaller model, cache, ask for more quota, or reserve capacity. **People chatting go first, email can wait.**

## If something is down

| Down | Do |
|------|----|
| **Model busy** | Wait and retry, then another model |
| **Search or tool** | Say so, offer a ticket. Never guess |
| **Keeps failing** | Dead-letter queue, then a person |

> **Say:** "I'd look at a trace first. Usually it's too many model calls or long answers."
