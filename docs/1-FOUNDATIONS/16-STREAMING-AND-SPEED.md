# Module 1.16: Streaming and Speed

**In one line:** streaming makes an agent *feel* fast. Fewer model calls and shorter answers make it *be* fast.

You usually need both.

---

## Where Does the Time Go?

```
"Where is my order?"

  Model decides to use a tool       ██████
  Tool looks up the order           ███
  Model writes the answer           ████████████
                                    ↑ user sees nothing until here, without streaming
```

For one model call:

> **Total time = time to first word + (time per word × number of words)**

So **long answers are slow answers**. Output length matters much more than prompt length.

---

## Make It Feel Fast

### 1. Stream the answer

Show words as they are written. The total time doesn't change, but the user starts reading sooner.

### 2. Show what it's doing

The longest silence is while tools run. "Looking up your order..." is better than a spinner.

```python
STATUS = {"get_order": "Looking up your order..."}

async def reply(agent, question, send):
    async for update in agent.run(question, stream=True):
        for item in update.contents:
            if item.type == "function_call" and item.name in STATUS:
                await send(STATUS[item.name])
            elif item.type == "text":
                await send(item.text)
```

### 3. Don't make them wait at all

For work longer than about a minute, reply "I'm on it" and send the result later in Teams or email. Foundry supports this with **background mode**.

---

## Make It Really Fast

In order of effect:

| Do this | Why it helps |
|---------|--------------|
| **1. Fewer model calls** | Each step waits for the one before. Use code where code is enough |
| **2. Shorter answers** | Output is the slowest part. Ask for 3 sentences and set a limit |
| **3. Smaller model for easy steps** | See [Model Routing](./13-MODEL-ROUTING.md) |
| **4. Reuse answers** | See [Semantic Caching](./12-SEMANTIC-CACHING.md) |
| **5. Run tools at the same time** | Three look-ups in parallel take as long as the slowest one |
| **6. Lower the reasoning effort** | Reasoning models think before the first word. Easy tasks don't need it |
| **7. Put fixed text first in the prompt** | Prompt caching then reuses it |
| **8. Keep the agent warm** | A new hosted session has to start up first. A longer idle timeout avoids that, but [you pay for idle time](../2-PRODUCTION/06g-cost-estimation.md) |

---

## When Not to Stream

| Situation | Why |
|-----------|-----|
| **Code must check the answer first** | You can't take back words the user has already read |
| **The result goes to code, not a person** | Nobody is watching |
| **Strict content safety** | See below |

**Streaming and guardrails:** Foundry offers two modes for hosted agents.

| Mode | What happens |
|------|--------------|
| **Default** | Text is held briefly, checked, then shown. Safer, slightly slower |
| **Asynchronous** | Text is shown at once and checked in the background. Faster, but the user may see something before it's stopped |

**A good compromise:** stream the *status* messages, check the answer, then show it all at once.

---

## Measure It

| Measure | What it tells you |
|---------|-------------------|
| **Time to first word** | How fast it feels |
| **Total time** | How fast it is |
| **P95, not average** | What your unlucky users get |

Set targets for both, such as first word under 2 seconds and full answer under 10. Use [traces](../2-PRODUCTION/06f-tracing-and-monitoring.md) to see which step is slow before changing anything.

---

## In the Interview

> "First I'd look at a trace to see where the time goes. Usually it's too many model calls or long answers, so I cut those. For the user, I stream the answer and show what the agent is doing while tools run. If code must check the answer first, I don't stream it. I show progress instead."

| Follow-up | Answer |
|-----------|--------|
| It takes 20 seconds. What do you do? | Trace it, remove model calls, run tools in parallel, shorten the answer. Then stream |
| Does streaming cut cost? | No. Same tokens, same time |
| What if the connection drops halfway? | Save the finished answer on the server and let the app fetch it again |

---

**Related:** [Model Routing](./13-MODEL-ROUTING.md) · [Semantic Caching](./12-SEMANTIC-CACHING.md) · [Tracing](../2-PRODUCTION/06f-tracing-and-monitoring.md)

**Sources:** [Latency in Azure OpenAI](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/latency) · [Streaming in MAF](https://learn.microsoft.com/en-us/agent-framework/concepts/agents/running-agents) · [Guardrails and streaming](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agent-guardrails) · [Hosted agents and background mode](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
