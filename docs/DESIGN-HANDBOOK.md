# The Agent Design Handbook

**Your winning approach guide for designing production-ready AI agent systems.**

This handbook covers everything you need to know beyond the 10 interview questions: scaling, multi-region deployment, cost optimization, monitoring, and operational excellence.

---

## 🎯 Part 1: Winning Approach Framework

The **8-Phase Interview Framework** gets you hired. This section gets you deployed.

### Phase 0: Pre-Design (Ask These Questions First)

Before you start designing anything, understand the **business context**:

#### Business Requirements
```
1. What problem does this solve?
   → Cost savings? Time savings? New capability?
   → Example: "Support team handles 1000 tickets/day, 40 mins average"

2. What's the business metric?
   → Resolution time? Customer satisfaction? Cost per interaction?
   → Example: "Target: reduce to 10 mins, 90% first-contact resolution"

3. What's the success threshold?
   → When do we consider this "working"?
   → Example: "4.5+ stars, < $0.50 per interaction cost"

4. What's acceptable failure rate?
   → For some domains, 0% is non-negotiable
   → For others, 5% with human review is OK
   → Example: "< 1% policy violations, escalate high-risk"

5. Who pays for failures?
   → User experience? Customer? Company?
   → This determines how much to invest in safety
   → Example: "Wrong refund = company pays, so guardrails are critical"
```

#### Technical Requirements
```
6. Scale: QPS and concurrency
   → What's peak load?
   → Example: "100 QPS peak, 500 concurrent users"

7. Latency budget
   → Real-time (< 1s)? Background (< 1 min)? Async (< 1 hour)?
   → Example: "Chat must respond in < 2 seconds"

8. Data sources and APIs
   → What systems exist?
   → How fresh must data be?
   → Example: "Order DB (real-time), inventory (hourly), payment API (3rd party)"

9. Compliance and governance
   → Regulated industry? Data residency? Audit requirements?
   → Example: "Financial data must stay in-region, complete audit trail"

10. Cost budget
    → How much can we spend per interaction?
    → Example: "< $0.50 per customer interaction (tokens, infrastructure)"
```

---

## 🏗️ Part 2: Architecture for Scale

### Single Region (Starting Point)

For < 100 QPS, single-region deployment:

```
┌─────────────────────────────────────────────────┐
│                 CLIENT (Web/Mobile)             │
└──────────────────┬──────────────────────────────┘
                   │
┌──────────────────▼──────────────────────────────┐
│          Azure API Management                   │
│  • Rate limiting (per user, per API key)       │
│  • Authentication (Azure AD)                    │
│  • Request logging                              │
└──────────────────┬──────────────────────────────┘
                   │
┌──────────────────▼──────────────────────────────┐
│      Agent Service (Container)                  │
│  • Runs the MAF agent                          │
│  • Stateless (easy to scale)                   │
│  • Runs in Azure Container Instances           │
└──────────────────┬──────────────────────────────┘
                   │
        ┌──────────┴──────────┐
        ↓                     ↓
   ┌─────────────┐    ┌──────────────────┐
   │ Session DB  │    │ Tools/APIs       │
   │ (Cosmos DB) │    │ • Order API      │
   │ Per-user    │    │ • Policy svc     │
   │ state       │    │ • Payment API    │
   └─────────────┘    └──────────────────┘
        │
        ↓
   ┌──────────────────────┐
   │  Monitoring          │
   │ • Application        │
   │   Insights           │
   │ • Alerts             │
   │ • Dashboards         │
   └──────────────────────┘
```

**Single-Region Characteristics**:
- ✅ Simple to deploy and manage
- ✅ Low latency for one region
- ✅ Easier compliance (data stays local)
- ❌ No disaster recovery
- ❌ Single point of failure
- ❌ Can't serve multiple regions well

---

### Multi-Region Deployment (Production Scale)

For > 1000 QPS or multi-region requirements:

