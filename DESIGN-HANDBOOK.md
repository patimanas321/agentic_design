# Agent Design Handbook

**Principal Engineer design methodology. 6 stages. ~90 minutes. Complete, strategic, practical.**

---

## 6 Core Stages

| Stage | Time | Questions |
|-------|------|-----------|
| 1 | 10 min | **Business** - Why? ROI? Competitive advantage? |
| 2 | 10 min | **Requirements** - Scale? Latency? Budget? Compliance? |
| 3 | 15 min | **Architecture** - Workflow vs Agent? Core design? |
| 4 | 20 min | **Scaling & Cost** - Growth path? Unit economics? |
| 5 | 15 min | **Safety & Operations** - Guardrails? Monitoring? Team? |
| 6 | 10 min | **Roadmap** - MVP? Phases? Risks? |

**Total: ~90 minutes**

---

## Stage 1: Business (10 min)

**What you need**:
- Problem: What's the customer pain? (1 sentence)
- Market: TAM? Who competes? Our advantage?
- Metric: What number improves? (quantified)
- Timeline: MVP in X months?
- Budget: Total year 1 cost/revenue target?

**Red flags**:
- ❌ "Build cool technology" (without business reason)
- ❌ No clear competitive advantage
- ❌ Vague success metric
- ❌ Budget unknown

