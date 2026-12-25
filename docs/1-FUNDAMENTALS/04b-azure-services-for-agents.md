# Module 1.4: Azure Services for Agents

## Overview

Building production agents requires multiple Azure services working together. This module covers the core services and how to combine them in real scenarios.

---

## 🔍 Azure AI Search (Foundry IQ)

**Purpose**: Managed retrieval service for RAG and knowledge bases.

### Core Capabilities

| Feature | Description |
|---------|-------------|
| **Indexing** | Automatically processes docs (PDFs, images, text via OCR) |
| **Hybrid Search** | Vector (semantic) + keyword (BM25) simultaneously |
| **Agentic Retrieval** | LLM decomposes complex queries into subqueries, executes in parallel |
| **Reranking** | Semantic reranking of results for relevance |
| **Multi-language** | 50+ language analyzers |
| **Document Processing** | OCR, image extraction, layout understanding |

### When to Use

✅ **Production RAG systems** - Managed, enterprise-grade  
✅ **Complex queries** - Agentic retrieval handles multi-step reasoning  
✅ **Large document sets** - Scales to millions of documents  
✅ **Multiple data sources** - Federate across databases, files, APIs  

❌ **Quick prototypes** - Overkill for simple use cases  
❌ **Real-time streaming** - Not designed for live feeds  

### Architecture: Classic RAG vs Agentic Retrieval

**Classic RAG** (Simple)
```
User Query
   ↓
Search (1 query)
   ↓
LLM generates answer
   ↓
Return result
```

**Agentic Retrieval** (Complex Queries)
```
User Query
   ↓
LLM Plans: "I need X from source A, Y from source B"
   ↓
Execute Subqueries in Parallel
   ↓
Rerank + Merge Results
   ↓
LLM generates unified answer
   ↓
Return result + source citations
```

### Interview Example: Customer Support Agent

**Requirement**: Agent answers customer questions using company policies, KB articles, and ticket history.

**Architecture**:
```python
from azure.search.documents import SearchClient
from azure.search.documents.indexes import SearchIndexClient
from agent_framework import Agent

# 1. Create index with documents
search_client = SearchClient(
    endpoint="https://my-search.search.windows.net",
    index_name="knowledge-base",
    credential=credential
)

# 2. Documents automatically indexed with:
# - Embeddings (via vectorizer)
# - Text content (keyword indexed)
# - Metadata (source, date, category)

# 3. Agent uses retrieval tool
def search_knowledge_base(query: str) -> str:
    """Search company knowledge base."""
    results = search_client.search(
        search_text=query,
        vector_queries=[
            {
                "kind": "vector",
                "vector": embeddings_model.embed(query),
                "k": 5
            }
        ],
        # Hybrid search: semantic + keyword
    )
    
    output = ""
    for idx, result in enumerate(results):
        output += f"[{idx}] {result['title']}\n{result['content']}\n"
    return output

# 4. Create agent
agent = Agent(
    client=your_model_client,
    model="gpt-4",
    instructions="""You are customer support. Answer using the knowledge base.
Always cite sources: [0] Title
If not found, say 'I don't have that information'""",
    tools=[search_knowledge_base],
)
```

**Key Design Decisions**:
- Use **hybrid search** for high relevance (semantic + exact matches)
- Limit to **top 5 results** (context is expensive)
- Always **cite sources** for credibility
- Use **semantic reranking** for complex questions

---

## 🏢 Azure AI Foundry

**Purpose**: Platform for building, deploying, and managing agents at scale.

### Core Features

| Feature | Purpose |
|---------|---------|
| **Agent Hosting** | Deploy agents as managed services (auto-scaling) |
| **Tool Management** | Centralized toolbox; versioning; access control |
| **Monitoring & Observability** | Logs, metrics, traces; debug agent behavior |
| **Versioning & Rollback** | Tag versions; A/B test; rollback instantly |
| **Model Routing** | Direct requests to specific models or model groups |
| **Safety & Compliance** | Input/output filtering; audit logs; RBAC |

### Deployment Options in Foundry

**1. Prompt Agents** (No code)
```
Write instructions + select tools → Deploy → Live in minutes
```
Best for: Simple Q&A, FAQs, non-technical users

**2. Hosted Agents** (Your code)
```
Write Python Agent → Package → Deploy to Foundry → Scales automatically
```
Best for: Complex logic, integrations, long-running tasks