```
┌──────────────────────────────────────────────────────────┐
│                 Global Load Balancer (Azure Front Door)  │
│  • Route based on geography (US, EU, APAC)              │
│  • Health checks (failover in seconds)                  │
│  • DDoS protection                                       │
└──────────┬────────────────────┬────────────────────┬─────┘
           │                    │                    │
      ┌────▼─────┐         ┌───▼────┐         ┌───▼────┐
      │  US East │         │ EU     │         │ APAC   │
      │ Region   │         │ Region │         │ Region │
      └────┬─────┘         └───┬────┘         └───┬────┘
           │                    │                    │
      ┌────▼─────────┬──────┬───▼────────┬──────┬───▼────────┐
      │ Container App│ APIs │ Container  │ APIs │ Container  │
      │ (Auto-scale) │      │ App        │      │ App        │
      │ 10-100 inst  │      │            │      │            │
      └────┬─────────┴──┬───┴────────────┴──┬───┴────────────┘
           │            │                   │
      ┌────▼──┐    ┌────▼────┐         ┌───▼────┐
      │Cosmos │    │CosmosDB  │         │CosmosDB│
      │DB     │    │(Multi-   │         │(Multi- │
      │(Local)│    │region)   │         │region) │
      └───────┘    └──────────┘         └────────┘
           │            │                   │
           └────────────┼───────────────────┘
                        │
           ┌────────────▼────────────┐
           │  Central Monitoring     │
           │ • Application Insights  │
           │   (global workspace)    │
           │ • Alerts & Dashboards   │
           │ • Cost tracking         │
           └─────────────────────────┘
```

**Multi-Region Characteristics**:
- ✅ Serves multiple regions with low latency
- ✅ Automatic failover (seconds)
- ✅ Scales to millions of QPS
- ✅ Disaster recovery built-in
- ✅ Can handle regional outages
- ❌ More complex deployment
- ❌ Data consistency challenges
- ❌ Higher cost (3x for 3 regions)

---

## 📊 Part 3: Scaling Strategy

### Vertical Scaling (Easier, Limited)

Add more power to each instance:

```
Single Container Instance:
- 1 vCPU, 2GB RAM → handles ~50 QPS
- 4 vCPU, 16GB RAM → handles ~200 QPS

Cost: ~$1-10/hour per instance

Limits:
- Maximum instance size: 64 vCPU, 432GB (Azure limits)
- Diminishing returns above 16 vCPU for LLM workloads
- Takes time to restart (minutes)
```

**When to use**:
- ✓ < 500 QPS (better latency)
- ✓ Bursty traffic (can absorb spikes)
- ✓ Budget constraints (fewer instances to manage)

---

### Horizontal Scaling (Harder, Unlimited)

Add more instances:

```
Autoscaling Rules:
┌─────────────────────────────────────────┐
│ When CPU > 70% for 2 minutes            │
│ → Add 2 instances (minimum 2 min gap)   │
│                                          │
│ When CPU < 30% for 5 minutes            │
│ → Remove 1 instance (keep minimum: 2)   │
│                                          │
│ Maximum: 50 instances per region        │
│ Cost: scales linearly                   │
└─────────────────────────────────────────┘

Load Balancer Distribution:
- Round-robin across all instances
- Health checks every 10 seconds
- Remove failing instance, add replacement

Example Scaling:
1 QPS    → 1 instance ($100/month)
100 QPS  → 2 instances ($200/month)
500 QPS  → 10 instances ($1,000/month)
1000 QPS → 20 instances ($2,000/month)
```

**When to use**:
- ✓ > 500 QPS (need multiple instances)
- ✓ Predictable traffic (easy to auto-scale)
- ✓ Stateless design (agents must be stateless!)

---

### Hybrid Scaling (Best)

Combine both:

```
Traffic Level      Strategy           Cost/Month   Latency
─────────────────────────────────────────────────────────────
< 100 QPS         1x large instance   $1,000       < 100ms
100-500 QPS       2-3 large instances $2-3,000     < 150ms
500-2000 QPS      5-10 medium+        $5-10,000    < 200ms
                  auto-scale
2000+ QPS         20+, multi-region   $20,000+     < 300ms
```

---

## 🌍 Part 4: Multi-Region Data Consistency

### Challenge: Session State

Agent conversations span turns. Where do you store state?

**Option 1: Local (Single Region)**
```
Agent Container 1
  ↓
  User State (Session 123)
    messages[]
    tools_called[]
    memory{}
  ↓
Container Restart → Data lost ❌
```

**Option 2: Cosmos DB (Recommended)**
```
Container 1          Container 2
  │                    │
  └─→ Cosmos DB ←──────┘
      (Multi-region)
      • Session 123 replicated to US, EU, APAC
      • Automatic failover (seconds)
      • Strong consistency within region
      • Eventual consistency across regions
```

**Cosmos DB Configuration**:
```python
# Multi-region setup
cosmos_config = {
    "database": "agent_sessions",
    "container": "conversations",
    
    # Regions to replicate to
    "regions": ["US-East", "Europe-West", "Asia-Southeast"],
    
    # Consistency: Strong within region, Eventual cross-region
    "consistency": "Session",  # Read your own writes
    
    # Throughput: 10,000 RUs (100,000 reads/sec)
    "throughput": 10000,
    
    # TTL: Auto-delete old sessions after 90 days
    "ttl_days": 90,
    
    # Partitioning: By user_id (even distribution)
    "partition_key": "/user_id"
}
```

