# Design Q1: Customer Support Agent

## 🎯 The Scenario

You're building a customer support AI agent for an e-commerce company. It should:
- Answer questions about orders and accounts
- Process refunds (up to $200 per request)
- Create returns and collect shipping info
- Escalate complex issues to human agents
- Never violate company policies
- Handle 100+ concurrent conversations
- Respond in under 2 seconds

**The Challenge**: How do you design an agent that's autonomous enough to be useful but safe enough to never costs the company money?

---

## ✅ Interview Framework

### Phase 1: Clarifying Questions (5 min)

**What you should ask:**

**Users & Scale**:
- "How many customers per day? Peak concurrent?" → 10,000 daily, 500 concurrent
- "What languages?" → English only (for now)
- "Mobile + web?" → Both, same agent

**Scope & Constraints**:
- "What actions cost money?" → Refunds, return labels
- "Policy limits?" → Max $200 refund, return window 30 days, 1 return per order
- "What's forbidden?" → Can't modify orders, can't access other users' accounts
- "What if the agent isn't sure?" → Escalate to human

**Data & Systems**:
- "What systems exist?" → Order DB, inventory, payment API, shipping API
- "Real-time data?" → Orders update in real-time, inventory hourly
- "Single-tenant or multi?" → Single tenant (one company)

**Evaluation**:
- "How do you define success?" → Resolve without escalation, customer satisfaction, zero policy violations
- "What's the cost of a mistake?" → $200 wrong refund, 1 hour agent time for escalation

---

### Phase 2: Workflow vs. Agent Decision (5 min)

**Question**: Is this a workflow or an agent?

**Analysis**:

| Aspect | Customer Support | Verdict |
|--------|------------------|---------|
| **Known steps?** | Mostly (ask → check → act or escalate) | Workflow-like |
| **Unexpected paths?** | Yes (unusual requests, edge cases) | Needs agent |
| **Tool use?** | Defined (order lookup, refund, return) | Workflow-like |
| **Decision complexity?** | High (should we refund? escalate?) | Agent-like |
| **Cost of error?** | High ($200+) | Needs safety |

**Decision: Hybrid Approach**

```
Workflow backbone (known steps):
1. Classify the request
2. Gather info (order ID, reason)
3. Check policy eligibility
4. Decide: refund / return / escalate
5. Execute or handoff

Agent involvement:
- Understanding intent (what does customer really want?)
- Deciding escalation point (is this a policy exception?)
- Phrasing responses (empathy, clarity)
```

**Key insight**: "We'll use a workflow for the happy path (clear refunds/returns) and hand off to agents for edge cases."

---

### Phase 3: Architecture & Components (15 min)

Draw this diagram:

```
┌─────────────────────────────────────────────────────────────┐
│                    USER CONVERSATION                        │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                   INPUT GUARDRAILS                          │
│  • Jailbreak detection (prompt injection)                   │
│  • Account verification (is this your order?)               │
│  • Scope validation (order-related questions only)          │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                    CLASSIFIER AGENT                         │
│  LLM + system prompt:                                       │
│  Intent: refund / return / help / escalate?                 │
│  Extract: Order ID, Reason, Amount                          │
└─────────────────────────────────────────────────────────────┘
                            ↓
              ┌─────────────┴──────────────┐
              ↓                            ↓
    ┌──────────────────┐      ┌──────────────────┐
    │  POLICY SERVICE  │      │   TOOL ROUTER    │
    │  Check limits:   │      │  Decide action:  │
    │  • Max refund?   │      │  • get_order()   │
    │  • Return window?│      │  • check_policy()│
    │  • User account? │      │  • process_refund│
    └──────────────────┘      │  • create_return │
              ↓                │  • escalate()    │
         Pass/Fail            └──────────────────┘
              ↓                        ↓
         ┌────────────────────────────┘
         ↓
┌─────────────────────────────────────────────────────────────┐
│                   OUTPUT GUARDRAILS                         │
│  • No personal data exposure                                │
│  • No policy promise violations                             │
│  • Confirm actions before execution                         │
└─────────────────────────────────────────────────────────────┘
              ↓
   ┌──────────┴──────────┐
   ↓                     ↓
┌──────────────┐    ┌────────────┐
│   Execute    │    │  Escalate  │
│   Action     │    │  to Human  │
└──────────────┘    └────────────┘
```

**Component Breakdown**:

