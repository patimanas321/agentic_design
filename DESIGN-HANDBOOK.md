# Agent Design Handbook - Principal Engineer

**Comprehensive design methodology for Principal Engineers. Build systems that scale, cost-optimize, and deliver business value.**

---

## Overview: 12 Stages

| Stage | Time | Focus | Output |
|-------|------|-------|--------|
| 1 | 10 min | Business Strategy | Vision & metrics |
| 2 | 10 min | Market Analysis | Competitive positioning |
| 3 | 10 min | Requirements | Constraints & KPIs |
| 4 | 10 min | Workflow vs Agent | Architecture type |
| 5 | 20 min | System Design | Architecture diagram |
| 6 | 15 min | Scaling Strategy | 100→500→1000+ QPS |
| 7 | 15 min | Cost Model | ROI & budget |
| 8 | 15 min | Tools & APIs | Specifications |
| 9 | 15 min | Safety & Compliance | Guardrails & risk |
| 10 | 15 min | Operations | Monitoring & runbooks |
| 11 | 10 min | Team & Organization | Roles & structure |
| 12 | 10 min | Roadmap | 1/3/5 year plan |

**Total: ~150 minutes (2.5 hours) to complete design**

---

## Stage 1: Business Strategy (10 min)

**Goal**: Align design with business objectives.

**Questions**:
1. What business problem does this solve?
2. What's the addressable market?
3. Who are competitors? What's our advantage?
4. What's the revenue impact? Cost savings?
5. Success metric: What number improves?
6. Timeline: When do we need this?

**Key Decisions**:
- Build vs buy vs partner?
- Owned vs outsourced?
- Internal vs customer-facing?

**Output**:
- Business case (1 paragraph)
- Success metric (quantified)
- Timeline & milestones

**Checklist**:
- [ ] Business case clear
- [ ] ROI understood
- [ ] Competitive advantage identified
- [ ] Success metric quantified

---

## Stage 2: Market & Competitive Analysis (10 min)

**Goal**: Understand competitive landscape and differentiation.

**Analysis**:
1. Existing solutions (competitors, manual process, legacy system)
2. Their strengths & weaknesses
3. Our unique advantage
4. Market readiness
5. Potential disruptions

**Key Questions**:
- Why now? What changed?
- Why us? What's our advantage?
- What could disrupt our plan?

**Output**:
- Competitive positioning (1 page)
- Risk assessment

**Checklist**:
- [ ] Competitors analyzed
- [ ] Our advantage clear
- [ ] Market timing understood
- [ ] Disruption risks identified

---

## Stage 3: Requirements & Constraints (10 min)

**Goal**: Define success criteria and hard constraints.

