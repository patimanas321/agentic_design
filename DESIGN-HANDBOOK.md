# Agent Design Handbook

**Production patterns for designing and scaling agent systems.**

---

## Architecture Patterns

### Single Region (< 100 QPS)

```
Client → API Gateway → Agent Service → Tools/APIs
                      ↓
                   Session DB
                      ↓
                   Monitoring
```

**Components**:
- API Gateway: Rate limiting, auth, logging
- Agent Service: Stateless container
- Session DB: Per-user conversation state
- Monitoring: Logs, metrics, alerts

**Trade-offs**:
- ✅ Simple to deploy
- ✅ Low latency for one region
- ❌ Single point of failure
- ❌ No disaster recovery

---

### Multi-Region (> 500 QPS)

```
Global Load Balancer
  ├─ US Region (Container App)
  ├─ EU Region (Container App)
  └─ APAC Region (Container App)
     ↓
  Shared Database (Multi-region)
```

**Components**:
- Global Load Balancer: Route by geography, failover in seconds
- Container Apps (3+ regions): Auto-scale instances
- Multi-region Database: Automatic replication
- Centralized Monitoring: Global dashboards

**Trade-offs**:
- ✅ Serves multiple regions
- ✅ Automatic failover
- ✅ Scales to millions QPS
- ❌ More complex
- ❌ Data consistency challenges

---

## Scaling

### Vertical Scaling (per instance)

```
1 vCPU, 2GB RAM  → ~50 QPS
4 vCPU, 16GB RAM → ~200 QPS
16 vCPU, 64GB RAM → ~500 QPS (diminishing returns)
```

**When to use**: < 500 QPS, bursty traffic

### Horizontal Scaling (more instances)

```
1-2 instances:   50-200 QPS    ($500-1000/month)
5-10 instances:  500-2000 QPS  ($5-10k/month)
20+ instances:   2000+ QPS     ($20k+/month)
```

**When to use**: > 500 QPS, predictable load

**Autoscaling rule**:
```
If CPU > 70% for 2 min  → Add instances
If CPU < 30% for 5 min  → Remove instances
Keep minimum 2 instances always
```

---

## State Management

### Session State

**Problem**: Where do you store conversation history?

**Solution**:
- Multi-region database with automatic replication
- Partition by user_id for even distribution
- TTL: Auto-delete sessions after 30-90 days
- Consistency: Strong within region, eventual cross-region

```python
session = {
    "user_id": "user_123",
    "messages": [...],
    "tools_called": [...],
    "ttl": 7776000  # 90 days
}
```

### External APIs

**Problem**: Tool calls to external APIs aren't replicated

**Solution**:
1. Cache common tool responses (1 hour for reads, 1 min for writes)
2. Use circuit breaker (stop calling failing API)
3. Degrade gracefully (fallback responses)
4. Retry with exponential backoff

```python
# Example: Caching tool calls
cache_key = f"{tool_name}:{hash(params)}"
result = cache.get(cache_key)
if not result:
    result = call_tool(tool_name, params)
    cache.set(cache_key, result, ttl=3600)
```

---

## Cost Optimization

### Cost Breakdown (1000 QPS)

```
Infrastructure:    $7k/month
  ├─ Container Apps
  ├─ Database
  └─ Storage & Backups

LLM API:          $75k+/month
  ├─ Input tokens
  └─ Output tokens

Operations:       $25k/month
  ├─ Support team
  └─ Tools & CI/CD

TOTAL: ~$100-120k/month
```

### Optimization Techniques

**1. Use smaller models**
```
GPT-4o:          $0.015 per 1K tokens (use for complex tasks)
GPT-4o mini:     $0.00015 per 1K tokens (use for routing/classification)
Savings:         100x cheaper for simple tasks
```

**2. Caching**
```
Exact match:     1ms, $0.00001 (best)
Semantic match:  50ms, $0.00005 (good)
Novel question:  5s, $0.001 (expensive)

Target: 70-90% cache hit rate = 7-9x cost reduction
```

**3. Batch processing**
```
100 individual calls:  $100
100 in one batch:      $20
Savings: 80% on certain operations
```

**4. Right-size infrastructure**
```
50 large instances always on:  $50k/month (80% wasted)
2-50 auto-scaled:              $10k/month (90% utilized)
Savings: 80% reduction
```

**Combined result**: 40-70% total cost reduction possible

---

## Monitoring

### Key Metrics

| Metric | Target | Alert |
|--------|--------|-------|
| Latency (p50) | < 500ms | > 1000ms |
| Latency (p99) | < 5s | > 10s |
| Error Rate | < 1% | > 2% |
| Safety Violations | 0 | > 0 |
| Cost per interaction | < $0.50 | > $1.00 |