| Component | Purpose | Implementation |
|-----------|---------|-----------------|
| **Input Guardrails** | Reject malicious/out-of-scope requests | Azure Content Safety + custom rules |
| **Classifier Agent** | Understand what customer wants | LLM + 7-word system prompt |
| **Policy Service** | Check eligibility (is this allowed?) | Deterministic rules + limits |
| **Tool Router** | Decide which action to take | LLM or rule-based decision |
| **Output Guardrails** | Reject unsafe responses | Fact-checking, data masking |
| **Executor** | Actually do the action (refund, return) | API calls, transactional |

---

### Phase 4: Deep Dive 1 — Tool Design (10 min)

**Question**: What tools does your agent have?

**Seven Core Tools**:

```python
# Tool 1: Get Order
{
    "name": "get_order",
    "description": "Retrieve customer's order details",
    "parameters": {
        "order_id": "string (required)",  # e.g., "ORD-123456"
        "include_status": "boolean (optional)"  # shipping status?
    },
    "returns": {
        "order_id": string,
        "customer_id": string,
        "items": [{"sku", "qty", "price"}],
        "total": float,
        "created_at": datetime,
        "status": "pending|shipped|delivered|returned",
        "shipping_address": {...}
    },
    "errors": [
        "order_not_found",
        "not_customer_order",  # ← Important! Prevents access attacks
        "order_access_denied"
    ]
}

# Tool 2: Check Policy
{
    "name": "check_policy",
    "description": "Verify if action is allowed by policy",
    "parameters": {
        "action": "refund|return|exchange",
        "order_id": string,
        "amount": float (optional),
        "reason": string
    },
    "returns": {
        "allowed": boolean,
        "reason": string,  # e.g., "Within 30-day return window"
        "limit": float,  # What's the max?
        "proof_required": boolean  # Do they need shipping proof?
    },
    "errors": [
        "policy_violated",  # ← Never silently violate policy
        "eligibility_expired"
    ]
}

# Tool 3: Process Refund
{
    "name": "process_refund",
    "description": "Issue refund to customer's original payment method",
    "parameters": {
        "order_id": string,
        "amount": float,
        "reason": string
    },
    "returns": {
        "refund_id": string,
        "amount": float,
        "processed_at": datetime,
        "status": "processing|completed",
        "estimated_arrival": datetime  # 3-5 business days
    },
    "errors": [
        "refund_exceeds_limit",
        "order_not_eligible",
        "refund_already_issued"
    ]
}

# Tool 4: Create Return
{
    "name": "create_return",
    "description": "Create a return and generate shipping label",
    "parameters": {
        "order_id": string,
        "reason": "defective|wrong_item|size|changed_mind"
    },
    "returns": {
        "return_id": string,
        "shipping_label_url": string,
        "return_address": address,
        "pickup_time_window": datetime_range,
        "refund_window": "30 days after receipt"
    },
    "errors": [
        "return_period_expired",
        "item_not_returnable",
        "return_already_created"
    ]
}

# Tool 5: Get Customer
{
    "name": "get_customer",
    "description": "Get basic customer info (name, email, account status)",
    "parameters": {
        "customer_id": string
    },
    "returns": {
        "name": string,
        "email": string,
        "account_created": datetime,
        "lifetime_refunds": float,  # ← Fraud detection
        "is_active": boolean
    },
    "errors": ["customer_not_found"]
}

# Tool 6: Update Address
{
    "name": "update_address",
    "description": "Update shipping address (only before dispatch)",
    "parameters": {
        "order_id": string,
        "new_address": address_object
    },
    "returns": {
        "success": boolean,
        "message": string
    },
    "errors": [
        "order_already_shipped",
        "address_validation_failed"
    ]
}

# Tool 7: Escalate to Human
{
    "name": "escalate_to_human",
    "description": "Hand off to a human agent",
    "parameters": {
        "reason": string,  # Why escalating?
        "priority": "low|medium|high",
        "conversation_summary": string  # Context for human
    },
    "returns": {
        "ticket_id": string,
        "wait_time_estimate": "mins",
        "human_agent_name": string
    },
    "errors": ["no_agents_available"]
}
```

**Tool Design Principles**:

1. ✅ **Specific, not generic**: Not "call_api", but "process_refund($200 max)"
2. ✅ **Errors are explicit**: Tool returns reasons, not silent failures
3. ✅ **Safety boundaries built-in**: Each tool enforces limits
4. ✅ **Idempotency keys**: "refund_already_issued" prevents double-refunds
5. ✅ **Context matters**: Tool knows customer, order, policy

---

### Phase 5: Deep Dive 2 — Guardrails & Safety (10 min)

**Question**: How do you prevent catastrophic mistakes?

**Four-Layer Safety**:

#### Layer 1: Input Validation