**Business Requirements**:
1. Scale: Users, QPS, regions
2. Latency budget (p99)
3. Availability target (uptime %)
4. SLA (what's acceptable downtime?)

**Technical Requirements**:
1. Compliance (regulated industry?)
2. Data residency (where can data live?)
3. Integrations (which systems?)
4. Tech stack constraints

**Financial Requirements**:
1. Total budget (year 1)?
2. Cost per interaction target?
3. Profitability timeline?

**Output**:
- Requirements matrix
- Constraint list
- SLA targets

**Checklist**:
- [ ] Scale targets defined
- [ ] Compliance needs listed
- [ ] Budget set
- [ ] SLA targets agreed

---

## Stage 4: Workflow vs Agent (10 min)

**Goal**: Choose correct architectural approach.

**Decision Tree**:
```
Can rules handle ALL paths?
├─ YES → Workflow (deterministic, cheap, predictable)
└─ NO → Agent (reasoning, flexible, higher cost)
```

**Agent is better for**:
- Multiple valid approaches
- Context-dependent decisions
- Reasoning over data
- Unknown scenarios

**Workflow is better for**:
- Predictable paths
- Policy-based routing
- Deterministic rules
- Simple validation

**Trade-off Analysis**:

| Aspect | Workflow | Agent |
|--------|----------|-------|
| Paths | Finite | Infinite |
| Cost | Low | High |
| Latency | <100ms | 1-5s |
| Safety | Easy | Hard |
| Maintenance | Stable | Evolving |

**Decision**: Make intentional choice with justification.

**Checklist**:
- [ ] Paths analyzed
- [ ] Type chosen
- [ ] Trade-offs understood
- [ ] Justification clear

---

## Stage 5: System Architecture (20 min)

**Goal**: Design complete system with all components.

**Architecture Components**:

```
User Entry → Gateway → Agent/Workflow → Tools
                ↓
           Session State
                ↓
           Monitoring/Ops
```

**Design Decisions**:

1. **Deployment**: Single region vs multi-region
   - < 100 QPS: Single region
   - > 500 QPS: Multi-region planned
   
2. **State Management**: Stateless vs stateful
   - Stateless: Easier to scale
   - Stateful: Needs distributed DB
   
3. **Synchronicity**: Sync vs async
   - Sync: Chat (real-time response)
   - Async: Batch (queued processing)
   
4. **Data Flow**: Online vs offline
   - Online: Real-time decisions
   - Offline: Pre-computed rankings

**Output**:
- System diagram (architecture)
- Component descriptions
- Data flow explanation

**Checklist**:
- [ ] All components identified
- [ ] Design decisions justified
- [ ] Data flow clear
- [ ] Scaling plan included

---

## Stage 6: Scaling Strategy (15 min)

**Goal**: Plan growth from day 1 to scale.

**Scale Levels**:

**Level 1: Bootstrap (1-100 QPS)**
- Single instance (1 vCPU, 4GB)
- Single database
- Basic monitoring
- Cost: ~$500/month

**Level 2: Growth (100-500 QPS)**
- Horizontal scaling (5-10 instances)
- Database optimization + read replicas
- Caching layer (Redis)
- Regional failover
- Cost: $5-10k/month

**Level 3: Scale (500-2000 QPS)**
- Load balancing
- Multi-region active-active
- Sharding by region
- Advanced caching
- Cost: $20-50k/month

**Level 4: Enterprise (2000+ QPS)**
- Global CDN
- Edge deployment
- Database federation
- Advanced observability
- Cost: $100k+/month

**Architecture Evolution**:

```
L1: Simple
  Client → Server → DB

L2: Redundant
  Clients → LB → [Servers] → [DB + replicas]

L3: Regional
  Global LB → [Region1] → [Region2] → [Region3]
                   ↓
            Shared database

L4: Distributed
  CDN → Edge → [Regions] → Federation
```

**Key Inflection Points**:
- 100 QPS: Add load balancer
- 500 QPS: Add caching layer
- 1000 QPS: Multi-region active-active
- 5000 QPS: Edge deployment

**Cost Scaling**:
```
100 QPS:   $1k/month
500 QPS:   $10k/month
1000 QPS:  $50k/month
5000 QPS:  $200k/month
```

**Checklist**:
- [ ] Growth path clear (L1 → L4)
- [ ] Inflection points identified
- [ ] Cost curve understood
- [ ] Architecture proven to scale

---

## Stage 7: Cost Model (15 min)

**Goal**: Build detailed cost model with ROI analysis.

**Cost Drivers** (1000 QPS):

1. **LLM API**: 80-90% of cost
   - Input tokens: $0.00075/1K (GPT-4o mini)
   - Output tokens: $0.003/1K
   - 1M tokens/day = ~$900/day = $27k/month

2. **Infrastructure**: 5-10%
   - Compute: $10k/month
   - Database: $5k/month
   - Networking: $2k/month

3. **Operations**: 5-10%
   - Team: $20k/month
   - Tools/CI: $2k/month

**Total**: ~$55-70k/month

**Cost Optimization Levers**:

1. **Model selection**: 100x difference
   - GPT-4o mini: $0.00015/1K input
   - GPT-4o: $0.015/1K input
   - Use mini for routing, GPT-4o for reasoning

2. **Caching**: 7-9x reduction
   - 70-90% cache hit rate
   - Cache exact answers
   - Semantic matching for similar

3. **Infrastructure**: 50% reduction
   - Auto-scale (don't run max)
   - Batch processing off-peak
   - Right-size instances

4. **Token reduction**: 30% reduction
   - Prompt optimization
   - Shorter context
   - Retrieval (don't retrieve all)

**ROI Calculation**:

```
Cost to build: $500k (team, infrastructure)
Monthly cost: $50k
Customer value: $200k/month

Payback period: 3 months
Year 1 profit: $1.9M (after costs)
```

**Output**:
- Cost breakdown by component
- Scaling cost curve
- ROI analysis
- Break-even timeline

**Checklist**:
- [ ] Cost model built
- [ ] Assumptions clear
- [ ] Optimization levers identified
- [ ] ROI positive
- [ ] Break-even < 1 year

---

## Stage 8: Tools & API Integration (15 min)

**Goal**: Design all external integrations.

**Tool Design**:

For each tool:
```
Tool: [name]
Purpose: [what it does]
Params: [inputs with types]
Returns: [outputs with format]
Errors: [failure modes + codes]
Latency: [p50, p99]
Limit: [rate limit, payload size]
Fallback: [what if it fails]
Cost: [per call]
```

**Integration Patterns**:

1. **Read-Only**: Database queries, search
   - Cacheable
   - Low risk
   
2. **State-Changing**: Orders, payments, deletions
   - Idempotency keys required
   - Audit trail required
   - Reversible (rollback)
   
3. **External API**: 3rd party services
   - Circuit breaker
   - Fallback strategy
   - Rate limiting

**Checklist**:
- [ ] All tools specified
- [ ] Params/returns/errors clear
- [ ] Latency known
- [ ] Limits enforced
- [ ] Fallbacks defined

---

## Stage 9: Safety & Compliance (15 min)

**Goal**: Design guardrails and risk mitigation.

**4-Layer Safety Model**:

**Layer 1: Input**
- Jailbreak detection
- Rate limiting per user
- Request validation

**Layer 2: Policy**
- Deterministic rules (agent can't bypass)
- Example: "Max refund $200"
- Enforced in tool, not in agent

**Layer 3: Output**
- Fact-checking
- PII detection & masking
- Format validation

**Layer 4: Action**
- Idempotency keys (no double-execution)
- Audit log every action
- Rollback capability

**Compliance Considerations**:

1. **Regulated Industries**: Financial, healthcare, legal
   - Disclosure required
   - Audit trail mandatory
   - Human review for high-impact

2. **Data Protection**: GDPR, CCPA, etc.
   - Right to deletion
   - Consent tracking
   - Data residency

3. **Accessibility**: ADA, WCAG
   - Works for all users
   - Explanations provided

**Risk Assessment**:

```
Risk: Agent refuses legitimate request
Severity: High (revenue impact)
Mitigation: Escalation to human

Risk: Agent hallucinates facts
Severity: High (customer harm)
Mitigation: Fact-checking before output

Risk: Agent reveals PII
Severity: Critical (compliance violation)
Mitigation: Output masking + audit
```

**Checklist**:
- [ ] 4-layer model designed
- [ ] Policies are deterministic
- [ ] Compliance needs identified
- [ ] Risks mapped + mitigated
- [ ] Audit logging planned

---

## Stage 10: Operations & Observability (15 min)

**Goal**: Build monitoring and incident response.

**Key Metrics**:

**Operational** (Real-time):
- Latency: p50, p95, p99 (target: <2s p99)
- Error rate: % failing (target: <1%)
- Safety: Violations per day (target: 0)
- Throughput: Actual QPS

**Business** (Daily):
- Resolution rate: % resolved on 1st contact
- Customer satisfaction: CSAT or NPS
- Cost per interaction
- Revenue impact

**Infrastructure** (Continuous):
- CPU/memory utilization
- Database latency
- API error rates
- Cache hit rate

**Alerting Strategy**:

| Severity | Trigger | Action | Response |
|----------|---------|--------|----------|
| Critical | Error rate > 5% OR Safety violation | Page on-call | Immediate (< 5 min) |
| High | p99 latency > 10s OR Cost spike | Slack/email | 15-30 min |
| Medium | Instance unhealthy OR Cache miss rate > 50% | Slack | 1-2 hour |
| Low | Disk usage > 80% | Log/ticket | Standard ticket |

**Incident Response**:

```
Detection: Automated alert (< 1 min)
  ↓
Triage: Severity & scope (< 5 min)
  ↓
Mitigation: Rollback or failover (< 10 min)
  ↓
Root cause: Investigation (1-24 hours)
  ↓
Prevention: Code change or policy (ongoing)
```

**Runbooks**: For top 5 failure scenarios
- Instance crash → restart
- Database latency spike → failover
- Cascading failures → circuit breaker
- Cost spike → investigate token usage
- Safety violation → halt & investigate

**Output**:
- Monitoring dashboard (what to watch)
- Alert rules (when to page)
- Incident response playbook

**Checklist**:
- [ ] All metrics defined
- [ ] Dashboard created
- [ ] Alerts configured + tested
- [ ] Runbooks written (top 5)
- [ ] On-call rotation planned
- [ ] Blameless post-mortem process

---

## Stage 11: Team & Organization (10 min)

**Goal**: Design team structure to build and operate system.

**Team Composition** (Year 1):

**Engineering** (4-5 people):
- 1 Principal Engineer (architecture, decisions)
- 2 Senior Engineers (core system)
- 1 Backend Engineer (integrations)
- 1 DevOps Engineer (deployment, monitoring)

**Product** (1-2 people):
- 1 PM (requirements, roadmap)
- 1 Data analyst (metrics)

**Operations** (1-2 people):
- 1 On-call engineer (incident response)
- 1 Technical support (customer issues)

**Key Responsibilities**:

| Role | Responsibility |
|------|-----------------|
| Principal | Architecture, trade-offs, roadmap |
| Senior Eng | Core logic, safety, testing |
| Backend Eng | Tool integrations, APIs |
| DevOps | Deployment, monitoring, scaling |
| PM | Requirements, prioritization, metrics |

**Communication**:
- Weekly design review (architecture decisions)
- Bi-weekly roadmap sync
- Daily standup for critical issues
- Monthly retrospective (what worked/failed)

**Knowledge Management**:
- Design docs for all major decisions
- Runbooks for operations
- Video walkthrough of architecture
- Decision log (why we chose X over Y)

**Checklist**:
- [ ] Team composition defined
- [ ] Roles clear
- [ ] Communication cadence set
- [ ] Knowledge transfer planned

---

## Stage 12: Roadmap (10 min)

**Goal**: Plan evolution over 1-3 years.

**Phase 1: MVP (Months 1-3)**
- Core functionality
- Single region
- Manual operations
- KPI: Launch on time

**Phase 2: Growth (Months 4-9)**
- Multi-region
- Auto-scaling
- Advanced monitoring
- KPI: 90% uptime, $50k/month revenue

**Phase 3: Scale (Months 10-18)**
- Edge deployment
- Advanced personalization
- Self-service API
- KPI: $200k/month revenue, 99.95% uptime

**Phase 4: Leadership (Months 19+)**
- Enterprise features
- Industry-specific verticals
- Ecosystem/partners
- KPI: Market leader in category

**Key Inflection Points**:

| Month | Event | Impact |
|-------|-------|--------|
| Month 3 | MVP launch | Revenue starts |
| Month 6 | Multi-region | 2x availability |
| Month 9 | Profitability | Positive unit economics |
| Month 12 | Scale | 10x users |
| Month 18 | Market leader | Industry recognition |

**Risks & Mitigations**:

```
Risk: LLM API pricing increases
Mitigation: Build fine-tuned model fallback

Risk: Competitor launches similar
Mitigation: Lock in customers early, differentiate on reliability

Risk: Safety issues discovered
Mitigation: Robust monitoring + rapid response capability

Risk: Team burnout at scale
Mitigation: Hire early, invest in tools
```

**Output**:
- Phase-wise roadmap (1 year minimum)
- Key metrics per phase
- Risk register

**Checklist**:
- [ ] Phases defined
- [ ] Milestones clear
- [ ] Team growth planned
- [ ] Risks identified + mitigated
- [ ] Success metrics per phase

---

## Complete Design Deliverables

**After all 12 stages, present**:

1. Business case & strategy (1 page)
2. Competitive analysis (1 page)
3. Requirements & constraints (1 page)
4. Architecture diagram + explanation (2 pages)
5. Scaling roadmap (1 page)
6. Cost model & ROI (1 page)
7. Tool specifications (1 page per tool)
8. Safety & compliance design (1 page)
9. Operations & monitoring plan (1 page)
10. Team structure (1 page)
11. Product roadmap (1 page)

**Total**: 12-15 pages, production-ready, strategic design

---

## In a Principal Engineer Interview (120 min)

1. Business strategy (10 min) - Why this?
2. Architecture (20 min) - How does it work?
3. Scaling (15 min) - How do you grow?
4. Cost (10 min) - Business case?
5. Safety/Ops (15 min) - How do you operate?
6. Team/Roadmap (15 min) - How do you execute?
7. Trade-offs (15 min) - Why these decisions?
8. Questions (10 min)

**What interviewers look for**:
- ✅ Strategic thinking (business aligned)
- ✅ Trade-off analysis (why X over Y)
- ✅ Scalability built-in (not bolt-on)
- ✅ Cost awareness (ROI-driven)
- ✅ Operational excellence (monitoring, runbooks)
- ✅ Team leadership (org design, communication)
- ✅ Long-term vision (roadmap thinking)

---

## By End of Stage 12

You can answer:
- ✅ Why should we build this?
- ✅ Why now?
- ✅ Why us?
- ✅ How does it work?
- ✅ How does it scale?
- ✅ What does it cost?
- ✅ How do we operate it?
- ✅ How do we build the team?
- ✅ What's the 3-year vision?
- ✅ What could go wrong?

**If you can answer all clearly, you have a Principal Engineer design.**

---

**150 minutes, 12 stages, complete strategic design for scale.**
