# 6. RAG

**Find the right text first, then answer using only that.** Most wrong answers are search problems, not model problems.

```mermaid
flowchart TD
    D([Documents]) --> C["Split, embed"] --> I[("Azure AI Search")]
    Q([Question]) --> S["Hybrid search<br/>only what this user may see"]
    I --> S
    S --> R["Rerank, keep top 5"]
    R --> A["Agent answers<br/>and cites the source"]

    classDef agent fill:#bbdefb,stroke:#1565c0,color:#000
    classDef code fill:#c8e6c9,stroke:#2e7d32,color:#000
    classDef data fill:#eeeeee,stroke:#616161,color:#000
    class A agent
    class C,S,R code
    class I data
```

## The choices

| Decision | Choose |
|----------|--------|
| **Splitting** | By heading for manuals and policies. Fixed size for plain text: start at 512 tokens with 25% overlap |
| **Search** | **Hybrid**: keyword finds "Error 4012", vector finds the same meaning in other words |
| **Rerank** | Yes, if it helps on your test questions. Costs extra per query |
| **Permissions** | Filter **inside** the search, using the user's sign-in |
| **Freshness** | Update only what changed. **Handle deleted documents** |
| **Hard questions** | Agentic retrieval splits them into several searches. Slower and dearer, so start simple |

## "The answer is wrong." Check in this order

| Ask | If no, fix |
|-----|------------|
| 1. Is the answer in our documents? | Write the document |
| 2. Was the right text in the top 5? | Search or splitting |
| 3. Did the answer stick to the text? | Instructions or model |
| 4. Is the document still correct? | Update process |

## What goes wrong

- Showing a document the user isn't allowed to see
- Quoting a deleted policy
- Answering when nothing was found: it must say "I don't know"
- Hidden instructions inside a document ([guardrails](./08-guardrails.md))

**Why not put everything in the prompt?** Cost, speed, missed details, and no permissions.

> **Say:** "Hybrid search with reranking, filtered by the user's permissions. It cites its source or says it doesn't know. I test search and answers separately."
