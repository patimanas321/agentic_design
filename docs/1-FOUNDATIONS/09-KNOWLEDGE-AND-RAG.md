# Module 1.9: Knowledge & RAG - Grounding Agents in Data

## The Idea

Agents hallucinate facts they don't know. RAG fixes this:

1. **Retrieve** relevant data from your sources
2. **Augment** the prompt with that data
3. **Generate** grounded answers

```
"What's the refund policy?" 
  → Search knowledge base → Find "30 days" 
  → Inject into prompt 
  → Agent: "30 days (from docs)"
```

---

## Retrieval Options

### Option 1: Azure AI Search (Foundry IQ)

**Managed retrieval service** with agentic capabilities built-in.

```python
from agent_framework import Agent

# Agent uses Foundry IQ knowledge base
agent = Agent(
    client=your_model_client,
    model="gpt-4",
    instructions="Use knowledge_base tool to answer questions. Cite sources.",
    tools=[
        knowledge_base_tool,  # Connects to Foundry IQ
    ],
)
```

**When to use**: Production, managed service, complex queries, enterprise

**What Foundry IQ does**:
- Agentic retrieval: Decomposes complex queries into subqueries
- Hybrid search: Vector + keyword automatically
- Reranking and semantic understanding
- Multi-language support
- Document extraction (OCR, images, PDFs)

---

### Option 2: Custom Retrieval Tools

**You build the retrieval logic** (simpler, more control).

```python
from agent_framework import Agent

# Custom retrieval tools
def search_docs(query: str) -> str:
    """Find relevant documents (you implement this)."""
    embeddings = client.embeddings.create(input=query)
    results = your_vector_store.search(embeddings, top_k=5)
    
    output = ""
    for idx, doc in enumerate(results):
        output += f"[{idx}] {doc['title']}: {doc['text']}\n"
    return output

agent = Agent(
    client=your_model_client,
    model="gpt-4",
    instructions="Use search_docs to find facts. Always cite sources.",
    tools=[search_docs],
)
```

**When to use**: Prototyping, simple queries, existing data infrastructure

---

## Retrieval Patterns

### Vector Search (Semantic)
Good for paraphrased or complex questions.

### Keyword Search (Exact)
Good for FAQs, specific terms, speed.

### Hybrid (Both)
Best quality: combine vector + keyword results.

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

- Use Foundry IQ for production (managed service)
- Keep search results to top 5 (context is expensive)
- Always cite sources
- Test retrieval quality before deploying
- Combine RAG with skills for complete coverage

**Go deeper**: [RAG in Depth](./14-RAG-IN-DEPTH.md) — Chunking, hybrid search, permissions and fixing wrong answers.

**Next**: [Prompt Engineering](./10-PROMPT-ENGINEERING.md) — Write clear agent instructions.