---

### Challenge: Tool Calls and External APIs

Tools call external systems (Order API, Payment API). These aren't replicated.

```
Multi-Region Scenario:
┌──────────────┐        ┌──────────────┐
│ US Region    │        │ EU Region    │
│ (Primary)    │        │ (Replica)    │
└──────┬───────┘        └──────┬───────┘
       │                       │
       └───────────┬───────────┘
                   │
            ┌──────▼─────────┐
            │ Order API      │
            │ (US-based)     │
            └────────────────┘
            
Latency from EU: 150ms → p99 = 500ms (bad)
Solution: Replicate Order API to EU or use caching
```

**Solution Pattern**:

```python
class ToolRouter:
    async def call_tool(self, tool_name, params, user_region):
        """Route tool call to nearest region."""
        
        # Get regional tool endpoint
        tool_endpoint = self.get_regional_endpoint(tool_name, user_region)
        
        # With caching for common queries
        cache_key = f"{tool_name}:{hash(params)}"
        cached = await self.cache.get(cache_key)
        
        if cached:
            return cached  # 1ms instead of 200ms
        
        # Call tool with retry + circuit breaker
        try:
            result = await self._call_with_retry(
                tool_endpoint,
                params,
                timeout=5,  # Hard limit
                retries=3
            )
        except TimeoutError:
            # Degrade gracefully
            return self.fallback_response(tool_name)
        
        # Cache result (1 hour for reads, 1 min for writes)
        ttl = 3600 if params.get("read_only") else 60
        await self.cache.set(cache_key, result, ttl)
        
        return result
```

---

## 💰 Part 5: Cost Optimization

### Cost Breakdown (1000 QPS, 60% utilization)

```
Infrastructure Costs:
├─ Container App: 20 instances × $200/month = $4,000
├─ Cosmos DB (10K RU): $1,500/month
├─ Azure AD (included): $0
├─ Application Insights: $3-5/GB ingested
│  (20GB/month of logs) = $60-100/month
├─ Storage (logs, backups): ~$500/month
└─ Total: ~$6,000-7,000/month

API/Model Costs:
├─ LLM API (GPT-4): $0.03/1K input tokens
│  (1000 QPS × 1000 tokens × 86400 sec/day × 30 days)
│  = 2.5 trillion tokens = $75,000/month ⚠️
├─ Azure AI Content Safety: $1-2 per 1000 calls = $3,000/month
├─ Azure Cognitive Services: $500-1000/month
└─ Total: ~$80,000+/month

Operational Costs:
├─ Support team (on-call): $20k/month
├─ Tools (monitoring, CI/CD): $5k/month
└─ Total: ~$25k/month

**TOTAL: ~$110,000-120,000/month**
```

---

### Cost Optimization Techniques

#### 1. Use Smaller Models

```python
model_comparison = {
    "GPT-4o": {
        "cost": "$0.015 per 1K tokens",
        "quality": "Best",
        "latency": "5-10s",
        "use_case": "Complex reasoning, final answers",
        "cost_per_1000_calls": "$15,000"
    },
    "GPT-4o mini": {
        "cost": "$0.00015 per 1K tokens",
        "quality": "Good",
        "latency": "2-5s",
        "use_case": "Routing, classification, simple tasks",
        "cost_per_1000_calls": "$150"  # 100x cheaper!
    },
    "GPT-3.5": {
        "cost": "$0.0005 per 1K tokens",
        "quality": "Fair",
        "latency": "1-3s",
        "use_case": "Template generation, summaries",
        "cost_per_1000_calls": "$500"
    }
}

# Smart routing
class CostAwareRouter:
    async def route_to_model(self, task_type, complexity):
        """Use cheapest model that works."""
        
        if task_type == "classify_intent":
            return "gpt-4o-mini"  # $150 per 1000
        
        elif task_type == "generate_response":
            if complexity > 0.7:
                return "gpt-4o"  # $15,000 per 1000
            else:
                return "gpt-4o-mini"  # $150 per 1000
        
        elif task_type == "summarize":
            return "gpt-3.5"  # $500 per 1000
```

**Result**: 60-80% cost reduction

---

#### 2. Caching & Retrieval

