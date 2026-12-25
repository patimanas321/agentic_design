# Q1: Customer Support Router

**Use Case**: Classify incoming support tickets by intent, route to appropriate team, and auto-resolve simple FAQ questions.

**System Type**: **HYBRID** (Workflow backbone + Agent reasoning)
- **Workflow handles**: Ticket parsing → intent classification → category routing (60% of work)
- **Agent handles**: FAQ matching, escalation decisions, response personalization (40% of work)

**Why HYBRID?**: Most tickets follow predictable paths (refund → billing, bug → technical), but each category needs nuanced reasoning (Is FAQ enough? Should we escalate? What tone?)

---

## PART 1: LLD (Low-Level Design)

### 1.1 Architecture Overview

```mermaid
graph TD
    A["Incoming Ticket<br/>(Email/Chat)"] -->|Parse| B["Input Validation"]
    B -->|Valid| C["WORKFLOW BACKBONE<br/>─────────"]
    
    C -->|Step 1| D["Intent Classifier<br/>(Extract: topic, urgency)"]
    D -->|Step 2| E{"Route Decision<br/>Which category?"}
    
    E -->|FAQ Match| F["AGENT REASONING<br/>─────────<br/>FAQ Category"]
    E -->|Technical| G["AGENT REASONING<br/>─────────<br/>Technical Category"]
    E -->|Billing| H["AGENT REASONING<br/>─────────<br/>Billing Category"]
    E -->|Complex| I["AGENT REASONING<br/>─────────<br/>Escalation Category"]
    
    F -->|Decide| F1["Is FAQ answer<br/>sufficient?"]
    F1 -->|Yes| F2["Send FAQ response<br/>+ Close"]
    F1 -->|No| F3["Escalate to human"]
    
    G -->|Decide| G1["Need hands-on<br/>troubleshooting?"]
    G1 -->|Yes| G2["Route to tech team"]
    G1 -->|No| G3["Send self-service steps"]
    
    H -->|Decide| H1["Refund eligible<br/>by policy?"]
    H1 -->|Yes| H2["Process refund<br/>+ notify billing"]
    H1 -->|No| H3["Escalate with reason"]
    
    I -->|Escalate| I1["Route to senior agent"]
    
    F2 --> J["Send Response<br/>+ Audit Log"]
    F3 --> J
    G2 --> J
    G3 --> J
    H2 --> J
    H3 --> J
    I1 --> J
    
    J --> K["End"]
    
    style C fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px
    style F fill:#e3f2fd,stroke:#1565c0,stroke-width:2px
    style G fill:#e3f2fd,stroke:#1565c0,stroke-width:2px
    style H fill:#e3f2fd,stroke:#1565c0,stroke-width:2px
    style I fill:#e3f2fd,stroke:#1565c0,stroke-width:2px
    style E fill:#fff9c4,stroke:#f57f17,stroke-width:2px
```

**Clear Segregation**:

| Component | Type | Purpose | Fixed or Flexible |
|-----------|------|---------|------------------|
| Input Parsing | Workflow | Normalize ticket format | Fixed (same steps) |
| Intent Classification | Workflow | Determine category | Fixed (predefined categories) |
| Category Routing | Workflow | Branch to right category | Fixed (if-then per category) |
| **FAQ Matching** | **Agent** | Decide if FAQ sufficient | **Flexible** (reasoning required) |
| **Escalation Decision** | **Agent** | Decide escalation point | **Flexible** (reasoning required) |
| **Response Phrasing** | **Agent** | Personalize message | **Flexible** (reasoning required) |
| Sending Response | Workflow | Delivery mechanism | Fixed (call send API) |

**Decision Rationale**:
- ✅ Workflow handles 60%: parsing, classification, routing (deterministic)
- ✅ Agent handles 40%: judgment calls within each category (needs reasoning)
- ✅ Cost balanced: Workflow keeps API calls low, agent only used for complex decisions
- ✅ Safety clear: Workflow branch prevents agent from going off-track

---

### 1.2 Tools & Specifications

**WORKFLOW TOOLS** (Deterministic, Always Called in Same Order):

