# Decision Trees

## When to Build an Agent?

```
START
  ↓
Is task deterministic & simple?
  ├─ YES → ✓ Use rules/automation. No agent needed.
  └─ NO
      ↓
Does task require contextual judgment?
  ├─ YES → Keep going
  └─ NO
      ↓
Does workflow rely on unstructured data?
  ├─ YES → Keep going
  └─ NO
      ↓
Are rules too complex to maintain?
  ├─ YES → Keep going
  └─ NO → ✓ Use simpler solution
      
↓
✓ BUILD AN AGENT
```

---

## Choosing Orchestration Pattern (Single-Agent)

```
START
  ↓
Is workflow fully planned upfront?
  ├─ YES → Use PLAN-AND-EXECUTE
  │        (clean, sequential, predetermined steps)
  └─ NO
      ↓
Do you need step-by-step transparency?
  ├─ YES → Use REACT
  │        (clear Thought → Act → Observe cycle)
  └─ NO
      ↓
✓ Use TOOL CALLING LOOP
  (simple, dynamic decisions)
```

---

## Choosing Orchestration Pattern (Multi-Agent)

```
START
  ↓
Can one agent cleanly delegate subtasks?
  ├─ YES → Use MANAGER-WORKER
  │        (central coordinator)
  └─ NO
      ↓
✓ Use DECENTRALIZED HANDOFF
  (peer agents, event-driven)
```

---

## Choosing Model Size

```
START
  ↓
Is task simple?
├─ Classification, extraction, summarization → SMALL MODEL
│  (Mistral, Gemma)
│  ✓ Fast, cheap, efficient
└─ NO
    ↓
Does task require complex reasoning?
├─ Planning, creative generation, reasoning → LARGE MODEL
│  (GPT-6, Claude Opus)
│  ✓ Powerful, flexible
└─ DEPENDS
    ↓
✓ HYBRID APPROACH
  Small model for simple steps
  Large model only when needed
```

---

## Choosing Memory Type

```
Task context needed for:
  ├─ Current interaction? → SHORT-TERM MEMORY
  │  (in-memory context window)
  ├─ User preferences across sessions? → LONG-TERM MEMORY
  │  (database with explicit retrieval)
  └─ Related information from large corpus? → EXTERNAL MEMORY
     (vector DB with semantic search)
```

---

## Guardrail Strategy

```
START
  ↓
How risky is the action?
  ├─ HIGH RISK (financial, medical, legal)
  │  ├─ Use STRICT guardrails
  │  ├─ Require PRE-APPROVAL
  │  └─ Mandatory human oversight
  │
  ├─ MEDIUM RISK (data modifications, escalations)
  │  ├─ Use MODERATE guardrails
  │  ├─ Allow POST-ACTION review
  │  └─ Monitor with alerting
  │
  └─ LOW RISK (recommendations, information)
     ├─ Use LOOSE guardrails
     ├─ Trust agent reasoning
     └─ Monitor for anomalies
```

---

## When to Escalate to Human

```
START
  ↓
Is agent confident?
├─ NO (< 70% confidence) → ESCALATE
└─ YES
    ↓
Is action high-stakes?
├─ YES (financial, medical, legal) → ESCALATE
└─ NO
    ↓
Is decision ambiguous/nuanced?
├─ YES → ESCALATE
└─ NO
    ↓
Is this within agent's training domain?
├─ NO → ESCALATE
└─ YES
    ↓
Did user request human review?
├─ YES → ESCALATE
└─ NO
    ↓
✓ Agent can proceed
```

---

## Latency Optimization

```
Is response time critical?
├─ YES (real-time, interactive)
│  ├─ Select smaller model
│  ├─ Parallelize independent tasks
│  ├─ Implement caching aggressively
│  ├─ Use streaming for long responses
│  └─ Queue non-critical work asynchronously
│
└─ NO (batch processing)
   └─ Can use larger model, accept longer latency
```

---

## Reliability Improvement

```
START
  ↓
Is hallucination a concern?
├─ YES → Use RAG (ground in external data)
└─ NO
    ↓
Could reasoning errors cascade?
├─ YES → Use REFLECTION/SELF-CRITIQUE
└─ NO
    ↓
Need deterministic outputs?
├─ YES → Use STRUCTURED OUTPUTS (JSON, templates)
└─ NO
    ↓
Need very high reliability?
├─ YES → Use ENSEMBLE METHODS (multiple agents vote)
└─ NO
    ↓
✓ Current approach is acceptable
```

---

## Integration Pattern

```
How many external systems?
├─ FEW (1-2)
│  └─ Direct API calls acceptable
│
└─ MANY (3+)
   ├─ Build ABSTRACTION LAYERS (wrappers for each)
   ├─ Implement ERROR HANDLING (retry + circuit breaker)
   ├─ Use EVENT-DRIVEN (subscribe to events, not poll)
   ├─ Mock test before production
   └─ Track API versions & plan migrations
```

---

## Security Risk Level

```
What data does agent access?
├─ PII / Financial / Health → MAXIMUM SECURITY
│  ├─ Least privilege access
│  ├─ Strong authentication
│  ├─ All actions audited
│  └─ Sandboxed execution
│
├─ Customer data → HIGH SECURITY
│  ├─ Moderate access restrictions
│  ├─ Token-based auth
│  ├─ Logging enabled
│  └─ Rate limiting
│
└─ Public data → STANDARD SECURITY
   ├─ Basic input validation
   ├─ Standard auth
   └─ Basic logging
```
