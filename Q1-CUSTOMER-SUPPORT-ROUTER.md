# Q1: Customer Support Router

## Phase 1: Clarifying Questions

**Q1.1**: What are the input channels?
**A**: Email, chat widget, support form submissions

**Q1.2**: How many unique issue types do we expect?
**A**: 15-20 distinct categories (refund, bug, feature request, billing, password reset, etc.)

**Q1.3**: For each category, is the resolution path deterministic or emergent?
**A**: 
- Refund: Yes (deterministic - check policy → approve/deny)
- Bug: No (emergent - depends on complexity, OS, version)
- Feature Request: Yes (deterministic - acknowledge → backlog)
- Password Reset: Yes (deterministic - send link → close)
- Billing: Mixed (simple payment issues deterministic, disputes emergent)

**Q1.4**: Do we have FAQ/knowledge base for simple issues?
**A**: Yes, 200+ FAQ articles covering 60% of common questions

**Q1.5**: What's the cost of error? (wrong routing, wrong decision)
**A**: Medium ($50-200 per error - customer frustration, re-routing cost)

**Q1.6**: Do we need agent judgment in any category?
**A**: Yes:
- Billing disputes (should we refund despite policy?)
- Complex bugs (is this user error or real bug?)
- Feature requests (should we fast-track any?)

**Q1.7**: What's the SLA (time to respond)?
**A**: 
- FAQ resolutions: Immediate
- Routing to team: < 5 minutes
- Escalations: < 15 minutes

**Q1.8**: Volume expectations?
**A**: 10K-50K tickets/month, peak 500 TPS

---

## Phase 2: Final Refined Requirements

### Functional Requirements

| ID | Requirement | Success Metric |
|----|-------------|-----------------|
| FR1 | Parse tickets from email, chat, forms with metadata extraction | 100% parse success on valid input |
| FR2 | Classify ticket intent into 15-20 predefined categories | ≥ 90% accuracy vs manual review |
| FR3 | Search FAQ database and match relevant articles | ≥ 85% FAQ match accuracy |
| FR4 | Auto-close FAQ-matched tickets without human intervention | 20-30% auto-resolution rate |
| FR5 | Route non-FAQ tickets to correct team queue | ≥ 95% routing accuracy |
| FR6 | Make judgment calls on edge cases (refund eligibility, escalation) | ≥ 85% reviewer agreement on reasoning |

### Non-Functional Requirements

| ID | Requirement | Success Metric |
|----|-------------|-----------------|
| NFR1 | Explain every decision with reasoning & audit trail | 100% of decisions logged with reasoning |
| NFR2 | Detect and block spam, XSS, PII exposure | Zero security breaches in audit |
| NFR3 | Meet response SLA: immediate for FAQ, < 5min routing, < 15min escalation | P99 latency < 2s FAQ, < 60s routing |
| NFR4 | Minimize API cost | ≤ $0.001 per ticket |

---

## Phase 3: Workflow vs Agent vs Hybrid Decision (Per Requirement)

```
WORKFLOW = Deterministic steps, same path always, rule-based decision
AGENT    = Reasoning required, judgment call, flexible based on context  
HYBRID   = Mix of deterministic + reasoning in same requirement
```

### FR1: Parse tickets
```
Decision: ✅ WORKFLOW
Reason: Input parsing is mechanical, deterministic
Steps: Extract subject, body, channel, timestamp, customer_id
No judgment involved → Always same process
```

### FR2: Classify intent
```
Decision: ✅ WORKFLOW
Reason: Classify into predefined 15-20 categories
Using: Rules-based classifier or lightweight model
No judgment → Always same classification logic
```

### FR3: Search FAQ
```
Decision: ✅ AGENT
Reason: Requires judgment "is this match good enough?"
Agent decides: 
  - Search FAQ for relevant articles
  - Evaluate: Is match quality ≥ 80%?
  - Personalize: Should we adjust tone based on customer tier?
Can't be deterministic → Context matters
```

### FR4: Auto-close FAQ tickets
```
Decision: ✅ AGENT
Reason: Requires judgment "should we auto-resolve or escalate?"
Agent decides:
  - Is FAQ confidence high enough?
  - Is customer tone positive or frustrated?
  - Is customer enterprise (always escalate)?
  - Is this customer's first support contact?
Confidence thresholds + context = Requires reasoning
```

