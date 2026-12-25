# Agent Design Handbook

**A stage-by-stage approach to design production-ready agent systems.**

This handbook is a playbook. Use it for every design question. At the end of all stages, your design will be complete, proven, and production-ready.

---

## Overview: 8 Stages

| Stage | Time | What You Do | Output |
|-------|------|-----------|--------|
| 1 | 10 min | Understand the problem | Requirements doc |
| 2 | 10 min | Decide agent vs workflow | Architecture decision |
| 3 | 20 min | Draw the system | System diagram |
| 4 | 15 min | Define what tools you need | Tool specifications |
| 5 | 15 min | Add safety layers | Guardrail design |
| 6 | 10 min | Plan error handling | Error strategies |
| 7 | 10 min | Define success metrics | Evaluation plan |
| 8 | 10 min | Plan scaling | Optimization roadmap |

**Total: ~90 minutes to a complete design**

---

## Stage 1: Clarification (10 min)

**Goal**: Understand the problem completely before designing anything.

### Ask These Questions

**Business Context**
1. What problem are we solving?
   - Cost reduction? Time savings? New capability?
   
2. What's the business metric?
   - What number improves if this works?
   - Example: "Support tickets resolved in <10 min" or "Revenue increase 15%"

3. What's the success threshold?
   - When is this "working"?
   - Example: "90% first-contact resolution, 4.5+ stars"

4. Who uses this?
   - Customer-facing? Internal? Both?
   - Example: "10,000 customers, peak 100 concurrent"

5. What happens if it fails?
   - Cost to business? Customer impact?
   - Example: "Wrong refund = company pays, so safety is critical"

**Technical Context**
6. Scale: QPS and concurrency?
   - Example: "100 QPS peak, 500 concurrent users"

7. Latency budget?
   - Real-time (<1s)? Interactive (<2s)? Background (<1 min)?
   - Example: "Chat must respond in <2 seconds"

8. What data/APIs exist?
   - What systems can the agent access?
   - Example: "Order DB (real-time), inventory (hourly), payment API (3rd party)"

9. Compliance needs?
   - Regulated industry? Data residency? Audit trail?
   - Example: "Financial data stays in-region, complete audit trail required"

10. Budget?
    - How much can we spend per interaction?
    - Example: "<$0.50 per interaction (tokens + infrastructure)"

### Checklist

- [ ] Business problem stated clearly
- [ ] Success metric defined
- [ ] User volume understood (peak QPS)
- [ ] Latency requirement known
- [ ] Data sources identified
- [ ] Compliance constraints listed
- [ ] Cost budget set

**Output**: 1-page requirements document

---

## Stage 2: Workflow vs Agent (10 min)

**Goal**: Decide if this needs an agent or just a workflow.

### Decision Tree

```
Can the system handle ALL paths with IF/ELSE?
  ├─ YES → Use workflow (simpler, deterministic)
  │   • Clear decision tree
  │   • No reasoning needed
  │   • Example: Routing to departments
  │
  └─ NO → Use agent (can reason about unknown scenarios)
      • Multiple valid approaches
      • Needs judgment
      • Example: Customer support (infinite issues)
```

### Decision Criteria

| Aspect | Workflow | Agent |
|--------|----------|-------|
| **Paths** | Finite, predictable | Unknown, reasoning required |
| **Data** | Fixed structure | Variable, context-dependent |
| **Safety** | Policy-based | LLM-based + guardrails |
| **Cost** | Low | Higher (LLM calls) |
| **Latency** | 100ms | 1-5s |

### Examples

**Workflow (not agent)**:
- Routing by customer type (VIP → priority, normal → queue)
- Form validation and submission
- Simple eligibility checks

**Agent (yes!)**:
- Customer support (infinite issue types)
- Code review (understand code, suggest improvements)
- Data analysis (exploratory, requires reasoning)

### Checklist

- [ ] Listed all possible paths
- [ ] Identified if paths are finite or infinite
- [ ] Decided: workflow or agent
- [ ] Justified the decision to interviewer

**Output**: Decision and rationale

---

## Stage 3: Architecture (20 min)

**Goal**: Draw the system and show how components connect.

### High-Level Diagram

