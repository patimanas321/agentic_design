# Q1: Customer Support Router

## 1. Ask / Question

**Problem**: Incoming support tickets (email, chat) need to be triaged efficiently. Some require human review, some can be auto-resolved with FAQ answers, some need routing to specific teams.

**Goal**: Build a system that:
- Automatically resolves simple FAQ questions
- Routes complex issues to the right team
- Handles edge cases (refund disputes, escalations)
- Keeps costs low
- Maintains full audit trail

---

## 2. Clarifying Questions

| Q | Answer |
|---|--------|
| **Q2.1**: What are input channels? | Email, chat widget, support form submissions |
| **Q2.2**: How many issue categories? | 15-20 (refund, bug, feature, billing, password reset, etc.) |
| **Q2.3**: Is resolution path deterministic? | Mixed: Refund (yes), Bug (no), Feature (yes), Billing (mixed) |
| **Q2.4**: Do we have a knowledge base? | Yes, 200+ FAQ articles covering ~60% of questions |
| **Q2.5**: Cost of error? | Medium ($50-200 per error) |
| **Q2.6**: Need judgment calls? | Yes (refund exceptions, escalations, complex bugs) |
| **Q2.7**: SLA requirement? | FAQ: immediate, Routing: < 5 min, Escalation: < 15 min |
| **Q2.8**: Volume? | 10K-50K tickets/month, peak 500 TPS |

---

## 3. Requirements

### Functional Requirements

| ID | Requirement | Success Metric |
|----|-------------|-----------------|
| **F1** | Parse tickets from multiple channels (email, chat, forms) | 100% parse success on valid input |
| **F2** | Classify ticket intent into predefined categories | ≥ 90% accuracy vs manual review |
| **F3** | Search FAQ database and match relevant articles | ≥ 85% FAQ match accuracy |
| **F4** | Auto-resolve FAQ matches without human | 20-30% auto-resolution rate |
| **F5** | Route non-FAQ tickets to correct team queue | ≥ 95% routing accuracy |
| **F6** | Make judgment calls on edge cases | ≥ 85% reviewer agreement on reasoning |
| **F7** | Auto-approve refunds up to $200 within policy | 95%+ of qualifying <$200 refunds approved in < 2s |

### Technical Requirements

| ID | Requirement | Success Metric |
|----|-------------|-----------------|
| **T1** | Complete audit trail for every decision | 100% decisions logged with reasoning |
| **T2** | Prevent spam, XSS, PII leakage | Zero security breaches in audit |
| **T3** | Meet response SLA targets | P99 latency < 2s FAQ, < 60s routing |
| **T4** | Keep API costs low per ticket | ≤ $0.001 per ticket |
| **T5** | Track cost per customer session | Average session cost (multi-ticket) ≤ $0.005 |

---

## 4. The Plan: Workflow vs Agent vs Hybrid

### Decision Framework

For each requirement, determine: **Is this deterministic (WORKFLOW) or requires judgment (AGENT)?**

```
WORKFLOW = Same steps always, deterministic, rule-based
AGENT    = Judgment needed, flexible, context-dependent
HYBRID   = Mix of both
```

### Per-Requirement Decision

| Req | Type | Decision | Why |
|-----|------|----------|-----|
| **F1: Parse** | Functional | ✅ WORKFLOW | Mechanical input extraction, same process always |
| **F2: Classify** | Functional | ✅ WORKFLOW | Predefined 15-20 categories, rule-based routing |
| **F3: FAQ Match** | Functional | ✅ AGENT | Requires judgment: "Is 85% confidence sufficient?" |
| **F4: Auto-resolve** | Functional | ✅ AGENT | Requires judgment: "Should we auto-close or escalate?" |
| **F5: Route** | Functional | ✅ WORKFLOW | Once category determined, routing is deterministic |
| **F6: Edge cases** | Functional | ✅ AGENT | Refund disputes, escalations need reasoning |
| **F7: Auto-refund <$200** | Functional | ✅ AGENT | Requires judgment: "Is refund within policy? Customer history?" |
| **T1: Audit** | Technical | ✅ BOTH | Workflow logs steps, Agent logs reasoning |
| **T2: Security** | Technical | ✅ BOTH | Workflow validates input, Agent validates output |
| **T3: SLA** | Technical | 🏗️ HLD | Infrastructure scaling, caching (not arch decision) |
| **T4: Cost/ticket** | Technical | ✅ BOTH | Use cheap model (GPT-4o Mini) for all |
| **T5: Cost/session** | Technical | 📊 MONITORING | Track multi-ticket sessions, not a constraint |