**3. Voice Prompt Agents** (Real-time audio)
```
Instructions + voice config → Deploy → Handle live calls
```
Best for: Phone support, voice assistants

### Interview Example: Document Processing Agent

**Requirement**: Agent processes customer documents, extracts data, routes to right department.

**Using Foundry**:
```python
# Your Agent (deployed to Foundry)
from agent_framework import Agent

class DocumentProcessingAgent:
    def __init__(self):
        self.agent = Agent(
            client=your_model_client,
            model="gpt-4",
            instructions="""You are a document processor.
1. Use extract_data tool to analyze uploaded document
2. Classify into category (invoice, contract, etc.)
3. Route to appropriate team""",
            tools=[
                extract_data_tool,
                classify_document_tool,
                send_to_department_tool,
            ]
        )
    
    async def handle_document(self, file_url: str, metadata: dict):
        session = self.agent.create_session()
        result = await self.agent.run(
            f"Process this document: {file_url}",
            session=session
        )
        return result

# Deploy to Foundry:
# 1. Push to repo → Foundry CI/CD
# 2. Auto-scales on demand
# 3. Get monitoring dashboard + logs
# 4. Version control + rollback
```

**Foundry Benefits**:
- Auto-scaling (handle traffic spikes)
- Instant rollback if issues
- Built-in observability (see agent reasoning)
- Versioning (A/B test prompts)

---

## 🧠 Azure Cognitive Services

**Purpose**: Vision, Speech, Language capabilities for agent inputs.

### Key Services for Agents

| Service | Use in Agents |
|---------|---------------|
| **Document Intelligence** | Extract tables, forms, handwriting from documents |
| **Speech-to-Text** | Convert voice input to text for agents |
| **Text-to-Speech** | Generate voice responses |
| **Vision** | Analyze images; OCR; extract text |
| **Language** | Entity extraction, sentiment, PII detection |

### Interview Example: Multimodal Support Agent

**Scenario**: Customer uploads image of damaged product, asks for refund.

**Agent Flow**:
```
Customer Input (Image + Text)
   ↓
Vision → "Damaged packaging, missing items"
   ↓
Agent searches: "Damage claim policy"
   ↓
Decision: "Approve refund"
   ↓
Text-to-Speech: "Refund approved, $XX will be processed"
```

**Code**:
```python
from azure.ai.vision.imageanalysis import ImageAnalysisClient
from agent_framework import Agent

# 1. Vision tool
def analyze_image(image_url: str) -> str:
    """Analyze product damage in image."""
    client = ImageAnalysisClient(
        endpoint=endpoint,
        credential=credential
    )
    
    result = client.analyze_from_url(
        image_url,
        visual_features=["objects", "text"]  # Detect items + text
    )
    
    description = "Image contains: "
    for obj in result.objects.list():
        description += f"{obj.name}, "
    
    return description

# 2. Create agent
agent = Agent(
    client=your_model_client,
    model="gpt-4",
    instructions="""Customer damaged product support.
1. Use analyze_image to see damage
2. Check damage_policy_tool for coverage
3. Authorize refund if covered""",
    tools=[
        analyze_image,
        damage_policy_tool,
        process_refund_tool,
    ]
)
```

---

## 🤖 Azure OpenAI

**Purpose**: Deploy and manage LLM models at scale.

### Key Capabilities

| Feature | Purpose |
|---------|---------|
| **Model Deployment** | Deploy specific model versions |
| **Quota Management** | Control rate limits, costs |
| **Fine-tuning** | Customize models on your data |
| **Embedding Models** | Generate vectors for semantic search |
| **Content Filtering** | Automatic input/output safety |

### Common Patterns

**1. Multi-Model Setup**
```python
# Route based on task complexity
agent = Agent(
    client=your_model_client,  # Can have multiple models
    model="gpt-4",             # For reasoning
    tools=[
        {
            "name": "summarize",
            "model": "gpt-3.5",  # Cheaper for simple summaries
        }
    ]
)
```

**2. Embedding for Retrieval**
```python
# Used by Azure AI Search for vector search
embedding_client = AzureOpenAIEmbeddings()
embeddings = embedding_client.embed_query("customer question")
# Shape: [1536] for text-embedding-3-small
```