### FR5: Route to team
```
Decision: ✅ WORKFLOW
Reason: Once category is determined, routing is deterministic
Routes:
  - technical_category → technical_queue
  - billing_category → billing_queue
  - feature_request → features_queue
No judgment → Always same routing per category
```

### FR6: Judgment calls (edge cases)
```
Decision: ✅ AGENT
Reason: These inherently need reasoning
Examples:
  - Refund dispute: "Policy says no, but customer had bad experience. Refund?"
  - Escalation: "Is this urgent enough for senior agent?"
  - Complex bug: "Is this user error or real bug?"
No rules work → Requires flexible analysis
```

### NFR1: Explain decisions
```
Decision: ✅ WORKFLOW + ✅ AGENT
Workflow logs: Parse step → Classify step → Route decision
Agent logs: Reasoning chain → Confidence scores → Final decision
Both must audit trail
```

### NFR2: Security & Safety
```
Decision: ✅ WORKFLOW + ✅ AGENT
Workflow: Input validation (block spam, XSS, > 2KB)
Agent: Output validation (no PII in response, no policy violations)
Layered security
```

### NFR3: SLA compliance
```
Decision: Infrastructure + Architecture
Not "workflow vs agent" → This is deployment/scaling concern
Covered in HLD section
```

### NFR4: Cost control
```
Decision: ✅ WORKFLOW (cheap) + ✅ AGENT (expensive)
Workflow: Use GPT-4o Mini (cheap, fast)
Agent: Use same GPT-4o Mini initially, upgrade only if accuracy issues
Economical model selection
```

---

### Summary Decision Table

| Requirement | Type | Component | Why |
|-------------|------|-----------|-----|
| FR1: Parse tickets | WORKFLOW | Input Parsing | Deterministic mechanical steps |
| FR2: Classify intent | WORKFLOW | Classification | Rule-based, predefined categories |
| FR3: Search FAQ | AGENT | Judgment | Is match sufficient? Context matters |
| FR4: Auto-close FAQ | AGENT | Judgment | Confidence thresholds + customer context |
| FR5: Route to team | WORKFLOW | Routing | Deterministic once category known |
| FR6: Edge cases | AGENT | Judgment | Refund disputes, escalations need reasoning |
| NFR1: Explain decisions | BOTH | Logging | Workflow logs steps, agent logs reasoning |
| NFR2: Security | BOTH | Validation | Input (workflow) + output (agent) filtering |
| NFR3: SLA compliance | INFRASTRUCTURE | Deployment | ECS scaling, caching strategy (HLD) |
| NFR4: Cost control | BOTH | Model Selection | Cheap model for all, expensive only if needed |

**Architecture Consequence**:
- **60% Workflow**: Parsing + Classification + Routing (FR1, FR2, FR5)
- **40% Agent**: FAQ matching + Auto-resolve judgment + Edge case reasoning (FR3, FR4, FR6)
- **Hybrid System**: Workflow backbone for routing, Agent inside branches for decisions

---

## Phase 4: Architecture & Design

### LLD: Low-Level Design

#### 1.1 System Architecture

```mermaid
graph TD
    A["Incoming Ticket"] -->|Parse| B["Workflow: Input Parsing"]
    B -->|Clean & Extract| C["Workflow: Intent Classification"]
    C -->|Determine Category| D{Category?}
    
    D -->|FAQ-eligible| E["Agent: FAQ Decision<br/>─────<br/>Search FAQ<br/>Check confidence<br/>Get context<br/>Decide: resolve or escalate?"]
    D -->|Needs Routing| F["Workflow: Route to Team Queue<br/>─────<br/>Technical Queue<br/>Billing Queue<br/>Feature Queue"]
    D -->|Edge Case| G["Agent: Judgment Call<br/>─────<br/>Check policies<br/>Analyze dispute<br/>Make decision<br/>Escalate if uncertain"]
    
    E -->|Confidence ≥ 0.8| E1["Send FAQ Response<br/>+ Close"]
    E -->|Confidence < 0.8| E2["Escalate to Human<br/>+ Add context"]
    
    G -->|Decision Made| G1["Create Ticket<br/>+ Add reasoning"]
    
    F --> H["Send to Team<br/>+ Add context"]
    E1 --> I["Audit Log<br/>+ Send"]
    E2 --> I
    G1 --> I
    H --> I
    I --> J["End"]
    
    style B fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px
    style C fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px
    style F fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px
    style E fill:#bbdefb,stroke:#1565c0,stroke-width:2px
    style G fill:#bbdefb,stroke:#1565c0,stroke-width:2px
    style D fill:#fff9c4,stroke:#f57f17,stroke-width:2px
```