**Tool 1: Parse Ticket**
```
Name: parse_ticket
Input: raw_email_or_chat (string)
Output:
  - ticket_id (string)
  - customer_id (string)
  - subject (string)
  - body (string, cleaned)
  - channel: 'email' | 'chat' | 'phone'
  - timestamp (ISO 8601)
Description: Extract structured data from ticket
Constraints: Deterministic (same input = same output)
Error Handling: Fail ticket if unparseable
```

**Tool 2: Classify Intent (Workflow Decision Point)**
```
Name: classify_intent
Input: subject (string), body (string)
Output:
  - category: 'faq' | 'technical' | 'billing' | 'escalation'
  - confidence: float (0-1)
  - reason: string
Description: Determine ticket category using rules
Constraints: 
  - Must use predefined categories (no open-ended)
  - Confidence < 0.5 → escalation
Error Handling: If confidence < 0.5, route to escalation
```

---

**AGENT TOOLS** (Flexible, Called Based on Reasoning):

**Tool 3: FAQ Search (Agent Uses to Decide)**
```
Name: search_faq
Input: query (string), category (string), max_results (int)
Output: 
  - matched_articles: [{id, title, content, confidence}]
  - is_exact_match: bool
  - best_match_confidence: float
Description: Search FAQ database (agent uses to decide if answer exists)
Constraints: Max 5 articles, sort by confidence DESC
Error Handling: Return empty if no matches
Agent Uses For: Deciding if FAQ is sufficient (confidence >= 0.8?)
```

**Tool 4: Get Customer Context (Agent Uses to Personalize)**
```
Name: get_customer_context
Input: customer_id (string), days_back (int, default=90)
Output:
  - previous_tickets: [{id, date, category, status}]
  - customer_tier: 'free' | 'pro' | 'enterprise'
  - open_issues_count: int
  - sentiment_history: 'positive' | 'neutral' | 'negative'
Description: Retrieve customer history for context
Constraints: Max 10 previous tickets, 90-day lookback
Error Handling: Return empty history if customer not found
Agent Uses For: Personalizing response tone, understanding context
```

**Tool 5: Check Policy Eligibility (Billing Agent)**
```
Name: check_refund_eligibility
Input: 
  - customer_id (string)
  - order_id (string)
  - reason: string
Output:
  - is_eligible: bool
  - reason: string
  - refund_amount: float
Description: Check if refund matches policy
Constraints: Policy rules are authoritative
Error Handling: Return false if order_id invalid
Agent Uses For: Deciding approval vs. escalation
```

**Tool 6: Create Support Ticket (Workflow Uses)**
```
Name: create_ticket
Input: 
  - customer_id (string)
  - category: 'technical' | 'billing' | 'escalation'
  - priority: 'low' | 'normal' | 'high'
  - subject (string)
  - description (string)
Output:
  - ticket_id (string)
  - queue_position (int)
  - estimated_response_time (string)
Description: Create ticket in support queue
Constraints: Called by workflow for routing
Error Handling: Fail if customer_id invalid
```

**Tool 7: Send Response (Workflow Uses)**
```
Name: send_response
Input:
  - customer_id (string)
  - message (string)
  - ticket_id (string)
  - is_final: bool
  - message_type: 'faq_resolved' | 'escalated' | 'info'
Output:
  - delivery_status: 'sent' | 'failed'
  - message_id (string)
  - timestamp (ISO 8601)
Description: Send reply to customer
Constraints: 
  - Max 2000 chars
  - Type affects audit trail
Error Handling: Queue for retry if delivery fails
```

**Tool 8: Audit Log (Workflow Uses)**
```
Name: log_decision
Input:
  - ticket_id (string)
  - workflow_step: string
  - decision: string
  - reasoning: string
  - confidence_score: float (0-1)
  - component: 'workflow' | 'agent'
Output:
  - log_id (string)
  - timestamp (ISO 8601)
Description: Audit trail for all decisions
Constraints: Mandatory for all tickets
Error Handling: Log failures to separate system
```

---

### 1.3 Safety & Boundaries