---

## 4. The Plan: Workflows & Agents

### Component Architecture

**System Type**: HYBRID
- **3 Workflows** (Executor-based DAGs): Deterministic, rule-based
- **2 Agents** (LLM-based with tools): Reasoning-based decisions

### Workflows (Executors-based DAGs)

| Workflow | Purpose | Executors |
|----------|---------|-----------|
| **TICKET-PARSING-EXTRACTION** | Parse email/chat, extract metadata | Deterministic parsing logic |
| **TICKET-ROUTING-DISPATCH** | Route classified ticket to team queue | Deterministic routing rules |
| **RESPONSE-DELIVERY-NOTIFICATION** | Send response to customer | Deterministic delivery logic |

### Agents (LLM-based with Tools)

| Agent | Purpose | Tools |
|-------|---------|-------|
| **FAQ-MATCHING-RESOLVER** | Search FAQ, decide if match sufficient, auto-resolve | search_faq, get_customer_context |
| **REFUND-ESCALATION-JUDGE** | Check refund policy, make judgment calls, decide escalation | check_refund_policy, get_customer_history |

### Requirements Mapping

| Req | Assigned To | Reason |
|-----|-------------|--------|
| **F1: Parse tickets** | TICKET-PARSING-EXTRACTION | Mechanical extraction, deterministic |
| **F2: Classify intent** | TICKET-PARSING-EXTRACTION | Predefined categories, rule-based |
| **F3: FAQ Match** | FAQ-MATCHING-RESOLVER | Judgment: "Is match quality sufficient?" |
| **F4: Auto-resolve FAQ** | FAQ-MATCHING-RESOLVER | Judgment: "Should we auto-close or escalate?" |
| **F5: Route to team** | TICKET-ROUTING-DISPATCH | Deterministic routing per category |
| **F6: Edge cases** | REFUND-ESCALATION-JUDGE | Judgment: refund disputes, escalations |
| **F7: Auto-refund <$200** | REFUND-ESCALATION-JUDGE | Judgment: policy override decisions |
| **T1: Audit** | Both | Workflows log execution, Agents log reasoning |
| **T2: Security** | Both | Workflows validate input, Agents validate output |
| **T3: SLA** | Infrastructure (HLD) | Deployment, scaling, caching |
| **T4: Cost/ticket** | Both | Model selection (GPT-4o Mini) |
| **T5: Cost/session** | Monitoring | Track session-level costs |

### High-Level Flow

```
Incoming Ticket
      ↓
[TICKET-PARSING-EXTRACTION Workflow]
  ├─ Parse email/chat
  ├─ Extract metadata
  ├─ Classify intent (F1, F2)
      ↓
  Category determined → Branch
      ├─ FAQ-eligible:        [FAQ-MATCHING-RESOLVER Agent] (F3, F4)
      ├─ Standard routing:    [TICKET-ROUTING-DISPATCH Workflow] (F5)
      └─ Complex/edge case:   [REFUND-ESCALATION-JUDGE Agent] (F6, F7)
      ↓
[RESPONSE-DELIVERY-NOTIFICATION Workflow]
  ├─ Send response
  ├─ Log decision
  └─ Close or escalate
```

---

## 5. LLD: Low-Level Design