**3. Fine-tuning for Domain**
```python
# After basic agent works, fine-tune on internal data
# Improves performance on company-specific scenarios
fine_tuned_model = client.fine_tuning.create(
    model="gpt-4",
    training_data="internal_conversations.jsonl"
)
```

---

## 🔗 End-to-End: Enterprise Customer Support Agent

**Scenario**: Large company with:
- 1000+ support documents
- 24/7 customer support (voice + chat)
- Multi-language customers
- Complex routing (escalation, refunds, billing)

### Architecture Diagram

```
Customer Input (Voice/Chat)
        ↓
   Speech-to-Text (if voice)
        ↓
    Agent (Azure AI Foundry Hosted Agent)
        ├─→ Azure AI Search (Foundry IQ)
        │   ├─ Policies & FAQs
        │   ├─ Previous tickets
        │   └─ Billing info
        ├─→ Document Intelligence
        │   └─ Extract from customer docs
        ├─→ Language Service
        │   ├─ Entity extraction (company name, order ID)
        │   ├─ Sentiment detection
        │   └─ PII detection (redact in logs)
        └─→ Azure OpenAI
            └─ Reasoning + response generation
        ↓
    Decision: Handle / Escalate
        ├─→ If handle: Text-to-Speech response
        ├─→ If escalate: Queue to human agent
        └─→ Log to ticketing system
        ↓
    Customer Response
```

### Implementation Strategy

**Phase 1: MVP (Week 1-2)**
```python
agent = Agent(
    client=azure_openai_client,
    model="gpt-4",
    instructions="Support agent. Use knowledge_base tool to answer.",
    tools=[
        knowledge_base_search,  # Azure AI Search
        escalate_to_human,
    ]
)
# Deploy as Prompt Agent (no code version first)
```

**Phase 2: Enhanced (Week 3-4)**
```python
# Add document processing
agent = Agent(
    tools=[
        knowledge_base_search,
        document_processor,  # Azure Doc Intelligence
        sentiment_analyzer,  # Azure Language Service
        escalate_to_human,
    ]
)
# Deploy as Hosted Agent (more control)
```

**Phase 3: Production (Week 5+)**
```python
# Add voice, monitoring, versioning
agent = Agent(
    tools=[
        knowledge_base_search,
        document_processor,
        sentiment_analyzer,
        classify_issue,
        process_refund,
        escalate_to_human,
    ]
)
# Deploy to Foundry with:
# - Version control (rollback capability)
# - A/B testing (new prompts)
# - Monitoring dashboard
# - Multi-language support
```

### Key Design Decisions

| Decision | Reasoning |
|----------|-----------|
| **Azure AI Search** | Scales to 1000s docs; hybrid search handles varied questions |
| **Hosted Agent** | Complex logic (routing, escalation); need full control |
| **Document Intelligence** | Automate data extraction from customer uploads |
| **Language Service** | Detect escalation signals early (angry sentiment = escalate) |
| **Versioning in Foundry** | Test new prompts safely; rollback if issues |

---

## Interview Prep Checklist

✅ **Can you describe** the difference between classic RAG and agentic retrieval?

✅ **Can you design** a customer support system using these services?

✅ **Can you explain** when to use Prompt Agent vs Hosted Agent?

✅ **Can you identify** which Cognitive Service fits a scenario (image → vision, voice → speech)?

✅ **Can you discuss** trade-offs (cost, complexity, latency)?

✅ **Can you code** an agent that uses multiple tools from different services?

---

## Best Practices

**Azure AI Search (Foundry IQ)**
- Use hybrid search for best relevance
- Limit results to top 5 (context = cost)
- Always cite sources
- Monitor query latency (target <500ms)

**Azure AI Foundry**
- Start with Prompt Agent for quick iteration
- Migrate to Hosted Agent when you need logic
- Use versioning for A/B testing
- Monitor token usage (cost driver)

**Cognitive Services**
- Use Document Intelligence for forms/structured data
- Combine multiple services (vision + language = rich signals)
- Cache embeddings (avoid re-computing)

**Azure OpenAI**
- Choose models by complexity (gpt-3.5 for simple, gpt-4 for reasoning)
- Fine-tune only after basic agent works (rule of thumb: 500+ examples)
- Use embedding caching for retrieval

---

**Next**: Learn about [Orchestration Patterns](./04-orchestration-patterns.md) — coordinate multiple agents.