```
┌──────────────┐
│   User/API   │
└──────┬───────┘
       │
┌──────▼──────────────┐
│  API Gateway        │
│ (rate limit, auth)  │
└──────┬──────────────┘
       │
┌──────▼──────────────┐
│  Agent Service      │
│  (ReAct loop)       │
└──────┬──────────────┘
       │
  ┌────┴────────────────┬─────────────┐
  ↓                     ↓             ↓
┌──────────┐    ┌────────────┐  ┌──────────┐
│Tool: DB  │    │Tool: Policy│  │Tool: Pay │
│  Read    │    │  Validate  │  │  Process │
└──────────┘    └────────────┘  └──────────┘
       │
┌──────▼──────────────┐
│  Session Store      │
│  (conversation)     │
└─────────────────────┘
       │
┌──────▼──────────────┐
│  Monitoring         │
│  (logs, metrics)    │
└─────────────────────┘
```

### What to Include

1. **User Entry Point**: API, web, mobile, etc.
2. **Gateway**: Rate limiting, auth, logging
3. **Agent**: Core reasoning loop
4. **Tools**: External systems the agent calls
5. **State**: Where conversation history lives
6. **Monitoring**: How you observe the system

### Key Decisions

- **Single region or multi-region?**
  - < 100 QPS → Single region (simpler)
  - > 500 QPS → Multi-region (redundancy)

- **Stateless or stateful?**
  - Stateless agent → easier to scale
  - State in database → survives crashes

- **Synchronous or asynchronous?**
  - Sync: Real-time response (chat, support)
  - Async: Queued processing (batch, background)

### Checklist

- [ ] User flow clear (input → output)
- [ ] All tools shown
- [ ] State storage identified
- [ ] Monitoring/logging planned
- [ ] Region strategy decided
- [ ] Scale assumptions stated

**Output**: Architecture diagram + 1-page explanation

---

## Stage 4: Tools (15 min)

**Goal**: Define exactly what tools the agent can use.

### Tool Specification Template

For each tool, write:

```
Tool: get_customer_orders
Purpose: Retrieve customer's recent orders
Params:
  - customer_id (string): unique customer ID
  - limit (int, default=10): max orders to return
Returns:
  - orders: array of order objects
    - order_id: string
    - date: timestamp
    - status: "pending" | "completed" | "cancelled"
    - total: float
Errors:
  - 404: Customer not found
  - 503: Database unavailable (retry)
Limits:
  - Max 1000 orders returned
  - Max 5 calls per minute per customer
```

### Key Rules

1. **Be specific**: Not "call_api", but "get_customer_orders"
2. **Define parameters**: What inputs does it need?
3. **Define output**: What exactly does it return?
4. **List errors**: What can go wrong?
5. **Set limits**: Prevent abuse and runaway costs

### Example: Poor vs Good

**Poor**: "Call the database to get customer info"
**Good**: 
- Tool: get_customer_info
- Params: customer_id (string)
- Returns: {name, email, subscription_tier}
- Errors: 404, 503
- Limit: 100 calls/min

### Common Tool Categories

```
Data Access
├─ read_database
├─ search_documents
└─ get_external_data

Modification
├─ create_order
├─ update_record
└─ delete_item

Validation
├─ check_policy
├─ verify_permission
└─ validate_format

Computation
├─ calculate_price
├─ generate_report
└─ analyze_data
```

### Checklist

- [ ] Listed all tools agent needs
- [ ] Each tool has clear spec (params, returns, errors)
- [ ] Tool names are specific (not generic)
- [ ] Limits and error cases defined
- [ ] Tools don't overlap
- [ ] No tool is too powerful

**Output**: Tool specifications (1 page each)

---

## Stage 5: Safety (15 min)

**Goal**: Add guardrails so the agent doesn't do bad things.

### 4-Layer Safety Model

```
Layer 1: INPUT
├─ Jailbreak detection
├─ PII masking
└─ Rate limiting

Layer 2: POLICY
├─ Check if request violates policies
├─ Examples:
│  - Can't refund >$200
│  - Can't delete user data
│  - Can't bypass approval
└─ Always deterministic (no negotiation)

Layer 3: OUTPUT
├─ Fact-check responses
├─ Remove PII before sending
└─ Validate format

Layer 4: ACTION
├─ Idempotency checks (don't double-execute)
├─ Audit log every action
└─ Allow rollback
```

### Policy Examples

**Customer Support**:
- Policy: "Max refund is $200"
- Enforcement: Tool rejects refunds > $200

**Code Review**:
- Policy: "Only suggest, never commit"
- Enforcement: Tool has read-only access

**Financial Advisor**:
- Policy: "Must disclaim 'not financial advice'"
- Enforcement: Append disclaimer to every response

### Guardrail Checklist

**Input Validation**
- [ ] Jailbreak detection working
- [ ] Input length limits
- [ ] Rate limiting per user