### 5.1 System Architecture

```mermaid
graph TD
    A["Incoming Ticket<br/>Email/Chat/Form"] -->|Parse| B["TICKET-PARSING-EXTRACTION<br/>Workflow<br/>─────<br/>parse_executor<br/>classify_executor"]
    
    B -->|Category| D{Which Path?}
    
    D -->|FAQ-eligible| E["FAQ-MATCHING-RESOLVER<br/>Agent<br/>─────<br/>search_faq tool<br/>get_customer_context tool<br/>LLM: Decide resolve?"]
    
    D -->|Standard| F["TICKET-ROUTING-DISPATCH<br/>Workflow<br/>─────<br/>route_executor"]
    
    D -->|Complex| G["REFUND-ESCALATION-JUDGE<br/>Agent<br/>─────<br/>check_refund_policy tool<br/>get_customer_history tool<br/>LLM: Make judgment"]
    
    E -->|≥0.8 confidence| E1["RESPONSE-DELIVERY-NOTIFICATION<br/>Workflow<br/>send_response_executor"]
    E -->|<0.8 confidence| E2["Escalate"]
    
    G -->|Decision| G1["RESPONSE-DELIVERY-NOTIFICATION<br/>Workflow<br/>send_response_executor"]
    
    F --> H["RESPONSE-DELIVERY-NOTIFICATION<br/>Workflow<br/>send_response_executor"]
    E2 --> H
    
    H --> I["Audit Log"]
    
    style B fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px
    style F fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px
    style E fill:#bbdefb,stroke:#1565c0,stroke-width:2px
    style G fill:#bbdefb,stroke:#1565c0,stroke-width:2px
    style H fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px
    style D fill:#fff9c4,stroke:#f57f17,stroke-width:2px
```

### 5.2 Workflow Executors

| Workflow | Executor | Input | Output | Logic |
|----------|----------|-------|--------|-------|
| **TICKET-PARSING-EXTRACTION** | parse_ticket_executor | raw_email/chat | ticket_id, subject, body, channel | Regex parsing, metadata extraction |
| **TICKET-PARSING-EXTRACTION** | classify_intent_executor | subject, body | category, confidence (0-1) | Rule-based classification into 15-20 categories |
| **TICKET-ROUTING-DISPATCH** | route_executor | ticket_id, category | queue_id, position | Deterministic category→queue mapping |
| **RESPONSE-DELIVERY-NOTIFICATION** | send_response_executor | ticket_id, message, type | delivery_status, message_id | Email/chat delivery API call |

### 5.3 Agent Tools

| Agent | Tool | Input | Output | Purpose |
|-------|------|-------|--------|---------|
| **FAQ-MATCHING-RESOLVER** | search_faq | query, category | articles[], confidence_scores | Agent decides: "Is top match sufficient?" |
| **FAQ-MATCHING-RESOLVER** | get_customer_context | customer_id | previous_tickets, tier, sentiment | Agent personalizes: "Should we auto-resolve?" |
| **REFUND-ESCALATION-JUDGE** | check_refund_policy | customer_id, order_id, reason | is_eligible, refund_amount, policy_exceptions | Agent decides: "Should we override policy?" |
| **REFUND-ESCALATION-JUDGE** | get_customer_history | customer_id, days_back | previous_tickets, refund_count, churn_risk | Agent contextualizes: "Is this customer reliable?" |

### 5.3 Agent Tools

| Tool | Input | Output | Judgment |
|------|-------|--------|----------|
| **search_faq** | query, category, max_results | articles[], confidence_scores | Agent decides: "Is top match good enough?" |
| **get_customer_context** | customer_id, days_back | previous_tickets, tier, sentiment, churn_risk | Agent personalizes: "Should we be stricter/lenient?" |
| **check_policy** | customer_id, order_id, reason | is_eligible, refund_amount, policy_exceptions | Agent decides: "Should we override policy?" |
| **escalate** | ticket_id, reason, confidence | escalation_id, assigned_agent, sla | Agent documents: "Why escalate over auto-resolve?" |