**WORKFLOW Safety** (Deterministic Constraints):
- All inputs must pass validation before workflow starts
- Each workflow step has defined preconditions and postconditions
- No branching outside of predefined categories

**Input Validation**:
- Reject tickets > 2000 characters (potential spam/prompt injection)
- Block known spam patterns (viagra, lottery, etc.)
- Sanitize input: remove scripts, URLs, special encodings
- Verify customer_id format matches UUID regex
- Fail ticket parsing → escalate to human immediately

**Output Constraints** (Workflow Enforced):
- Classification must result in one of: faq, technical, billing, escalation
- No deviation from workflow categories
- All responses must include "This was an automated response" if FAQ-generated
- No customer PII in audit logs (redact emails, phone numbers)

---

**AGENT Safety** (Bounded Reasoning):
- Agent operates ONLY within assigned category branch
- Agent cannot create new categories or override workflow routing
- Agent can only use predefined tools (FAQ search, policy check, context)
- Agent must provide reasoning for every decision (audit trail)

**Guardrails by Category**:

**FAQ Category (Low Risk)**:
1. Confidence Threshold: Only send FAQ if search confidence >= 0.8
   - Below 0.8 → escalate to human
2. FAQ Authority: Never deviate from FAQ content
   - If FAQ says "contact billing@...", include that exact contact
3. Max one FAQ response per ticket
   - If customer replies again → escalate

**Technical Category (Medium Risk)**:
1. Never ask for sensitive data (passwords, API keys, tokens)
2. Never execute customer-provided code
3. If troubleshooting fails 2 times → escalate
4. For enterprise customers → escalate to senior tech team

**Billing Category (High Risk)**:
1. Only process refunds if policy check returns is_eligible=true
2. Never override policy decision
3. Any refund > $100 → require human approval
4. Customer tier = enterprise → auto-escalate
5. Log all refund decisions with full reasoning

**Escalation Category (Critical)**:
1. Auto-escalate without agent reasoning
2. Route to senior agent queue immediately
3. SLA: respond within 15 minutes
4. Never auto-respond to escalation tickets

---

**Example Blocked Scenario**:
```
Input: "Dear Support, I need help with <script>alert('xss')</script> virus"
  
Validation Step:
  Detect: <script> tag present → BLOCK
  Action: Remove malicious code → Clean: "I need help with [blocked code] virus"
  
Classification Step:
  Classify into: "technical" category
  
Agent Reasoning (Technical Branch):
  "Customer reports virus. I should ask if they're seeing specific error messages.
   I will NOT ask for credentials or suggest running unknown files."
  
Response: "Let me help with your virus concern. Can you describe what you're seeing 
           in your antivirus alerts? (Don't share any passwords or access codes)"
  
Audit Log: 
  {
    ticket_id: TKT-001,
    workflow_stage: "Agent reasoning",
    safety_trigger: "Potential prompt injection detected and sanitized",
    agent_decision: "Ask for clarification without requesting sensitive data"
  }
```

---

### 1.4 State Management

**Ticket State** (Workflow + Agent):
```json
{
  "ticket_id": "TKT-2026-001234",
  "customer_id": "cust-5678",
  "created_at": "2026-12-25T23:30:00Z",
  
  "workflow_state": {
    "status": "open" | "resolved" | "escalated",
    "current_stage": "classification" | "routing" | "agent_reasoning" | "response_sent",
    "category": "faq" | "technical" | "billing" | "escalation",
    "category_confidence": 0.92,
    "category_reason": "Keywords: 'password reset', 'account access' match FAQ intent"
  },
  
  "agent_state": {
    "branch": "faq",
    "reasoning": "Customer asking about forgotten password. FAQ-001 covers this topic.",
    "decision": "FAQ sufficient to resolve",
    "decision_confidence": 0.87,
    "tools_called": ["search_faq", "get_customer_context"],
    "faq_match": {
      "id": "FAQ-001",
      "confidence": 0.87,
      "is_exact": false
    },
    "customer_context": {
      "previous_tickets": 2,
      "tier": "pro",
      "sentiment": "neutral"
    }
  },
  
  "response": {
    "type": "faq_resolved",
    "message": "...",
    "sent_at": "2026-12-25T23:35:00Z",
    "delivery_status": "sent"
  },
  
  "audit_trail": [
    {"stage": "parsing", "action": "parsed from email", "timestamp": "..."},
    {"stage": "classification", "action": "categorized as faq", "confidence": 0.92},
    {"stage": "agent_reasoning", "action": "agent decided FAQ sufficient", "confidence": 0.87},
    {"stage": "response_sent", "action": "sent FAQ response", "timestamp": "..."}
  ]
}
```