**Policy Enforcement**
- [ ] Policies are deterministic (no "maybe")
- [ ] Tools enforce limits (agent can't bypass)
- [ ] Escalation path exists for edge cases

**Output Validation**
- [ ] Responses fact-checked (if applicable)
- [ ] PII detection and masking
- [ ] Format validation

**Action Safety**
- [ ] Idempotency keys on mutations
- [ ] Audit log for every action
- [ ] Rollback capability

**Output**: Safety specification (1-2 pages)

---

## Stage 6: Error Handling (10 min)

**Goal**: Plan what happens when things go wrong.

### Error Categories

| Error | Cause | Action |
|-------|-------|--------|
| **Timeout** | Tool slow | Retry with backoff, then fallback |
| **Tool Failure** | API down | Use fallback, escalate |
| **Policy Violation** | Agent tried to break rule | Block and escalate |
| **Hallucination** | Agent makes up facts | Fact-check, ask for confirmation |
| **Rate Limit** | Too many requests | Queue and retry later |
| **Constraint Violation** | Against guardrails | Reject with reason |

### Error Handling Patterns

**Pattern 1: Retry**
```
Try tool → Fail → Wait → Retry (up to 3x) → If still fail → Fallback
Example: Transient API failure
```

**Pattern 2: Escalate**
```
Try tool → Fail → Can't fix → Escalate to human
Example: Policy violation, refund denied
```

**Pattern 3: Degrade**
```
Try tool → Fail → Use stale data / approximation
Example: Inventory API down → Use cached inventory
```

**Pattern 4: Reject**
```
Try tool → Violates policy → Reject and explain why
Example: "Sorry, can't refund >$200"
```

### Checklist

- [ ] Listed all possible errors
- [ ] Strategy for each error type
- [ ] Retry logic with backoff
- [ ] Escalation paths defined
- [ ] User-facing error messages written
- [ ] Logging captures errors

**Output**: Error handling spec (1 page)

---

## Stage 7: Evaluation (10 min)

**Goal**: Define how you measure if the design works.

### 3-Level Measurement

**Level 1: Operational (Real-Time)**
```
What you measure RIGHT NOW in production:
- Latency: p50, p95, p99
- Error rate: % of requests failing
- Safety violations: jailbreaks, policy breaks, PII leaks
- Throughput: QPS, concurrent users

Targets:
- Latency p99: < 5s
- Error rate: < 1%
- Safety violations: 0
- Throughput: 100 QPS
```

**Level 2: Offline (Test Set)**
```
What you test BEFORE shipping:
- Quality: LLM-as-judge scores responses (1-5)
- Correctness: % correct answers on test set
- Safety: Does it fall for jailbreaks? (0%)
- Coverage: % of issue types handled

Target: 80%+ correct on 100 diverse test cases
```

**Level 3: Business (Real Impact)**
```
What matters to the BUSINESS:
- Resolution rate: % of issues fully resolved
- Customer satisfaction: NPS or CSAT score
- Cost savings: cost per interaction vs. human
- Time saved: avg handling time

Target: 90% resolution, 4.5+ CSAT, 70% cost reduction
```

### Metric Examples by Domain

**Customer Support**:
- Operational: Latency p99, error rate, response time
- Offline: Correctness on 50 real tickets, jailbreak tests
- Business: First-contact resolution %, CSAT, cost/ticket

**Code Review**:
- Operational: Latency, false positives, false negatives
- Offline: Bug detection rate on seeded bugs
- Business: Time saved per review, bugs caught

**Financial Advisor**:
- Operational: Latency, policy violations
- Offline: Recommendation accuracy vs. expert
- Business: User adoption, revenue impact

### Checklist

- [ ] Operational metrics defined (what you log)
- [ ] Targets set (what's good enough)
- [ ] Offline test plan (how you validate pre-launch)
- [ ] Business metrics tied to goals
- [ ] Dashboard designed (what you monitor)
- [ ] Alert thresholds set (when to page on-call)

**Output**: Evaluation plan (1 page)

---

## Stage 8: Optimization (10 min)

**Goal**: Plan how to scale this to production volumes.

### Cost Optimization

**Identify Cost Drivers**:
```
LLM costs: 80-90% (token usage)
Infrastructure: 5-10% (compute, database)
Operations: 5-10% (team, tools)
```

**Optimize Each**:

1. **LLM Cost**: Use smaller models for simple tasks
   - Complex reasoning → GPT-4o
   - Routing/classification → GPT-4o mini (100x cheaper)

2. **Cache**: Avoid calling LLM for repeated questions
   - Exact match: Use cached answer (1ms)
   - Similar: Use semantic match (50ms)
   - Novel: Call LLM (5s)

3. **Infrastructure**: Right-size instances
   - Don't run 50 large instances always
   - Auto-scale to need (2 min → 50 max)

### Scaling Checklist

**At 100 QPS (Starting)**:
- [ ] Single instance (vertical scaling)
- [ ] Monitoring dashboard working
- [ ] Error handling tested

**At 500 QPS (Growth)**:
- [ ] Horizontal scaling enabled
- [ ] Load balancer configured
- [ ] Database optimized

**At 1000+ QPS (Scale)**:
- [ ] Multi-region ready (optional)
- [ ] Cost optimization applied
- [ ] Disaster recovery tested

### Production Readiness

Before launch, verify:

```
Code
- [ ] All error paths tested
- [ ] Timeouts configured
- [ ] Retry logic works
- [ ] Idempotency keys on mutations

Safety
- [ ] Guardrails enabled
- [ ] Policy enforcement working
- [ ] Rate limiting active
- [ ] Audit logging on

Deployment
- [ ] Rollback plan < 5 min
- [ ] Canary rollout (5% → 50% → 100%)
- [ ] Blue-green deployment
- [ ] No secrets in code

Monitoring
- [ ] Dashboard created
- [ ] Alerts configured
- [ ] On-call rotation ready
- [ ] Runbooks written
```

**Output**: Scaling and optimization roadmap (1 page)

---

## Complete Design Template

After all 8 stages, your design should include:

**1. Requirements** (1 page)
- Problem, users, scale, latency, budget

**2. Architecture** (1 diagram + 1 page)
- System diagram, component descriptions

**3. Tools** (1 page per tool, typically 3-5 tools)
- Specifications, error handling, limits

**4. Safety** (1-2 pages)
- 4-layer model, policies, guardrails

**5. Error Handling** (1 page)
- Error categories, strategies, escalation

**6. Evaluation** (1 page)
- Operational, offline, business metrics

**7. Optimization** (1 page)
- Cost breakdown, scaling strategy

**Total**: 8-12 pages, complete and production-ready

---

## How to Present

**In an interview (60 min)**:
1. Clarification (10 min) - Confirm you understand
2. Architecture (10 min) - Draw system
3. Tools (15 min) - Walk through 2-3 key tools
4. Safety (10 min) - Explain guardrails
5. Evaluation (10 min) - How you'll know it works
6. Answer questions (5 min)

**What interviewers look for**:
- ✅ Ask clarifying questions first
- ✅ Make intentional trade-offs
- ✅ Safety is taken seriously
- ✅ Evaluation metrics are clear
- ✅ You've thought through failure modes

---

## Examples by Domain

### Customer Support Agent
- Stage 1: 10k users, 100 QPS, <2s latency, $0.50/ticket
- Stage 2: Agent (infinite issue types)
- Stage 3: Diagram with routing, escalation
- Stage 4: get_ticket, search_kb, escalate_to_human
- Stage 5: Policy: escalate high-risk, no data deletion
- Stage 6: If KB search fails, escalate; if timeout, retry
- Stage 7: Resolution %, CSAT, cost/ticket
- Stage 8: Cache FAQ, use cheaper model for routing

### Code Review Agent
- Stage 1: 100 engineers, 50 QPS, <30s latency, 100% safety
- Stage 2: Agent (needs reasoning about code)
- Stage 3: Diagram with code fetcher, analysis, comment engine
- Stage 4: get_code, analyze_for_bugs, post_comment (read-only)
- Stage 5: Policy: only suggest, never commit; output validation
- Stage 6: If code fetch fails, skip; if analysis timeout, simplified review
- Stage 7: Bug detection rate, false positives, time saved
- Stage 8: Batch analysis off-peak, cache patterns

---

## Quick Reference

**Stuck on something?**
- Confused about tools? See Stage 4
- Don't know how to handle errors? See Stage 6
- Need safety patterns? See Stage 5
- How to measure success? See Stage 7

**At the end, you should be able to answer**:
- ✅ What problem does this solve?
- ✅ How does the system work?
- ✅ What are the main tools?
- ✅ What could go wrong?
- ✅ How will you know if it works?
- ✅ How does it scale?

**If you can answer all these clearly, you've got a complete design.**

---

**Use this handbook for every design question. 90 minutes, 8 stages, complete design guaranteed.**