### Dashboard

Track:
- Request latency distribution (p50, p95, p99)
- Error rate by type (timeout, tool failure, policy violation)
- Safety metrics (jailbreaks, PII leaks, hallucinations)
- Cost per request
- Instance health (CPU, memory, disk)

### Alerts

**Critical** (page on-call):
- Safety violation detected
- Error rate > 5%
- Latency p99 > 30s

**High** (email/Slack):
- Error rate > 2%
- Latency p99 > 10s
- Cost spike > 20%

**Medium** (Slack):
- Instance unhealthy
- Database replication lag
- API rate limit approaching

---

## Disaster Recovery

### Failure Scenarios

| Scenario | Detection | Recovery | RTO |
|----------|-----------|----------|-----|
| Instance crash | Health check (10s) | Restart | 1 min |
| Regional outage | Load balancer (5s) | Failover region | 1-5 min |
| Database error | Connection retry (5s) | Failover replica | 2-5 min |
| API throttling | Circuit breaker | Retry queue | 1-30 min |

### Backup Strategy

- **Frequency**: Daily backups at 2 AM UTC
- **Retention**: 30 days
- **Restore time**: 5-10 minutes
- **Testing**: Monthly DR drill

**Point-in-time recovery**: Available for any point in past 30 days

---

## Production Checklist

### Code
- [ ] All error paths tested
- [ ] Timeouts configured (no hanging requests)
- [ ] Idempotency keys on mutations
- [ ] Retry logic with exponential backoff
- [ ] Circuit breakers on external APIs
- [ ] Graceful degradation implemented

### Safety
- [ ] Guardrails enabled and tested
- [ ] Jailbreak detection working
- [ ] Policy service deterministic (can't negotiate)
- [ ] Output validation (fact-checking)
- [ ] Rate limiting configured
- [ ] Audit logging enabled

### Deployment
- [ ] Blue-green deployment (zero downtime)
- [ ] Canary rollout (5% → 50% → 100%)
- [ ] Rollback plan (< 5 min)
- [ ] Secrets in Key Vault (never in code)
- [ ] SSL/TLS for all external communication
- [ ] Database migrations tested

### Monitoring
- [ ] All metrics wired up
- [ ] Dashboards created
- [ ] Alert rules configured
- [ ] On-call rotation established
- [ ] Runbooks written
- [ ] Log retention policy set

---

## Common Patterns

### Error Handling

```python
class ToolCall:
    async def execute(self, tool_name, params):
        # 1. Timeout
        result = await asyncio.wait_for(
            self.call_tool(tool_name, params),
            timeout=5.0
        )
        
        # 2. Circuit breaker
        if self.circuit_breaker.is_open():
            return self.fallback_response()
        
        # 3. Retry with backoff
        for attempt in range(3):
            try:
                return await self.call_tool(tool_name, params)
            except Exception as e:
                if attempt < 2:
                    await asyncio.sleep(2 ** attempt)
        
        # 4. Degrade gracefully
        return self.fallback_response()
```

### State Consistency

```python
# Update state atomically
async def update_session(user_id, messages):
    # 1. Check version (optimistic locking)
    current = await db.get_session(user_id)
    
    # 2. Update if version matches
    success = await db.update_if_match(
        user_id,
        messages,
        version=current.version
    )
    
    # 3. Retry if conflict
    if not success:
        return await self.update_session(user_id, messages)
```

### Safe Tool Calls

```python
class SafeToolCall:
    async def call(self, tool_name, params):
        # 1. Idempotency key
        idempotency_key = hash(user_id, tool_name, params)
        
        # 2. Check if already executed
        cached = await cache.get(idempotency_key)
        if cached:
            return cached
        
        # 3. Execute with safety
        try:
            result = await self.execute_with_timeout(
                tool_name, params, timeout=5
            )
        except Exception:
            result = self.fallback_response()
        
        # 4. Cache result
        await cache.set(idempotency_key, result, ttl=86400)
        return result
```

---

## Scaling Checklist

**At 100 QPS**:
- [ ] Monitoring dashboard working
- [ ] Error handling tested
- [ ] Caching strategy in place
- [ ] Load testing completed

**At 500 QPS**:
- [ ] Horizontal scaling enabled
- [ ] Multi-region ready (optional)
- [ ] Cost optimization applied
- [ ] Disaster recovery tested

**At 1000+ QPS**:
- [ ] Multi-region deployed
- [ ] Database replication verified
- [ ] Cost tracking dashboard active
- [ ] On-call playbooks written

---

**Use this handbook alongside design questions for complete production readiness.**
