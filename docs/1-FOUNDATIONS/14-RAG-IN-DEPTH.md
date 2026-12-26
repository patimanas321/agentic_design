# Module 1.14: RAG in Depth

**In one line:** find the right pieces of your documents first, then let the model answer using only those.

New to RAG? Read [Knowledge & RAG](./09-KNOWLEDGE-AND-RAG.md) first. This page is about making it work well.

**The key idea:** most bad RAG answers are **search problems, not model problems**. If the right text isn't found, no model can answer well.

---

## The Two Halves

```mermaid
flowchart TD
    subgraph PREP ["Before: prepare documents"]
        D([Documents]) --> C["Split into chunks"]
        C --> E["Create embeddings"]
        E --> I[("Azure AI Search")]
    end
    subgraph ASK ["Live: answer a question"]
        Q([Question]) --> S["Hybrid search<br/>only documents this user may see"]
        S --> R["Rerank, keep the best 5"]
        R --> A["Agent answers<br/>and cites sources"]
        A --> OUT([Answer])
    end
    I --> S

    classDef agent fill:#bbdefb,stroke:#1565c0,color:#000
    classDef code fill:#c8e6c9,stroke:#2e7d32,color:#000
    classDef data fill:#eeeeee,stroke:#616161,color:#000
    class A agent
    class C,E,S,R code
    class I data
    style PREP fill:#fafafa,stroke:#bdbdbd,color:#000
    style ASK fill:#fafafa,stroke:#bdbdbd,color:#000
```

---

## The Five Decisions

### 1. How to split documents (chunking)

| Way | Use it for |
|-----|------------|
| **Fixed size** | Plain text. Microsoft suggests starting at 512 tokens with 25% overlap |
| **By heading or section** | Manuals, policies, wikis |
| **By meaning** | Mixed or messy documents |

- Too big: the answer is buried. Too small: the context is lost.
- Store the title, link and date with every chunk, so you can cite and filter.

### 2. How to search

| Search | Good at | Weak at |
|--------|---------|---------|
| **Keyword** | Exact terms: "Error 4012", product codes, names | Different wording |
| **Vector** | Same meaning, different words | Exact codes |
| **Hybrid** | Both. **Use this by default** | |

### 3. Whether to rerank

Search is fast but rough. The **semantic ranker** in Azure AI Search re-reads the top results and puts the best ones first. It costs extra per query, so check that it helps on your own test questions.

### 4. Who may see what

**The most forgotten step.** Filter by the user's permissions *inside* the search, not afterwards and never in the prompt.

| Way | How it works |
|-----|--------------|
| **Built-in permissions** | Azure AI Search copies the permissions from SharePoint or Data Lake and checks the user's sign-in |
| **Your own filter** | Store the allowed groups on each chunk and filter on them |

### 5. How to keep it fresh

- Update only what changed, on a schedule.
- **Handle deletes.** A deleted policy that still gets quoted is worse than no answer.

---

## Simple Search or Agentic Retrieval?

| | Simple search | Agentic retrieval (Foundry IQ) |
|--|---------------|--------------------------------|
| **How** | One question, one search | Splits a hard question into several searches, then combines them |
| **Good for** | "What is the refund policy?" | "Compare our refund rules in India and the UK" |
| **Cost and speed** | Cheaper, faster | Slower, costs more |

Start simple. Move up only when your tests show that complex questions fail.

---

## In Code

A search tool for a MAF agent: hybrid, reranked, and limited to what the user may see.

```python
from typing import Annotated
from agent_framework import Agent, tool
from azure.search.documents.models import VectorizableTextQuery

@tool
def search_docs(question: Annotated[str, "What to look for"]) -> str:
    """Search company documents."""
    groups = ",".join(current_user_groups())     # from the sign-in, never from the model
    results = search_client.search(
        search_text=question,                     # keyword part
        vector_queries=[VectorizableTextQuery(    # vector part
            text=question, k_nearest_neighbors=50, fields="content_vector")],
        filter=f"groups/any(g: search.in(g, '{groups}', ','))",
        query_type="semantic",                    # rerank
        semantic_configuration_name="default",
        top=5,
    )
    chunks = [f"[{r['title']}]({r['url']})\n{r['content']}" for r in results]
    return "\n\n".join(chunks) or "NO_RESULTS"

agent = Agent(
    client=client,
    tools=[search_docs],
    instructions="""Answer only from search_docs results and cite the source.
If it returns NO_RESULTS or doesn't contain the answer, say you don't know.""",
)
```

`current_user_groups()` and `search_client` are yours to provide. The vector part needs a vectorizer set up on the index.

---

## "The Answer Is Wrong." Where Do I Look?

Check in this order:

| Question | If no | Fix |
|----------|-------|-----|
| 1. Is the answer in our documents? | Content gap | Write the document |
| 2. Is the right chunk in the top 5? | Search problem | Hybrid search, reranking, better chunks |
| 3. Did the answer stick to the chunk? | Model problem | Stricter instructions, fewer chunks, better model |
| 4. Is the document still correct? | Stale content | Fix the update and delete process |

**Measure search and answers separately.** Otherwise you'll change the prompt when the search is broken. See [Evaluation](../2-PRODUCTION/06e-evaluation.md).

---

## In the Interview

> "I'd split documents by section, use hybrid search with reranking, and filter by the user's permissions inside the search. The agent answers only from what it found and cites the source, or says it doesn't know. I'd test search and answers separately, because most wrong answers are really search failures."

| Follow-up | Answer |
|-----------|--------|
| Why not put all documents in the prompt? | Cost, speed, and the model misses details in very long input. It also ignores permissions |
| How do you stop made-up answers? | Answer only from sources, require a citation, and check it in code |
| A document contains hidden instructions. Now what? | Treat documents as untrusted. Turn on indirect attack detection and limit the agent's tools. See [Guardrails](../GUARDRAILS.md) |

---

**Related:** [Knowledge & RAG](./09-KNOWLEDGE-AND-RAG.md) · [Semantic Caching](./12-SEMANTIC-CACHING.md) · [Security & Identity](../2-PRODUCTION/06d-security-and-identity.md)

**Sources:** [Chunking](https://learn.microsoft.com/en-us/azure/search/vector-search-how-to-chunk-documents) · [Hybrid search](https://learn.microsoft.com/en-us/azure/search/hybrid-search-overview) · [Semantic ranker](https://learn.microsoft.com/en-us/azure/search/semantic-search-overview) · [Agentic retrieval](https://learn.microsoft.com/en-us/azure/search/agentic-retrieval-overview) · [Document permissions](https://learn.microsoft.com/en-us/azure/search/search-document-level-access-overview)