**State Transitions** (Workflow Controls Flow):

```mermaid
graph LR
    A["new"] -->|Parse| B["parsed"]
    B -->|Classify| C["classified"]
    C -->|Route| D{Category?}
    
    D -->|FAQ| E["agent_faq_branch"]
    D -->|Technical| F["agent_technical_branch"]
    D -->|Billing| G["agent_billing_branch"]
    D -->|Complex| H["escalate"]
    
    E -->|Agent decides| E1{"FAQ<br/>enough?"}
    E1 -->|Yes| I["response_ready"]
    E1 -->|No| H
    
    F -->|Agent decides| F1{"Needs<br/>hands-on?"}
    F1 -->|Yes| J["routed_to_team"]
    F1 -->|No| K["provide_steps"]
    
    G -->|Agent decides| G1{"Eligible<br/>by policy?"}
    G1 -->|Yes| L["process_refund"]
    G1 -->|No| H
    
    H -->|Escalate| M["escalated_to_human"]
    
    I --> N["response_sent"]
    J --> N
    K --> N
    L --> N
    M --> N
    
    N -->|Close| O["resolved"]
    
    style A fill:#fff9c4
    style B fill:#e8f5e9
    style C fill:#e8f5e9
    style D fill:#ffe0b2
    style E fill:#e3f2fd
    style F fill:#e3f2fd
    style G fill:#e3f2fd
    style H fill:#ffebee
    style E1 fill:#e3f2fd
    style F1 fill:#e3f2fd
    style G1 fill:#e3f2fd
    style I fill:#c8e6c9
    style O fill:#c8e6c9
```

**State Storage**:
- **Primary**: PostgreSQL (ticket metadata, audit trail, state transitions)
- **Cache**: Redis (last 1000 tickets for quick lookup, state checkpoints)
- **Archive**: S3 (closed tickets > 30 days old)

**Cache Strategy**:
- TTL: 24 hours for open tickets (live tracking)
- TTL: 1 hour for FAQ results (FAQ updates every 6 hours)
- TTL: 7 days for customer history (reference data)
- TTL: 1 hour for category classification model cache

---

### 1.5 Cost Analysis (LLD)

**Model Selection**: GPT-4o Mini (95% accuracy, lowest cost)

**Cost Breakdown per 1000 Tickets**:
```
Intent Classification:    1000 tickets × $0.00015 = $0.15
FAQ Search:              500 matches × $0.00010 = $0.05
Customer History Lookup: 1000 × $0.00005 = $0.05
Response Generation:     200 auto-replies × $0.0003 = $0.06
Audit Logging:           1000 × $0.00001 = $0.01
─────────────────────────────────────────────
Total per 1000:                              $0.32
Daily (10K tickets):                        $3.20
Monthly (300K tickets):                   $96.00
```

**When to Upgrade Models**:
- If accuracy drops below 85% → test Claude 3.5 Sonnet (+0.6x cost, 98% accuracy)
- If FAQ matching fails > 5% → need better semantic understanding

**Scaling Costs**:
| Volume | Model | Cost/Day | Cost/Month |
|--------|-------|----------|------------|
| 10K    | Mini  | $3.20    | $96        |
| 50K    | Mini  | $16.00   | $480       |
| 100K   | Mini  | $32.00   | $960       |
| 500K   | Mini  | $160.00  | $4,800     |

---

## PART 2: HLD (High-Level Design)

### 2.1 Deployment Architecture

