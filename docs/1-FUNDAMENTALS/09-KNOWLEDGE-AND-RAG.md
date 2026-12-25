# Module 1.9: Knowledge & RAG - Grounding Agents in Data

## The Idea

Agents hallucinate facts they don't know. RAG fixes this:

1. **Retrieve** relevant data from your sources
2. **Augment** the prompt with that data
3. **Generate** grounded answers

```
"What's the refund policy?" 
  → Search docs → Find "30 days" 
  → Inject into prompt 
  → Agent: "30 days【0:0†Policy Doc】"
```

---

## Implementation in Foundry

Add retrieval **tools** to your Foundry agent. Tools are defined in your Foundry project and agents reference them:

```python
from agent_framework import FoundryAgent

agent = FoundryAgent(
    project_endpoint="https://your-account.services.ai.azure.com/api/projects/your-project",
    model="gpt-4",
    credential=AzureCliCredential(),
)

# Agent uses tools defined in Foundry project:
# - search_docs_tool: Searches product documentation
# - query_database_tool: Queries internal database
# (Tools configured in Foundry, agent calls them automatically)
```

When the agent needs to answer a question, it calls your retrieval tools and injects results into context.

---

## Three Retrieval Patterns

### 1. Vector Search (Semantic)

```python
def search_docs(query: str) -> str:
    """Find semantically similar documents."""
    embeddings = client.embeddings.create(input=query)
    results = vector_store.search(embeddings, top_k=5)
    
    output = ""
    for idx, doc in enumerate(results):
        output += f"【{idx}†{doc['source']}】 {doc['text']}\n"
    return output
```

**When**: Complex questions, paraphrasing

---

### 2. Keyword Search (Exact)

```python
def search_faqs(query: str) -> str:
    """Find exact keyword matches."""
    results = keyword_index.search(query, top_k=5)
    
    return "\n".join([f"Q: {r['question']}\nA: {r['answer']}" for r in results])
```

**When**: FAQs, structured data, speed matters

---

### 3. Hybrid (Both)

```python
def search_all(query: str) -> str:
    """Combine vector + keyword results."""
    vector_results = vector_store.search(query, top_k=3)
    keyword_results = keyword_index.search(query, top_k=3)
    
    combined = deduplicate(vector_results + keyword_results)
    
    output = ""
    for idx, doc in enumerate(combined[:5]):
        output += f"【{idx}†{doc['source']}】 {doc['text']}\n"
    return output
```

**When**: Production, best quality

---

## Knowledge ≠ Memory

| Aspect | Knowledge (RAG) | Memory |
|--------|-----------------|--------|
| **Data** | Org facts (policies, docs) | User history |
| **Shared** | Yes, across all users | No, per-user |
| **Tool** | Search tool | Conversation history |
| **Never** | Write LLM output to knowledge | ✓ Fine to write to memory |

---

## Best Practices

- Keep search results to top 5 (context is expensive)
- Always cite sources: `【index†source_name】`
- Test retrieval quality before deploying
- Combine RAG with skills for complete coverage

**Next**: [Prompt Engineering](./10-PROMPT-ENGINEERING.md) — Write clear agent instructions.