#### 1.2 Workflow Tools

| Tool | Purpose | Input | Output | Why Workflow |
|------|---------|-------|--------|-------------|
| **parse_ticket** | Extract structured data | raw_email/chat | ticket_id, subject, body, channel, timestamp | Deterministic parsing |
| **classify_intent** | Determine category | subject, body | category, confidence | Rule-based classification |
| **route_to_queue** | Add ticket to team queue | ticket_id, category, priority | queue_position, estimated_response_time | Deterministic routing |
| **send_to_customer** | Deliver response | ticket_id, message, type | delivery_status, message_id | Delivery mechanism |

#### 1.3 Agent Tools

| Tool | Purpose | Input | Output | Why Agent |
|------|---------|-------|--------|-----------|
| **search_faq** | Find relevant FAQ articles | query, category | articles[], top_match_confidence | Agent decides if match sufficient |
| **get_customer_context** | Retrieve customer history | customer_id, days_back | previous_tickets, tier, sentiment | Agent personalizes response |
| **check_refund_policy** | Check if refund eligible | customer_id, order_id, reason | is_eligible, refund_amount, policy_reason | Agent decides to override or accept |
| **escalate_with_reasoning** | Escalate + document reasoning | ticket_id, reason, confidence | escalation_id, assigned_agent | Agent documents complex reasoning |

#### 1.4 Agent Reasoning Loops

**Agent Loop 1: FAQ Decision**
```
1. Receive: ticket classified as FAQ-eligible
2. Search FAQ database with ticket text
3. Get top 3 results + confidence scores
4. Retrieve customer context (tier, history, sentiment)
5. Decide:
   - If confidence ≥ 0.8 AND customer tier ≠ enterprise → Send FAQ
   - If confidence < 0.8 OR customer is frustrated → Escalate
   - If customer is enterprise → Escalate regardless
6. Send decision + reasoning to audit log
```

**Agent Loop 2: Judgment Call (Refund Disputes)**
```
1. Receive: ticket classified as refund but policy says ineligible
2. Retrieve: order details, customer history, reason for dispute
3. Analyze: Is this a gray area? Policy exception justified?
4. Decide:
   - If customer never refunded before + legit reason → Approve
   - If customer abuse history → Deny
   - If unclear → Escalate to human
5. Send decision + reasoning trace to audit log
```

#### 1.5 State Management

**Workflow State** (Linear):
```
ticket_state = {
  id: "TKT-001",
  stage: "parsing" → "classified" → "routed" → "response_sent"
  category: "faq" | "technical" | "billing" | "escalation"
  category_confidence: 0.92
}
```

**Agent State** (Branching):
```
agent_decision = {
  branch: "faq_matching" | "judgment_call",
  reasoning: "...",
  confidence: 0.87,
  tools_called: ["search_faq", "get_customer_context"],
  final_decision: "resolve" | "escalate"
}
```

**Storage**:
- PostgreSQL: ticket state, decisions, audit log
- Redis: active tickets (TTL 24h), FAQ cache (TTL 1h)
- S3: archived tickets > 30 days

#### 1.6 Safety Guardrails

**Workflow Safety**:
- Input validation: Reject > 2KB, block known spam patterns
- Category validation: Only predefined categories allowed
- Output validation: All responses reviewed for PII before sending

**Agent Safety**:
- Confidence threshold: Never send FAQ below 0.8 confidence
- Policy override: Refund exceptions logged with full reasoning
- Escalation triggers:
  - Customer sentiment = very negative
  - Confidence score < 0.5
  - Customer tier = enterprise
  - Decision contradicts policy (require audit)

#### 1.7 Cost Analysis (LLD)

**Model Selection**: GPT-4o Mini (95% accuracy, $0.00015 per 1K tokens)

**Cost Breakdown per 1000 Tickets**:
```
Workflow (Classification): 500 calls × $0.00015 = $0.075
Agent (FAQ Decision):      300 calls × $0.0003  = $0.090
Agent (Judgment Call):     100 calls × $0.0005  = $0.050
─────────────────────────────────────────────────
Total per 1000: $0.215
Daily (50K tickets): $10.75
Monthly (1.5M): $322.50
Cost per ticket: $0.000215
```