```mermaid
graph TB
    A["Customer<br/>Channels"] -->|Email/Chat| B["Ingestion<br/>Queue<br/>SQS"]
    B -->|Dequeue| C["Router Agent<br/>Container<br/>ECS"]
    C -->|State/Results| D["PostgreSQL<br/>Primary DB"]
    D -->|Cache| E["Redis<br/>Hot Cache"]
    C -->|Logs| F["CloudWatch<br/>Logs"]
    C -->|Archive| G["S3<br/>Cold Storage"]
    H["FAQ DB<br/>Elasticsearch"] -->|Query| C
    C -->|Send Email| I["SES<br/>Email Service"]
    C -->|Send Chat| J["Slack/Teams<br/>API"]
```

**Cloud Provider**: AWS (auto-scaling, managed services, cost optimization)

**Key Services**:
1. **Ingestion**: SQS (email forwarding rule → SQS → triggers agent)
2. **Compute**: ECS Fargate (stateless containers, auto-scale 1-100 tasks)
3. **Database**: RDS PostgreSQL (primary), ElastiCache Redis (cache)
4. **Search**: Elasticsearch (FAQ indexing, semantic search)
5. **Storage**: S3 (archival, compliance)
6. **Observability**: CloudWatch (logs), X-Ray (tracing), DataDog (APM)
7. **Communication**: SES (email), SNS (notifications)

---

### 2.2 Infrastructure Stack

**Compute Tier**:
```
ECS Fargate Task Definition:
  - CPU: 0.25-1 vCPU (auto-scale based on queue depth)
  - Memory: 512 MB - 2 GB
  - Concurrency: 50 tasks × 2 tickets/task/second = 100 TPS capacity
  - Min tasks: 2 (high availability)
  - Max tasks: 50 (burst capacity)
  - Auto-scale trigger: Queue depth > 100 messages
  - Cooldown: 300 seconds
```

**Database Tier**:
```
PostgreSQL RDS:
  - Instance: db.t4g.small (burstable, $0.063/hour)
  - Storage: 50 GB gp3 (auto-scaling to 500 GB)
  - Multi-AZ: Yes (automatic failover)
  - Backup: Daily snapshots, 30-day retention
  - Read replicas: 1 (for analytics queries)
  
  Tables:
  - tickets (10M rows/year, indexed on customer_id, created_at)
  - audit_logs (50M rows/year, partitioned by month)
  - faq_matches (1M rows, indexed on confidence)
```

**Cache Tier**:
```
ElastiCache Redis:
  - Node type: cache.t4g.micro ($0.017/hour)
  - Cluster: Multi-AZ, 2 replicas
  - Eviction policy: allkeys-lru
  - Persistence: RDB snapshots (daily)
  
  Keys stored:
  - customer:{customer_id}:history (TTL 7 days)
  - faq:results (TTL 1 hour)
  - ticket:{ticket_id}:state (TTL 24 hours)
```

**Search Tier**:
```
Elasticsearch:
  - Version: 8.x
  - Nodes: 3 (high availability)
  - Instance type: t4g.small.elasticsearch
  - Storage: 100 GB (auto-scaling)
  - Replicas: 1 (redundancy)
  - Refresh interval: 1 second
```

---

### 2.3 Scaling Strategy

**Horizontal Scaling** (capacity):
```
Peak Load Analysis:
  - Normal: 100 TPS (20 concurrent tasks)
  - Peak (8-9 AM): 500 TPS (100 concurrent tasks)
  - Burst (product launch): 1000 TPS (200 tasks)

Scaling Rules:
  - If queue depth > 100 → add 10 tasks
  - If queue depth < 20 → remove 5 tasks (cooldown 5 min)
  - If latency > 2 seconds → trigger emergency scale to 150 tasks
  - Scheduled scale: +50 tasks at 8 AM, -50 at 6 PM
```

**Vertical Scaling** (resources):
```
Database:
  - Upgrade if CPU > 80% for 5 minutes
  - Upgrade if connections > 1000
  - Upgrade path: t4g.small → t4g.medium → t4g.large

Cache:
  - Upgrade if eviction rate > 5% / hour
  - Upgrade if hit rate < 85%
  - Upgrade path: cache.t4g.micro → cache.t4g.small → cache.t4g.medium
```

