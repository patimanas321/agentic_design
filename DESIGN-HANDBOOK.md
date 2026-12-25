# Agent Design Handbook

**8-stage approach to design complete agent systems in 90 minutes.**

---

## Overview: 8 Stages

| Stage | Time | Output |
|-------|------|--------|
| 1 | 10 min | Requirements |
| 2 | 10 min | Architecture decision |
| 3 | 20 min | System diagram |
| 4 | 15 min | Tool specifications |
| 5 | 15 min | Safety guardrails |
| 6 | 10 min | Error strategies |
| 7 | 10 min | Evaluation metrics |
| 8 | 10 min | Scaling roadmap |

**Total: ~90 minutes to complete design**

---

## Stage 1: Clarification (10 min)

Ask 10 questions before designing anything.

**Business**:
1. What problem does this solve?
2. What's the success metric?
3. Who uses this? (volume)
4. What's the failure cost?

**Technical**:
5. QPS and concurrency?
6. Latency requirement?
7. What data/APIs exist?
8. Compliance needs?
9. Cost budget?
10. What's acceptable error rate?

**Checklist**:
- [ ] Requirements clear
- [ ] Success metric defined
- [ ] Scale understood
- [ ] Budget set

---

## Stage 2: Workflow vs Agent (10 min)

**Decision**:
- **Workflow**: Finite paths, deterministic (IF/ELSE)
- **Agent**: Unknown paths, requires reasoning (ReAct loop)

**Choose agent if**:
- Paths are infinite or unknown
- Requires judgment or reasoning
- Multiple valid approaches

**Choose workflow if**:
- All paths are predictable
- Policy-based decisions
- Simple routing/validation

**Checklist**:
- [ ] Listed all possible paths
- [ ] Decided workflow or agent
- [ ] Decision justified

---

## Stage 3: Architecture (20 min)

Draw system showing:
1. User entry point
2. Gateway (rate limit, auth, logging)
3. Agent core
4. All tools
5. State storage
6. Monitoring

**Key Decisions**:
- Single region or multi-region?
- Stateless or stateful?
- Sync or async?

**Checklist**:
- [ ] User flow clear
- [ ] All tools shown
- [ ] State storage identified
- [ ] Monitoring/logging planned
- [ ] Region strategy decided

---

## Stage 4: Tools (15 min)

For each tool, specify:

```
Tool: [name]
Purpose: [what it does]
Params: [input parameters]
Returns: [output format]
Errors: [what can fail]
Limits: [rate limits, constraints]
```

**Rules**:
- Be specific (not "call_api", but "get_customer_orders")
- Define inputs and outputs exactly
- List all error cases
- Set limits to prevent abuse

**Checklist**:
- [ ] All tools listed
- [ ] Each tool has spec
- [ ] Limits defined
- [ ] Error cases covered

---

## Stage 5: Safety (15 min)

**4-Layer Model**:

1. **Input**: Jailbreak detection, rate limiting, PII masking
2. **Policy**: Deterministic rules (agent can't bypass)
3. **Output**: Fact-check, remove PII, validate format
4. **Action**: Idempotency, audit log, rollback capability

**Key Rule**: Policies are deterministic. No negotiation.

**Checklist**:
- [ ] Input validation layer
- [ ] Policy enforcement (tools enforce limits)
- [ ] Output validation
- [ ] Audit logging
- [ ] Escalation path exists

---

## Stage 6: Error Handling (10 min)

**Error Categories**:

| Error | Action |
|-------|--------|
| Timeout | Retry with backoff, then fallback |
| Tool failure | Use fallback or escalate |
| Policy violation | Block and escalate |
| Hallucination | Fact-check, ask confirmation |
| Rate limit | Queue and retry later |

**Strategies**:
- Retry: Up to 3x with exponential backoff
- Escalate: To human when agent can't decide
- Degrade: Use stale data or approximation
- Reject: Block and explain why

**Checklist**:
- [ ] All error types covered
- [ ] Strategy for each type
- [ ] Retry logic defined
- [ ] Escalation paths clear

---

## Stage 7: Evaluation (10 min)

**3 Levels**:

1. **Operational** (Real-time metrics):
   - Latency (p50, p95, p99)
   - Error rate
   - Safety violations
   - Throughput (QPS)

2. **Offline** (Pre-launch testing):
   - Quality on test set
   - Correctness rate
   - Safety (jailbreak tests)
   - Coverage (issue types handled)

3. **Business** (Real impact):
   - Resolution rate
   - Customer satisfaction
   - Cost per interaction
   - Time saved

**Checklist**:
- [ ] Operational metrics defined
- [ ] Targets set
- [ ] Offline test plan
- [ ] Business metrics tied to goals
- [ ] Dashboard designed
- [ ] Alerts configured

---

## Stage 8: Optimization (10 min)

**Cost Drivers** (1000 QPS):
- LLM: 80-90%
- Infrastructure: 5-10%
- Operations: 5-10%

**Optimization Techniques**:
1. Use smaller models for simple tasks
2. Cache responses (70-90% hit rate target)
3. Batch process when possible
4. Auto-scale (don't run max instances always)

**Scaling Checkpoints**:
- 100 QPS: Single instance, monitoring working
- 500 QPS: Horizontal scaling enabled
- 1000+ QPS: Multi-region ready

**Checklist**:
- [ ] Cost breakdown understood
- [ ] Scaling strategy defined
- [ ] Monitoring dashboard ready
- [ ] On-call rotation planned

---

## Complete Design Template

**After all 8 stages, deliver**:

1. Requirements (1 page)
2. Architecture diagram + explanation (1 page)
3. Tool specifications (1 page per tool)
4. Safety guardrails (1 page)
5. Error handling (1 page)
6. Evaluation plan (1 page)
7. Optimization roadmap (1 page)

**Total**: 8-12 pages, complete and production-ready

---

## In an Interview (60 min)

1. Clarification (10 min)
2. Architecture (10 min)
3. Tools (15 min)
4. Safety (10 min)
5. Evaluation (10 min)
6. Questions (5 min)

**What interviewers look for**:
- Ask clarifying questions first
- Make intentional trade-offs
- Safety is not an afterthought
- Metrics are clear and measurable
- Failure modes are considered

---

## Quick Checklist

By the end of Stage 8, you can answer:
- ✅ What problem does this solve?
- ✅ How does the system work?
- ✅ What are the main tools?
- ✅ What could go wrong?
- ✅ How will you measure success?
- ✅ How does it scale?

**If you can answer all clearly, you have a complete design.**

---

**90 minutes, 8 stages, complete design guaranteed.**
