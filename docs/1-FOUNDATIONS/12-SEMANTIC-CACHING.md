# Module 1.12: Semantic Caching

**In one line:** if someone already asked the same thing in different words, return the saved answer instead of calling the model again.

```
"How do I reset my password?"     → model answers, answer is saved
"I forgot my password, help"      → same meaning → saved answer, no model call
```

A normal cache needs the exact same text. A semantic cache compares **meaning**, using embeddings.

---

## Why It's Needed

| Problem | How it helps |
|---------|--------------|
| **Slow** | A saved answer skips the model and all its tool calls |
| **Model limits** | Fewer calls, so you hit your token quota later at peak |
| **Cost** | No chat model tokens for repeated questions |

It pays off only when **many people ask the same things** and the answers **don't change often**. Think FAQs, policies and how-to questions.

---

## How It Works

```mermaid
flowchart TD
    Q([Question]) --> E["Turn it into an embedding"]
    E --> S["Search Azure Managed Redis<br/>same audience only"]
    S --> C{{"Close enough<br/>in meaning?"}}
    C -->|yes| HIT(["Return saved answer"])
    C -->|no| AG["Run the agent"]
    AG --> ST["Save question and answer<br/>with an expiry time"]
    ST --> OUT([Return answer])

    classDef agent fill:#bbdefb,stroke:#1565c0,color:#000
    classDef code fill:#c8e6c9,stroke:#2e7d32,color:#000
    classDef gate fill:#fff9c4,stroke:#f57f17,color:#000
    class AG agent
    class E,S,ST code
    class C gate
```

---

## How to Implement It

### Step 1: Create Azure Managed Redis

| Setting | Value |
|---------|-------|
| **Module** | RediSearch. Turn it on at creation; you can't add it later |
| **Clustering policy** | Enterprise or Non-clustered. RediSearch doesn't work with OSS |
| **Sign-in** | Microsoft Entra ID, over TLS |

### Step 2: Pick where the cache lives

| Option | Use it when |
|--------|-------------|
| **In your code**, with the RedisVL library | You run an agent. It saves the whole answer, so a hit skips every model and tool call |
| **In API Management**, with a policy | Apps call a model directly and you want no code changes |

### Step 3a: In your code

```bash
pip install redisvl redis redis-entraid openai
```

```python
import os
from redis import Redis
from redis_entraid.cred_provider import create_from_default_azure_credential
from redisvl.extensions.cache.llm import SemanticCache
from redisvl.query.filter import Tag
from redisvl.utils.vectorize import AzureOpenAITextVectorizer

cache = SemanticCache(
    name="faq_cache_v1",          # change the version to start fresh
    distance_threshold=0.1,       # lower = stricter match
    ttl=3600,                     # answers expire after 1 hour
    filterable_fields=[{"name": "audience", "type": "tag"}],
    redis_client=Redis(
        host=os.environ["AZURE_MANAGED_REDIS_HOST"],
        port=10000,
        ssl=True,
        credential_provider=create_from_default_azure_credential(
            ("https://redis.azure.com/.default",)
        ),
    ),
    vectorizer=AzureOpenAITextVectorizer(
        model="text-embedding-3-small",   # your deployment name
        api_config={
            "azure_endpoint": os.environ["AZURE_OPENAI_ENDPOINT"],
            "api_version": os.environ["OPENAI_API_VERSION"],
            "api_key": os.environ["AZURE_OPENAI_API_KEY"],
        },
    ),
)
```

```python
async def answer(question: str, audience: str) -> str:
    hits = cache.check(
        prompt=question,
        filter_expression=Tag("audience") == audience,
    )
    if hits:
        return hits[0]["response"]

    result = await agent.run(question)    # your MAF agent
    cache.store(
        prompt=question,
        response=result.text,
        filters={"audience": audience},
    )
    return result.text
```

`audience` is who may see the answer, such as `public` or `finance`. Take it from the user's sign-in, never from the message.

### Step 3b: In API Management

Connect Redis as the external cache, then add two policies:

```xml
<inbound>
    <base />
    <llm-semantic-cache-lookup score-threshold="0.05"
        embeddings-backend-id="embeddings-backend"
        embeddings-backend-auth="system-assigned">
        <vary-by>@(context.Subscription.Id)</vary-by>
    </llm-semantic-cache-lookup>
    <rate-limit calls="10" renewal-period="60" />
</inbound>
<outbound>
    <llm-semantic-cache-store duration="3600" />
    <base />
</outbound>
```

`vary-by` here separates answers by API subscription. If one app serves many users, use their group instead.

The two options use different threshold scales, so don't copy the number from one to the other.

---

## Four Rules

| Rule | Why |
|------|-----|
| **Start strict, loosen slowly** | "Enable MFA" and "disable MFA" look similar but need opposite answers |
| **Separate by audience** | Otherwise one user can get another user's answer |
| **Set an expiry time** | Prices: minutes. FAQs: hours or days |
| **Start fresh after a change** | New model, prompt or article means old answers may be wrong |

**Never cache:** personal answers ("where is my order?"), live data, or anything that takes an action, such as a refund.

**Before going live:** test with pairs that *should* match and pairs that *must not*. Then watch the hit rate and wrong-answer reports.

---

## Don't Confuse It With Prompt Caching

| | Semantic caching | Prompt caching |
|--|------------------|----------------|
| **What is reused** | The final answer | The model's work on the start of the prompt |
| **Model still called?** | No | Yes, with cheaper input |
| **Match** | Similar meaning | Same first 1,024+ tokens |
| **Who sets it up** | You | On by default for supported Azure OpenAI models |
| **Can return another question's answer?** | Yes, if the match is too loose | No |

You can use both: they solve different problems.

---

## In the Interview

> "Many users ask the same questions in different words, so I'd put a semantic cache in front of the agent, using Azure Managed Redis. If a new question is close enough in meaning, and the user is allowed to see it, I return the saved answer. I'd only cache shared, stable answers, keep the match strict, and set an expiry time."

| Follow-up | Answer |
|-----------|--------|
| What's the biggest risk? | Returning a wrong answer because two questions look alike. Keep it strict and test it |
| Does it always save money? | No. Every question still needs an embedding, and Redis runs all day. In [Q1](../../designs/Q1-CUSTOMER-SUPPORT-ROUTER.md) the model costs only about $30 a month, so the reason would be speed and quota |
| What if Redis is down? | Skip the cache and call the agent, with a rate limit to protect the model |

---

**Related:** [Memory](./06-MEMORY.md) · [Knowledge & RAG](./09-KNOWLEDGE-AND-RAG.md) · [Context Engineering](./11-CONTEXT-ENGINEERING.md)

**Sources:** [Azure Managed Redis semantic cache](https://learn.microsoft.com/en-us/azure/redis/tutorial-semantic-cache) · [API Management semantic caching](https://learn.microsoft.com/en-us/azure/api-management/azure-openai-enable-semantic-caching) · [Prompt caching](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/prompt-caching) · [RedisVL cache](https://docs.redisvl.com/en/latest/user_guide/03_llmcache.html)