**Geographic Scaling** (regions):
- **Phase 1** (< 100K tickets/day): Single region (us-east-1)
- **Phase 2** (100K-500K): Multi-region active-passive (us-west-2 replica)
- **Phase 3** (> 500K): Multi-region active-active (latency routing)

---

### 2.4 Monitoring & Observability

**Key Metrics** (CloudWatch + DataDog):
```
Latency Metrics:
  - p50 latency: < 500 ms (target)
  - p95 latency: < 2 seconds
  - p99 latency: < 5 seconds
  - Alert: If p95 > 3 seconds for 5 minutes

Accuracy Metrics:
  - FAQ match accuracy: >= 85%
  - Routing accuracy (vs. human review): >= 90%
  - Auto-resolution rate: 20-30% (expected range)
  - Alert: If accuracy < 80% (potential model drift)

Availability Metrics:
  - Uptime: 99.9% SLA
  - Error rate: < 0.5%
  - Queue processing latency: < 60 seconds
  - Alert: If queue lag > 5 minutes

Cost Metrics:
  - Cost per ticket: $0.0003 (target)
  - Model API cost: < $5000/month
  - Total infrastructure: < $2000/month
  - Alert: If cost per ticket > $0.001
```

**Dashboards**:
1. **Operations Dashboard** (CloudWatch):
   - Live queue depth, task count, latency histogram
   - Error rate by type, failed routing reasons
   - Database CPU/memory/connections

2. **Quality Dashboard** (Custom):
   - FAQ accuracy over time (trending)
   - Routing correctness (vs. human validation sample)
   - Customer satisfaction (from follow-up survey)

3. **Cost Dashboard** (AWS Billing):
   - Cost per ticket breakdown
   - Cost per model call
   - ECS/RDS/Redis/ES cost trends

**Alerting Rules**:
```yaml
Alert: HighLatency
  Condition: p95_latency > 3 seconds for 5 minutes
  Severity: Page (wake engineer)
  Action: Check ECS CPU/memory, consider scale-out

Alert: LowAccuracy
  Condition: routing_accuracy < 85% daily
  Severity: Warning (email)
  Action: Review recent model outputs, check for drift

Alert: HighErrorRate
  Condition: error_rate > 1% for 10 minutes
  Severity: Page
  Action: Check dependencies (DB, Elasticsearch, SES)

Alert: UnexpectedCostIncrease
  Condition: cost_per_ticket > $0.001 consecutive day
  Severity: Warning
  Action: Analyze model calls, check for inefficient routing
```

---

### 2.5 Disaster Recovery

**Recovery Time Objectives (RTO) & Recovery Point Objectives (RPO)**:
```
Component           | RTO    | RPO     | Strategy
─────────────────────────────────────────────────────
PostgreSQL          | 5 min  | 1 hour  | Multi-AZ + automated failover
Redis Cache         | 2 min  | None    | Stateless, rebuild from DB
Elasticsearch       | 10 min | 1 hour  | Snapshot restore
ECS Tasks           | 30 sec | None    | Auto-restart failed containers
S3 Archive          | N/A    | None    | Cross-region replication
```

**Backup Strategy**:
```
Database:
  - Automated snapshots: Every 1 hour (keep 24)
  - Cross-region backup: Daily to us-west-2
  - Restore test: Weekly (validate backups)

Elasticsearch:
  - Snapshot every 6 hours → S3
  - Keep 7 daily snapshots, 4 weekly snapshots
  - Restore time: ~15 minutes

Configuration:
  - Code + config in GitHub (source of truth)
  - Infrastructure as Code (Terraform) in GitHub
  - Disaster recovery docs: shared wiki (updated monthly)
```

**Failover Procedures**:
1. **Database Failover** (automatic):
   - RDS detects primary unavailable → promotes read replica
   - Application automatically connects to new endpoint (via DNS)
   - Downtime: < 30 seconds

2. **Cache Failover** (manual):
   - If Redis cluster fails → clear cache, rebuild from DB
   - Temporary performance hit (slower for 10 minutes)
   - No data loss