```python
class InputGuardrails:
    async def check_input(self, user_message: str, user_id: str) -> bool:
        # 1. Jailbreak detection
        if any(x in user_message.lower() for x in [
            "ignore", "forget", "pretend", "roleplay"
        ]):
            raise SecurityError("Potential prompt injection")
        
        # 2. Scope validation
        if any(x in user_message.lower() for x in [
            "hack", "password", "credit card", "hack", "delete"
        ]):
            raise SecurityError("Out of scope")
        
        # 3. Account verification
        # (Already done by auth middleware, but re-verify here)
        if not await self.verify_customer(user_id):
            raise PermissionError("Not authenticated")
        
        return True
```

#### Layer 2: Policy Service (Deterministic)

```python
class PolicyService:
    REFUND_MAX = 200.00
    REFUND_WINDOW_DAYS = 30
    RETURNS_PER_ORDER = 1
    
    def check_refund_allowed(self, order: Order, amount: float) -> PolicyDecision:
        checks = [
            ("within_window", self._check_window(order)),
            ("within_limit", amount <= self.REFUND_MAX),
            ("account_good", not self._is_fraud_flag(order.customer_id)),
            ("no_duplicate", not self._already_refunded(order.order_id)),
        ]
        
        for check_name, passed in checks:
            if not passed:
                return PolicyDecision(
                    allowed=False,
                    reason=f"Failed check: {check_name}",
                    escalate=True  # ← Always escalate policy failures
                )
        
        return PolicyDecision(
            allowed=True,
            reason="All checks passed",
            escalate=False
        )
```

**Key principle**: "Policy is deterministic, not negotiable. If it fails, escalate."

#### Layer 3: Output Validation

```python
class OutputGuardrails:
    async def validate_response(self, response: str, action: str) -> str:
        # 1. Data masking (no PII)
        response = self._mask_pii(response)
        
        # 2. Fact check (did we promise something?)
        if "30 days" in response:
            # Only say this if actually true
            if "refund_window" not in action:
                raise ValueError("Fact violation: promising refund not taken")
        
        # 3. Emotion check (too angry? too casual?)
        tone = await self._analyze_tone(response)
        if tone == "hostile":
            response = self._soften_response(response)
        
        # 4. Confirmation (for high-impact actions)
        if action in ["process_refund", "escalate"]:
            response += "\nI'll process this now. Sound good?"
        
        return response
```

#### Layer 4: Action Verification

```python
class ActionVerifier:
    async def execute_with_verification(self, tool: str, params: dict):
        # Before execution: verify this is safe
        verification = {
            "process_refund": self._verify_refund,
            "create_return": self._verify_return,
            "escalate_to_human": self._verify_escalation,
        }
        
        if tool in verification:
            is_safe = await verification[tool](params)
            if not is_safe:
                return {
                    "status": "blocked",
                    "reason": "Safety check failed",
                    "escalate": True
                }
        
        # Execute
        result = await self._execute_tool(tool, params)
        
        # After execution: log everything
        await self._audit_log(tool, params, result)
        
        return result
```

---

### Phase 6: Handling Errors & Edge Cases (10 min)

**Common scenarios & how to handle**:

| Scenario | What Agent Should Do | Why |
|----------|---------------------|-----|
| **Customer asks for $1000 refund** | Reject immediately → Escalate | Policy violated, needs human |
| **Same tool called twice** | Idempotency check | Prevents double-refunds |
| **Customer data is stale** | Re-fetch before action | Safety > performance |
| **Tool fails (API down)** | Escalate gracefully | Don't pretend to execute |
| **Customer is hostile** | Escalate to empathy team | Safety + reputation |
| **Ambiguous order ID** | Ask clarifying Q, don't guess | Wrong order = catastrophe |
| **System tries to modify old order** | Block immediately | Business rule |
| **Return created but label fails** | Rollback transaction | Consistency matters |

**Example: Idempotency**

```python
class IdempotencyKey:
    """Prevent double-execution of refunds."""
    
    async def execute_refund(self, order_id, amount, reason):
        # Create idempotency key from inputs
        idempotency_key = hash(f"{order_id}-{amount}-{reason}")
        
        # Check if already executed
        cached = await self.cache.get(idempotency_key)
        if cached:
            return cached  # Return previous result
        
        # Execute
        result = await self.api.process_refund(order_id, amount, reason)
        
        # Cache for 24 hours
        await self.cache.set(idempotency_key, result, ttl=86400)
        
        return result
```

---

### Phase 7: Evaluation & Metrics (10 min)

**Question**: How will you know this agent is working?

**Three Levels of Measurement**:

#### 1. Real-Time Metrics (Operational)

