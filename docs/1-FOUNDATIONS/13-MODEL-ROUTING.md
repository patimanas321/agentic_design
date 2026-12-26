# Module 1.13: Model Routing

**In one line:** send easy requests to a small, cheap model and hard ones to a strong model, instead of using one model for everything.

```
"What are your opening hours?"              → small model: fast, cheap
"Compare these two contracts for risk"      → strong model: slower, better
```

---

## Why It's Needed

| Problem with one model | How routing helps |
|------------------------|-------------------|
| **Strong model for everything** | You overpay for easy questions, and they're slower |
| **Small model for everything** | Hard questions get poor answers |
| **One model fails or is busy** | Another model can answer |
| **New models keep arriving** | You can switch without changing code |

An agent makes many model calls for one task. Picking a tool is easy; planning is hard. They don't need the same model.

---

## Three Ways to Do It

| Way | Who picks the model | Use it when |
|-----|---------------------|-------------|
| **1. Fixed in code** | You, per step or agent | You know in advance which step is hard. **Start here** |
| **2. Foundry Model Router** | Microsoft's routing model, per request | Easy and hard questions arrive mixed, such as open chat |
| **3. API Management** | Gateway rules: priority, weight, failures | You need failover or load sharing across deployments. It doesn't judge difficulty |

You can combine them, for example fixed models for known steps and Model Router for open chat.

---

## How Foundry Model Router Works

You call one deployment, `model-router`. It reads the prompt, judges how hard it is, and passes it to a suitable model.

```mermaid
flowchart TD
    A["Your MAF agent"] --> R{{"model-router<br/>how hard is this?"}}
    R -->|easy| S["Small model"]
    R -->|hard| L["Strong model"]
    S --> OUT(["Answer + name of<br/>the model used"])
    L --> OUT
    S -.->|fails| N["Next best model"]
    L -.->|fails| N
    N --> OUT

    classDef agent fill:#bbdefb,stroke:#1565c0,color:#000
    classDef gate fill:#fff9c4,stroke:#f57f17,color:#000
    classDef managed fill:#eeeeee,stroke:#616161,color:#000
    class A agent
    class R gate
    class S,L,N managed
```

### Routing modes

| Mode | What it picks | Good for |
|------|---------------|----------|
| **Balanced** (default) | Cheapest model that is nearly as good as the best | Most agents |
| **Quality** | The best model, ignoring cost | Legal, medical, complex reasoning |
| **Cost** | Cheapest model, allowing a slightly bigger quality drop | Classification, simple Q&A |

---

## How to Implement It

### Option 1: Fixed in code

Give each agent the model its job needs.

```python
classifier = Agent(client=small_model_client, instructions="Classify the ticket.")
analyst = Agent(client=strong_model_client, instructions="Investigate the issue.")
```

### Option 2: Foundry Model Router

**Step 1. Deploy it.** In the Foundry portal: **Discover → Models → model-router → Deploy → Custom settings**.

- Choose the routing mode.
- Choose **Route to a subset of models** and pick only models your company has approved. Pick at least two, so failover works.
- Set the content filter. One filter covers every model behind the router.

**Step 2. Use its name as the model.** Nothing else in the agent changes.

```python
import os
from agent_framework import Agent
from agent_framework.foundry import FoundryChatClient
from azure.identity import DefaultAzureCredential

agent = Agent(
    client=FoundryChatClient(
        project_endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"],
        model="model-router",              # your deployment name
        credential=DefaultAzureCredential(),
    ),
    instructions="You are a helpful assistant.",
)

result = await agent.run("Compare these two plans for a team of 50.")
print(result.raw_representation.raw_representation.model)   # which model answered
```

**Step 3. Test before switching.** Run the same questions through Model Router and your current model in **Foundry Evaluation**. Compare quality, cost and speed.

**Step 4. Watch it.** The deployment's **Monitor** tab shows which models were used and the cost against using one model.

**Different needs per agent?** Give each one its own router deployment, such as Cost mode for a classifier and Quality mode for an analyst.

---

## Watch Out For

| Point | What to do |
|-------|------------|
| **Extra fee** | You pay a routing fee on input tokens, plus the chosen model. If you already use the cheapest model, routing can't save you money |
| **Data location** | Global Standard can process data in any region. If data must stay in one country, use a fixed regional deployment instead |
| **Changing models mid-chat** | Style can shift and prompt caching is lost. Session affinity keeps one model, but it's in preview |
| **Long prompts** | The safe limit is the smallest context window in the group. Pick only large-context models if you need long input |
| **Dropped settings** | If the chosen model doesn't support a setting such as `temperature`, it's ignored |
| **Harder to debug** | Log the model name with every answer |

---

## In the Interview

> "I wouldn't use one model for everything. Where the step is known, I fix the model: a small one to classify, a strong one to investigate. For open chat, where I can't tell in advance, I'd use Foundry's Model Router in Balanced mode, limited to approved models. I'd compare it with a single model on my test set before switching, and log which model answered."

| Follow-up | Answer |
|-----------|--------|
| Why not use the router everywhere? | A known step doesn't need a routing decision. Fixed is cheaper and easier to test |
| What if it picks a weak model for a hard question? | Test by question type, then use Quality mode or remove the weak models |
| How is this different from semantic caching? | [Caching](./12-SEMANTIC-CACHING.md) skips the model. Routing picks which model to call. Check the cache first, then route |

---

**Related:** [Semantic Caching](./12-SEMANTIC-CACHING.md) · [Azure Services for Agents](./04b-azure-services-for-agents.md)

**Sources:** [Model Router overview](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/model-router) · [Use it with agents](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/model-router-agents) · [Routing modes and subsets](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/model-router-configure) · [Evaluate it](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/evaluate-model-router) · [Pricing](https://azure.microsoft.com/pricing/details/ai-foundry-models/model-router/)