```python
# Exact matches (cache hit)
"Can I return an order?" → Cache hit → 1ms, $0.00001
(Don't call LLM at all)

# Semantic similarity (retrieval)
"Can I get my money back?" → Similar to cached question
→ Retrieve cached answer, run summarizer → 50ms, $0.00005

# Novel questions (LLM)
"What if I ordered in 2019 but want to return in 2024?" 
→ No cache match → Full LLM → 5s, $0.001
```

**Implementation**:

```python
class SmartCache:
    async def get_or_compute(self, question: str):
        # 1. Exact match
        cached = await self.cache.get(question)
        if cached:
            return cached  # Cache hit
        
        # 2. Semantic similarity
        embedding = await self.embed(question)
        similar = await self.vector_db.find_similar(embedding)
        
        if similar and similar.score > 0.95:
            # High similarity, use cached answer
            return similar.cached_answer
        
        # 3. Novel question - call LLM
        result = await self.llm.query(question)
        await self.cache.set(question, result, ttl=86400)
        return result
```

**Result**: 70-90% cache hit rate = 7-9x cost reduction

---

#### 3. Batch Processing

```python
Instead of:
  100 questions, 100 LLM calls = $100

Do:
  100 questions in 1 batch call = $20

Example:
classify_batch(
    ["What's my refund status?", "Can I return this?", "..."],
    model="gpt-4o-mini",
    prompt="Classify each intent..."
)
# Returns 100 classifications in 1 API call
```

**Result**: 5-10x cost reduction on certain operations

---

#### 4. Right-Sizing Infrastructure

```
Wrong:
├─ 50 large instances always running
├─ Cost: $50,000/month
└─ Used: 20% (massive waste)

Right:
├─ Min: 2 instances (baseline)
├─ Auto-scale to 50 at peak
├─ Average cost: $10,000/month
└─ Used: 90% (efficient)

Savings: 80% reduction just from auto-scaling!
```

---

### Total Cost Optimization Example

```
Baseline (no optimization):
├─ Infrastructure: $7,000/month
├─ LLM costs: $80,000/month
├─ Operations: $25,000/month
└─ TOTAL: $112,000/month

After Optimization:
├─ Use mini models (60% reduction): $32,000/month
├─ Add caching (70% hit rate): $9,600/month
├─ Right-size infrastructure (80%): $1,400/month
├─ Operations: $25,000/month
└─ TOTAL: $68,000/month

**40% cost savings = $44,000/month savings!**
```

---

## 🚨 Part 6: Disaster Recovery

### Failure Scenarios & Recovery Times

| Scenario | Cause | Detection | Recovery | RTO |
|----------|-------|-----------|----------|-----|
| **Instance Crash** | Bug, OOM | Health check (10s) | Restart (30s) | 1 min |
| **Regional Outage** | Azure datacenter down | Front Door (seconds) | Route to backup region | 1-5 min |
| **Database Failure** | Cosmos DB error | Connection pooling | Failover to replica | 2-5 min |
| **API Throttling** | External API rate limit | Circuit breaker | Queue & retry | 1-30 min |
| **Data Corruption** | Bug or hack | Monitoring alert | Restore from backup | 10-30 min |

---

### Recovery Architecture

```
Normal Operation:
┌─────────────┐    ┌────────────┐    ┌─────────────┐
│ US Region   │───→│ Cosmos DB  │←───│ Backup (EU) │
│ (Primary)   │    │ (Multi-RW) │    │ Standby     │
└─────────────┘    └────────────┘    └─────────────┘

Regional Outage (US down):
┌─────────────┐                       ┌─────────────┐
│ US Region   │ ✗ DOWN               │ Backup (EU) │
│ (Primary)   │                       │ → PRIMARY   │
└─────────────┘                       └─────────────┘
                   ↓ Failover (5 sec)
                   
Front Door redirects:
- US users → Closest healthy region (EU)
- Sessions already in Cosmos DB (accessible)
- APIs call regional endpoints (may have latency)

Result: Users stay connected, possible slowdown
```

---

### Backup Strategy

```python
# Daily backup (automated)
backup_schedule = {
    "frequency": "Daily at 2 AM UTC",
    "retention": "30 days",
    "storage": "Geo-redundant (3 copies)",
    "recovery_time": "5-10 minutes to restore",
    
    # Test recovery monthly
    "dr_test": "1st Sunday of month",
    "dry_run": "Restore to test database, verify",
}

# Point-in-time recovery
class BackupManager:
    async def restore_to_time(self, timestamp: datetime):
        """Restore database to any point in past 30 days."""
        # Cosmos DB supports PITR automatically
        # No manual backup needed
        pass
```

---

## 📈 Part 7: Monitoring & Observability

### Key Metrics (The "Big 4")