### 5.4 Agent Reasoning Loops

**Agent Loop A: FAQ Confidence Decision**
```
1. Receive: Ticket classified as FAQ-eligible
2. Search FAQ: Get top 3 matches + confidence scores
3. Get context: Customer tier, previous issues, sentiment
4. Decide:
   IF confidence ≥ 0.8 AND customer_tier ≠ enterprise AND sentiment ≠ negative:
      → Send FAQ response + close (auto-resolve)
   ELSE:
      → Escalate to human with FAQ suggestions
5. Log decision: confidence score, reasoning, tools called
```

**Agent Loop B: Edge Case Judgment**
```
1. Receive: Ticket classified as edge case (e.g., refund dispute)
2. Analyze: Order details, customer history, reason for dispute
3. Check policy: Is refund eligible by policy?
4. Decide:
   IF policy says eligible:
      → Approve + process
   IF policy says ineligible BUT customer_history is clean AND reason is legitimate:
      → Make exception, approve with reason
   IF policy says ineligible AND customer has history of disputes:
      → Deny with explanation
   IF unclear:
      → Escalate to senior agent
5. Log decision: reasoning, exception justification, confidence
```

### 5.5 State Management

**Ticket State During Workflow**:
```json
{
  "ticket_id": "TKT-001",
  "workflow_stage": "parsing" → "classified" → "routed" → "response_sent",
  "category": "faq" | "technical" | "billing" | "escalation",
  "category_confidence": 0.92,
  "priority": "low" | "normal" | "high"
}
```

**Agent Decision State**:
```json
{
  "agent_decision": {
    "type": "faq_match" | "edge_case_judgment",
    "reasoning": "...",
    "confidence": 0.87,
    "tools_called": ["search_faq", "get_customer_context"],
    "final_decision": "auto_resolve" | "escalate" | "approve" | "deny"
  }
}
```

**Storage**:
- **PostgreSQL**: ticket_id, state, decisions, audit trail
- **Redis**: Active tickets (TTL 24h), FAQ cache (TTL 1h)
- **S3**: Archived tickets > 30 days

### 5.6 Safety Guardrails

**Workflow-Level Safety**:
- Input validation: Reject > 2KB, block known spam patterns, sanitize XSS
- Category validation: Only 15-20 predefined categories allowed
- Output validation: Strip PII before sending

**Agent-Level Safety**:
- Confidence threshold: Never auto-resolve FAQ below 0.8
- Policy override: Log all exceptions with full reasoning
- Enterprise tier: Auto-escalate regardless of confidence
- Negative sentiment: Auto-escalate, don't auto-resolve

**Example**:
```
Input: "Help with <script>alert('xss')</script> virus"
Workflow validates: Detect + remove malicious code
           Result: "Help with [blocked] virus"
Agent determines: Technical category → Needs escalation (security concern)
```

### 5.7 Cost Analysis (LLD)

**Model**: GPT-4o Mini (95% accuracy, $0.00015 per 1K tokens)

**Cost Breakdown per 1000 Tickets**:
```
Workflow (Classification):   500 calls × $0.00015 = $0.075
Agent (FAQ Search):          300 calls × $0.0003  = $0.090
Agent (Edge Case Logic):     100 calls × $0.0005  = $0.050
─────────────────────────────────────────────────────
Total per 1000: $0.215
Per ticket: $0.000215
```

**At Different Volumes**:
| Volume/Day | Volume/Month | Cost/Day | Cost/Month |
|-----------|--------------|----------|------------|
| 1,000 | 30K | $0.21 | $6.45 |
| 10,000 | 300K | $2.15 | $64.50 |
| 50,000 | 1.5M | $10.75 | $322.50 |

---

## 6. HLD: High-Level Design