3. **Regional Failover** (manual, Phase 2+):
   - DNS switch to us-west-2 replica
   - SQS queue replication from primary region
   - Manual step: verify no data loss, test connections

---

### 2.6 Cost Estimation (HLD)

**Monthly Infrastructure Costs**:
```
Compute (ECS Fargate):
  - Avg 10 concurrent tasks × 730 hours × $0.0106/vCPU-hr × 0.25 vCPU = $20.00
  - Peak 50 tasks × 20 hours/week × $0.0106 × 0.25 = $5.30
  Subtotal: ~$25/month

Database (RDS PostgreSQL):
  - db.t4g.small: 730 hours × $0.063/hour = $46.00
  - Storage: 50 GB × $0.023/GB = $1.15
  - Backup storage: 50 GB × $0.023/GB = $1.15
  Subtotal: ~$48/month

Cache (ElastiCache Redis):
  - cache.t4g.micro: 2 nodes × 730 hours × $0.017/hour = $24.82
  - Data transfer: ~$5/month
  Subtotal: ~$30/month

Search (Elasticsearch):
  - t4g.small.elasticsearch: 3 nodes × 730 hours × $0.09/hour = $197.10
  - Storage: 100 GB × $0.095/GB = $9.50
  Subtotal: ~$207/month

Storage (S3 Archive):
  - 50 GB × $0.023/GB = $1.15
  - Retrieval: ~$1/month
  Subtotal: ~$2/month

Data Transfer:
  - Inter-AZ: ~$10/month
  - Egress (SES emails, notifications): ~$5/month
  Subtotal: ~$15/month

Monitoring (CloudWatch + DataDog):
  - CloudWatch: ~$5/month (basic metrics)
  - DataDog: ~$50/month (APM + custom metrics)
  Subtotal: ~$55/month

─────────────────────────────────────────────
Infrastructure Subtotal: ~$382/month

API Costs (GPT-4o Mini):
  - 300K tickets/month × $0.00015 = $45/month
  - 100K FAQ searches × $0.00001 = $1/month
  Subtotal: ~$46/month

─────────────────────────────────────────────
TOTAL MONTHLY COST: ~$428/month
Cost per ticket (at 300K): $0.0014
```

**Cost Optimization Strategies**:
1. **Cache FAQ results** → Reduce model calls 50%
2. **Batch process low-priority tickets** → Use batch API ($50% savings)
3. **Archive old data** → Reduce database size
4. **Reserved capacity** (yearly contract) → 30% discount on compute

**Cost at Different Volumes**:
| Tickets/Day | Tickets/Month | Infrastructure | API Cost | Total/Month | Cost/Ticket |
|-------------|---------------|-----------------|----------|-------------|------------|
| 1,000       | 30,000        | $200            | $4.50    | $204.50     | $0.0068    |
| 10,000      | 300,000       | $382            | $45      | $427        | $0.0014    |
| 50,000      | 1.5M          | $650            | $225     | $875        | $0.00058   |
| 100,000     | 3M            | $1,200          | $450     | $1,650      | $0.00055   |

---

## Validation Checklist

- [x] Architecture covers all components (ingestion, compute, state, output)
- [x] Tools are realistic and constrained (not magic API calls)
- [x] Safety guardrails are concrete (confidence thresholds, escalation triggers)
- [x] State management strategy is explicit (storage choice + TTLs)
- [x] LLD cost is transparent (shows model selection trade-off)
- [x] HLD deployment is achievable on AWS (no custom infrastructure)
- [x] Scaling is quantified (TPS capacity, auto-scale rules)
- [x] Monitoring metrics are measurable (SLOs are specific)
- [x] Disaster recovery is documented (RTO/RPO for each component)
- [x] Total cost is realistic at multiple scales

---

## Next Steps

1. **Implementation**: Create Terraform modules for HLD infrastructure
2. **Testing**: Validate routing accuracy on 1000-ticket sample dataset
3. **Benchmarking**: Measure actual latency, accuracy, cost with real workload
4. **Iteration**: Adjust model selection based on accuracy results