```python
metrics = {
    "Latency": {
        "metric": "agent_execution_duration_ms",
        "p50": "< 500ms",
        "p95": "< 2000ms",
        "p99": "< 5000ms",
        "alert": "> 3000ms for 2 minutes"
    },
    
    "Error Rate": {
        "metric": "agent_execution_success",
        "threshold": "< 1%",  # 99% success
        "alert": "> 2% for 5 minutes",
        "breakdown": {
            "policy_violations": "Should be ~0",
            "timeout": "< 0.1%",
            "tool_failures": "< 0.5%",
            "other": "< 0.4%"
        }
    },
    
    "Safety": {
        "metric": "safety_violations",
        "threshold": "Zero expected",
        "breakdowns": {
            "jailbreak_attempts": "Block all",
            "policy_violations": "Escalate all",
            "pii_leakage": "Alert immediately",
            "hallucinations": "Track & monitor"
        }
    },
    
    "Cost": {
        "metric": "total_cost_per_interaction",
        "target": "< $0.50",
        "breakdown": {
            "infrastructure": "< $0.10",
            "llm_tokens": "< $0.30",
            "tools_calls": "< $0.10"
        }
    }
}
```

---

### Dashboard Setup

```
Real-time Dashboard:
┌─────────────────────────────────────────────┐
│ Agent Performance (Last 1 Hour)             │
├─────────────────────────────────────────────┤
│                                              │
│ Latency Distribution          Error Rate    │
│ [Graph: p50/p95/p99]         [Graph: ✓ 99%] │
│ P50: 450ms                   Trend: ↓ 2%  │
│ P95: 1500ms                                │
│ P99: 3200ms                                │
│                                              │
│ Safety Violations            Cost           │
│ [Graph: 0 today]            [Graph: $425K] │
│ Jailbreaks: 0                Budget: $500K │
│ Policy: 0                    Status: 85%    │
│ PII Leaks: 0                                │
│                                              │
└─────────────────────────────────────────────┘

Operational Dashboard:
├─ Instance health (CPU, memory, disk)
├─ Database throughput (RUs, latency)
├─ API endpoint status
├─ Regional failover status
└─ Cost trends (hourly, daily, weekly)

Alert Channels:
├─ Critical (pager) → Slack + SMS
├─ High (urgent) → Slack + email
├─ Medium (warning) → Slack only
└─ Low (info) → Logging only
```

---

## ✅ Part 8: Production Checklist

Before launching to production:

### Code Quality
- [ ] All error paths tested
- [ ] Timeouts configured (no hanging requests)
- [ ] Idempotency keys on all mutations
- [ ] Retry logic with exponential backoff
- [ ] Circuit breakers on external APIs
- [ ] Graceful degradation (fallbacks)

### Safety
- [ ] All guardrails enabled and tested
- [ ] Jailbreak detection working
- [ ] Policy service deterministic (can't negotiate)
- [ ] Output validation (fact-checking, PII masking)
- [ ] Rate limiting per user and API key
- [ ] Audit logging for all actions

### Deployment
- [ ] Blue-green deployment (zero downtime)
- [ ] Canary rollout (5% → 50% → 100%)
- [ ] Rollback plan (< 5 min to previous version)
- [ ] Database migrations tested
- [ ] All secrets in Key Vault (never in code)
- [ ] SSL/TLS for all external communication

### Monitoring
- [ ] All key metrics wired up
- [ ] Dashboards created and tested
- [ ] Alert rules configured and tested
- [ ] On-call rotation established
- [ ] Runbooks written for common issues
- [ ] Log retention policy set (compliance)

### Documentation
- [ ] Architecture diagram (current state)
- [ ] Tool definitions (every tool documented)
- [ ] Data model (what data is stored where)
- [ ] Deployment runbook (step-by-step)
- [ ] Incident response plan (who, what, when)
- [ ] Escalation paths (who to call)

---

## 🎯 Conclusion

**The winning approach** isn't just about acing interviews. It's about:

1. ✅ **Starting simple** (single-region, single instance)
2. ✅ **Growing smart** (auto-scale, multi-region)
3. ✅ **Monitoring everything** (observability first)
4. ✅ **Failing gracefully** (disaster recovery)
5. ✅ **Optimizing costs** (right-sizing, caching, smarter models)
6. ✅ **Maintaining safety** (guardrails > everything)

**Apply this handbook to any agent design,** and you'll build systems that work at scale.

---

**Next**: Read the 10 design questions in [Module 4](../4-INTERVIEW-DESIGN/README.md). Now you understand the production context.