### 6.1 Deployment Architecture

```mermaid
graph TB
    A["Email/Chat<br/>Webhooks"] -->|Queue| B["AWS SQS<br/>Ingestion Queue"]
    B -->|Dequeue| C["ECS Fargate<br/>1-50 tasks<br/>Stateless"]
    
    C -->|State| D["RDS PostgreSQL<br/>Primary + Replica<br/>Multi-AZ"]
    C -->|Cache| E["ElastiCache Redis<br/>2 nodes<br/>Multi-AZ"]
    C -->|Search| F["Elasticsearch<br/>3 nodes<br/>FAQ Index"]
    
    D -->|Archive| G["S3 Glacier<br/>30+ days"]
    
    C -->|Send Email| H["SES"]
    C -->|Send Chat| I["Slack/Teams API"]
    
    J["CloudWatch/DataDog"] -->|Monitor| C
    J -->|Monitor| D
    J -->|Monitor| E
```

### 6.2 Infrastructure Components

**Compute (ECS Fargate)**:
- Task size: 0.25 vCPU, 512 MB RAM
- Min tasks: 2 (high availability)
- Max tasks: 50 (burst capacity)
- Auto-scale: Queue depth > 100 messages

**Database (RDS PostgreSQL)**:
- Instance: db.t4g.small
- Storage: 50 GB gp3, auto-scale to 500 GB
- Backups: Daily snapshots, 30-day retention
- Multi-AZ: Enabled (automatic failover)

**Cache (ElastiCache Redis)**:
- Node type: cache.t4g.micro × 2
- TTLs: active_tickets (24h), faq_results (1h)
- Eviction: allkeys-lru

**Search (Elasticsearch)**:
- 3 nodes (high availability)
- Storage: 100 GB gp3
- Refresh interval: 1 second

### 6.3 Scaling Strategy

| Scenario | Compute | Latency | Action |
|----------|---------|---------|--------|
| Normal (100 TPS) | 20 tasks | < 500ms | Baseline |
| Peak (500 TPS) | 100 tasks | < 2s | Auto-scale out |
| Burst (1000+ TPS) | 200 tasks | < 5s | Manual scale + tier |

### 6.4 Monitoring & Alerts

**Key Metrics**:
- Classification accuracy ≥ 90%
- FAQ match accuracy ≥ 85%
- P95 latency < 2s, P99 < 5s
- Cost per ticket ≤ $0.001

**Alerts**:
- Accuracy drops below target → Review recent decisions
- Latency > 3s for 5 min → Scale out
- Cost per ticket > $0.001 → Audit model calls

### 6.5 Disaster Recovery

| Component | RTO | RPO | Strategy |
|-----------|-----|-----|----------|
| PostgreSQL | 5 min | 1 hour | Multi-AZ + automatic failover |
| Redis | 2 min | None | Stateless, rebuild from DB |
| Elasticsearch | 10 min | 1 hour | Snapshot restore |
| ECS Tasks | 30 sec | None | Auto-restart failed containers |

### 6.6 Cost Estimation (HLD)

**Monthly Infrastructure** (at 10K tickets/day = 300K/month):
```
ECS Fargate:        $25
RDS PostgreSQL:     $50
ElastiCache Redis:  $30
Elasticsearch:     $200
S3 Archive:         $5
Monitoring:        $10
─────────────────────
Infrastructure:    $320

API Costs (GPT-4o Mini): $65
─────────────────────────
TOTAL: $385/month
Per ticket: $0.00128
```

---

## Validation

- [x] Requirements driven from Q&A, not assumptions
- [x] Workflow/Agent decision explicit per requirement
- [x] Architecture shows workflow backbone + agent branches
- [x] Tools segregated by component type
- [x] Agent loops documented with decision logic
- [x] Safety guardrails tied to requirements
- [x] State management for both workflow + agent
- [x] LLD cost transparent
- [x] HLD deployment realistic on AWS