**Example**:
```
Problem: Sales reps spend 2 hours/day on admin tasks
Market: 50k+ US SaaS companies × $100k/seat = $5B TAM
Advantage: Integration with CRM (competitors don't have)
Metric: 30 min → 5 min admin time (80% time saved)
Timeline: MVP in 3 months, profitability in 12 months
Budget: $500k year 1 (team + infra)

# Agent Design Handbook

**60-minute Principal Engineer interview. 5 stages. Concise, practical, strategic.**

---

## 5 Stages (60 min total)

| Stage | Time | Focus |
|-------|------|-------|
| 1 | 5 min | **Business** - Why? ROI? |
| 2 | 15 min | **Architecture** - Design + workflow vs agent choice |
| 3 | 15 min | **Scale & Cost** - Growth path + economics |
| 4 | 15 min | **Safety & Operations** - Guardrails + team |
| 5 | 10 min | **Trade-offs & Risks** - Why these choices? What could go wrong? |

---

## Stage 1: Business (5 min)

**Answer these 4 questions**:

1. **Problem** - What pain does this solve? (1 sentence)
2. **Market** - TAM? Our advantage vs competitors?
3. **Metric** - What number improves? (quantified)
4. **Budget** - Total cost + revenue target (year 1)

**Example**:
```
Problem: Sales reps waste 2 hours/day on admin
Market: 50k SaaS companies × $100k/seat = $5B TAM
Advantage: Integrates CRM data + compliance (competitors don't)
Metric: 2h → 15min admin time
Budget: $500k/year build, profitability month 12
```

---

## Stage 2: Architecture (15 min)

### Part A: Workflow vs Agent (2 min)

**Decision**: Can deterministic rules handle ALL paths?

```
YES → Workflow (cheap, fast, predictable, safe)
  Examples: If invoice < $100 approve, else escalate
  
NO → Agent (flexible, reasoning, expensive, risky)
  Examples: "Resolve customer complaint" (infinite paths)
```

**Choose based on**:
- Finite paths + rules? → Workflow
- Flexible reasoning needed? → Agent
- Safety-critical? → Workflow with guardrails
- Unknown scenarios? → Agent with fallback

### Part B: Core Architecture (10 min)

**Draw simple diagram**:
```
User → Gateway → (Agent/Workflow) → Tools/APIs
                        ↓
                   Session State
                        ↓
                    Monitoring
```

**Key components to describe**:
1. **Entry point** - Chat, API, webhook?
2. **Routing logic** - Workflow or agent?
3. **State storage** - Stateless or DB?
4. **Tools** - What external systems? (3-5 max)
5. **Safety layer** - Policy enforcements
6. **Outputs** - Direct response or approval flow?

**Deployment**:
- Day 1: Single region, single instance
- Month 3: 2-3 instances + load balancer
- Month 6: Multi-region with failover

---

## Stage 3: Scale & Cost (15 min)

### Part A: Scaling Path (8 min)

**4 growth levels**:

| Level | QPS | Setup | Cost/month |
|-------|-----|-------|------------|
| **Bootstrap** | 1-100 | 1 instance + DB | $500 |
| **Growth** | 100-500 | 5 instances + cache | $5-10k |
| **Scale** | 500-2000 | Multi-region + sharding | $20-50k |
| **Enterprise** | 2000+ | CDN + edge + federation | $100k+ |

**When to scale up** (inflection points):
- 100 QPS → Add load balancer + replicas
- 500 QPS → Add caching (Redis)
- 1000 QPS → Go multi-region
- 5000 QPS → Edge deployment

### Part B: Cost Model (7 min)

**Cost breakdown at 1000 QPS**:

```
LLM API (tokens)      ~$30-40k/month (80% of budget)
Compute              ~$10k/month
Database             ~$5k/month
Operations/team      ~$10k/month
─────────────────────────────
Total                ~$55-65k/month
```

**Cost levers** (what actually reduces costs):
1. **Model selection** - Use cheaper model for routing
2. **Caching** - 70% hit rate = 70% token savings
3. **Token optimization** - Shorter prompts, less context
4. **Infrastructure** - Right-size, auto-scale

**ROI example**:
```
Build cost: $500k
Monthly cost: $50k
Customer value: $200k/month

Payback: 3 months
Year 1 profit: $1.9M
```

---

## Stage 4: Safety & Operations (15 min)

### Part A: Safety (5 min)

**4-layer guardrails**:

1. **Input** - Rate limit, jailbreak detection
2. **Policy** - Hard rules (can't bypass): "Max refund $200"
3. **Output** - Fact-check, PII masking
4. **Action** - Idempotency, audit log, rollback

**What you monitor**:
- Error rate (target: <1%)
- Safety violations (target: 0)
- Latency p99 (target: <2s)
- Cost per interaction (target: profitable)

### Part B: Operations & Team (10 min)

**Alerting**:

| Severity | Trigger | Response |
|----------|---------|----------|
| **Critical** | Error >5% OR Safety violation | Page (< 5 min) |
| **High** | p99 latency >10s OR Cost spike | Slack (< 30 min) |
| **Medium** | Cache miss >50% | Ticket (< 2 hour) |

**Incident response** (runbooks for top 3 failures):
- Instance crash → Restart/failover
- DB latency spike → Trigger read replica
- Cascading failures → Circuit breaker

**Team** (Year 1):
- 1 Principal (architecture)
- 2 Senior Engineers (core)
- 1 Backend Engineer (integrations)
- 1 DevOps (deployment/monitoring)
- 1 PM (requirements/metrics)

---

## Stage 5: Trade-offs & Risks (10 min)

### Part A: Key Trade-offs (5 min)

**Justify 3 major choices**:

```
Decision 1: Why Agent instead of Workflow?
→ Unknown customer scenarios need reasoning

Decision 2: Why not start multi-region?
→ Single region for 6 months = 70% cost savings
   Multi-region at month 6 when load justifies

Decision 3: Why GPT-4o mini not GPT-4o?
→ Mini is 100x cheaper, good enough for routing
   Use GPT-4o only for complex reasoning (10% of calls)
```

### Part B: Risks & Mitigations (5 min)

**Top 3 risks**:

```
Risk 1: LLM API pricing increases 20%
Mitigation: Build fine-tuned model fallback, locked-in pricing

Risk 2: Competitor launches similar
Mitigation: Lock in customers early with integration depth

Risk 3: Safety incident (agent harms customer)
Mitigation: Robust policy guardrails + 24/7 monitoring + rapid rollback

Risk 4: Team burnout at scale
Mitigation: Hire early, invest in automation
```

---

## Delivery Framework

**After 60 minutes, you should have**:

✅ 1-pager: Business case + market + ROI  
✅ 1 diagram: Architecture with components  
✅ 1 table: Scaling path + cost per level  
✅ 1 table: Safety guardrails + monitoring  
✅ 1 list: Team structure + roles  
✅ 3-5 decisions: Why we chose X over Y  
✅ 3-5 risks: What could go wrong + mitigation  

**What interviewers test**:
- ✅ Strategic thinking (business aligned, not tech-first)
- ✅ Trade-off reasoning (why these choices?)
- ✅ Scalability (built-in, not bolt-on)
- ✅ Cost awareness (ROI-driven)
- ✅ Operational thinking (how you run it)
- ✅ Risk assessment (what could go wrong?)
- ✅ Team leadership (how you execute)

---

## Pro Tips

1. **Diagram first** - Start with simple box-and-arrow architecture
2. **Numbers matter** - Always have concrete costs, latencies, scale numbers
3. **Justify decisions** - Every choice should have a "why"
4. **Call out unknowns** - "We'd need to validate token usage in production"
5. **Trade-offs signal strength** - Showing you chose A over B (not "both") proves thinking
6. **Keep it simple** - If you can't explain it in 1 diagram, it's too complex
7. **Operational excellence** - Discuss monitoring/runbooks = maturity signal