**Upgrade Triggers**:
- If classification accuracy < 85% → Claude 3.5 Sonnet (+0.6x cost)
- If FAQ matching < 80% → Better semantic model needed

---

### HLD: High-Level Design

#### 2.1 Deployment Architecture

```mermaid
graph TB
    A["Email/Chat<br/>Channels"] -->|Webhook| B["SQS Queue"]
    B -->|Dequeue| C["ECS Fargate Task<br/>Stateless Container"]
    C -->|State/Results| D["RDS PostgreSQL<br/>Primary + Replica"]
    C -->|Cache| E["ElastiCache Redis"]
    C -->|Search| F["Elasticsearch<br/>FAQ Index"]
    C -->|Send| G["SNS/SES<br/>Notifications"]
    D -->|Archive| H["S3 Glacier<br/>30+ days"]
    
    style B fill:#ffe0b2
    style C fill:#bbdefb
    style D fill:#c8e6c9
    style E fill:#ffe0b2
    style F fill:#ffe0b2
```

#### 2.2 Infrastructure Stack

**Compute** (ECS Fargate):
- Task: 0.25 vCPU, 512 MB RAM
- Min: 2 tasks (high availability)
- Max: 50 tasks (burst to 500 TPS)
- Auto-scale: Queue depth > 100 messages

**Database** (RDS PostgreSQL):
- Instance: db.t4g.small
- Multi-AZ: Enabled
- Storage: 50 GB gp3, auto-scale to 500 GB
- Backups: Daily snapshots, 30-day retention

**Cache** (ElastiCache Redis):
- Node: cache.t4g.micro × 2 (Multi-AZ)
- Keys: active_tickets (TTL 24h), faq_results (TTL 1h)
- Eviction: allkeys-lru

**Search** (Elasticsearch):
- Nodes: 3 (high availability)
- Storage: 100 GB
- Replicas: 1 per shard

#### 2.3 Scaling Strategy

| Load | Compute | Latency | Strategy |
|------|---------|---------|----------|
| Normal (100 TPS) | 20 tasks | < 500ms | Baseline, cache FAQ |
| Peak (500 TPS) | 100 tasks | < 2s | Auto-scale out, batch FAQ searches |
| Burst (1000 TPS) | 200 tasks | < 5s | Manual scale, consider tiering |

#### 2.4 Monitoring

**Key Metrics**:
- Workflow accuracy: classification accuracy ≥ 90%
- Agent accuracy: FAQ match ≥ 85%, judgment agreement ≥ 80%
- Latency: p95 < 2s, p99 < 5s
- Cost: ≤ $0.001 per ticket

**Alerts**:
- Accuracy drops below target → Review recent agent decisions
- Latency > 3s for 5 min → Check queue depth, scale out
- Cost per ticket > $0.001 → Audit model calls

#### 2.5 Disaster Recovery

| Component | RTO | RPO | Strategy |
|-----------|-----|-----|----------|
| PostgreSQL | 5 min | 1 hour | Multi-AZ + automated failover |
| Redis Cache | 2 min | None | Stateless, rebuild from DB |
| Elasticsearch | 10 min | 1 hour | Snapshot restore from S3 |
| ECS Tasks | 30 sec | None | Auto-restart failed containers |

#### 2.6 Cost Estimation (HLD)

**Monthly Breakdown** (10K tickets/day = 300K/month):
```
Compute (ECS Fargate):        $25
Database (RDS PostgreSQL):    $50
Cache (ElastiCache):          $30
Search (Elasticsearch):      $200
Storage (S3 Archive):         $5
Monitoring (CloudWatch):     $10
─────────────────────────────
Infrastructure: $320

API Costs (GPT-4o Mini):      $65
─────────────────────────────
TOTAL: $385/month
Cost per ticket: $0.00128
```

---

## Validation Checklist

- [x] Requirements derived from questions, not assumptions
- [x] Workflow/agent mapping explicit for each requirement
- [x] Architecture shows workflow backbone + agent branches
- [x] Tools segregated by component type
- [x] Agent loops documented with decision logic
- [x] Safety guardrails tied to requirements
- [x] State management supports both workflow and agent
- [x] LLD cost transparent
- [x] HLD deployment realistic on AWS
- [x] Monitoring metrics tied to requirements