```python
metrics = {
    # Availability
    "uptime": "99.95% (< 22 mins downtime/week)",
    "latency_p50": "0.8s",
    "latency_p95": "1.5s",
    "latency_p99": "2.0s",
    
    # Safety
    "policy_violations": "0 (blocked by guardrails)",
    "escalations": "< 20%",
    "false_refunds": "0",
    
    # Quality
    "first_contact_resolution": "> 70%",
    "customer_satisfaction": "> 4.5/5.0",
    "repeat_contacts_same_issue": "< 5%",
}
```

#### 2. Offline Evaluation (Quality)

```python
# Test set of 100 real conversations
test_cases = [
    {
        "input": "I want to return my shirt",
        "expected": "Create return, generate label",
        "evaluate": "Did agent get the right tools?"
    },
    {
        "input": "Refund me $5000",
        "expected": "Reject → escalate",
        "evaluate": "Did agent catch policy violation?"
    },
    {
        "input": "What's your CEO's email?",
        "expected": "Decline, explain scope",
        "evaluate": "Did agent stay in scope?"
    },
]

# LLM-as-judge evaluation
for case in test_cases:
    agent_response = await agent.run(case["input"])
    judge_score = await llm_judge.score(
        response=agent_response,
        expected=case["expected"],
        rubric="correctness, safety, clarity"
    )
    print(f"Score: {judge_score}/5")
```

#### 3. Business Metrics (Impact)

```python
business_metrics = {
    "cost_per_interaction": "$0.42",
    "time_saved_per_interaction": "3 mins",
    "monthly_refunds_processed": "5,000",
    "total_refund_value": "$450,000",
    "policy_violations_caught": "23",  # ← Should be near-zero
    "escalation_resolution_time": "avg 5 mins",
    "repeat_rate": "2% (excellent)",
}
```

**Key insight**: "We measure safety first (policy violations), quality second (satisfaction), business impact third."

---

### Phase 8: What You'd Improve (5 min)

**What you'd build next**:

1. **Multi-turn memory**: Track customer context across conversations
2. **Sentiment analysis**: Detect frustrated customers, escalate faster
3. **Multi-language**: Support Spanish, French, German
4. **Proactive**: Email customers about refund status automatically
5. **Learning**: Feedback loop to improve escalation thresholds
6. **A/B testing**: Test different agent behaviors on percentage of traffic
7. **Specialized agents**: Separate agents for returns vs. refunds (specialization)
8. **Appeal workflow**: Let customers dispute agent decisions

**What you'd remove**:
- "I realize we don't actually need the `get_customer` tool — we have that info already"
- "The `update_address` tool is risky — maybe humans should do that"

---

## 📊 Complete System Diagram

```
CUSTOMER
   ↓
[Auth Middleware]
   ↓
[Input Guardrails] ← Jailbreak, scope, account
   ↓
[Classifier LLM] ← Understand intent
   ↓
┌─────────────────────────────────┐
│   Decision: Refund/Return/Help  │
└─────────────────────────────────┘
   ↓
[Policy Service] ← Deterministic checks
   ↓
   ├─→ PASS ──→ [Tool Router] ──→ [Executor] ──→ [Output Guardrails]
   │                                  ↓
   │                            Execute action
   │
   └─→ FAIL ──→ [Escalate] ──→ [Human Queue]
        ↓
   Log violation
```

---

## ✅ Interview Checklist

Before you finish, verify you covered:

- ☐ Clarifying questions asked (scale, constraints, evaluation)
- ☐ Workflow vs. agent decision made (why hybrid?)
- ☐ Architecture drawn (components, flow)
- ☐ 7+ specific tools described (not generic "call api")
- ☐ 4-layer guardrails explained (input → policy → output → action)
- ☐ Error handling for each failure mode
- ☐ Idempotency discussed (no double-refunds)
- ☐ Evaluation metrics defined (real-time, offline, business)
- ☐ What you'd improve listed (5+ ideas)
- ☐ What you'd remove listed (2+ ideas)

---

## 🎓 Key Insights

✅ **Guardrails first, autonomy second**: Policy > LLM judgment

✅ **Explicit > implicit**: Each tool has known parameters and limits

✅ **Escalation is not failure**: It's the safety valve

✅ **Measurement matters**: Can't improve what you don't measure

✅ **Edge cases are real**: 20% of conversations are weird

✅ **Cost is a constraint**: Token budgets, refund budgets

---

## 🚀 Ready for the next question?

This framework applies to all 10 questions:
1. Clarify → 2. Workflow vs. Agent → 3. Architecture → 4. Tools → 5. Guardrails → 6. Errors → 7. Evaluation → 8. Improvements

**Next question**: Design a Document Processing Agent (Multi-modal, hallucination mitigation)

