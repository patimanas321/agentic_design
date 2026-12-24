# Chapter 5: Trust & Safety

## Why Trust & Safety Matter

- Agents don't just answer—they TAKE ACTION (subscriptions, money, data)
- Greater autonomy = greater responsibility
- Design for safety while maintaining utility

---

## Guardrails: Safety Mechanisms

**Definition:** Systems designed to catch risky behavior BEFORE it causes harm

**Key:** Don't tell agent HOW to solve—ensure solution stays WITHIN SAFE LIMITS

---

## Where Guardrails Apply (3 Points)

| Point | Timing | Function |
|-------|--------|----------|
| **Input Guardrails** | BEFORE LLM receives input | Sanitize, validate intent, flag suspicious patterns |
| **Output Guardrails** | AFTER LLM generates response | Filter toxicity, detect hallucinations, verify facts |
| **Tool-use Guardrails** | BEFORE tool is executed | Allowlist tools, validate parameters, rate limits |

### Additional Guardrails

**Semantic Guardrails:** Check for unintended consequences, consistency, policy violations
- "Is agent trying to send email to wrong person?"
- "Are instructions contradictory?"

**Contextual Guardrails:** User history, domain-specific rules, confidence thresholds
- "Is this action normal for this user?"
- "Agent unsure → escalate"

---

## Guardrail Implementation Patterns

| Pattern | Approach | Pros | Cons |
|---------|----------|------|------|
| **Rule-Based** | Keywords/patterns | Fast | Can be bypassed by rephrasing |
| **ML-Based** | Trained models for toxicity/hallucinations | More robust | Needs training data |
| **LLM-Based** | Use another LLM to evaluate first LLM | Flexible | Adds latency/cost |
| **External Validation** | Cross-check with knowledge bases | Grounded | Slower |

---

## Balancing Safety with Utility

**Trade-off:** Too many guardrails = agent becomes useless; too few = risky

### How to Balance

| Approach | Benefit |
|----------|---------|
| **Tiered approach** | Strict for high-risk (financial), loose for low-risk (recommendations) |
| **Confidence-based** | Only guardrail when agent confidence is LOW |
| **User-controlled** | Let users set their own safety/speed trade-off |
| **Fail-safe defaults** | When unsure, escalate to human or deny |

---

## Human Oversight

**Why Needed:**
- Guardrails miss nuanced edge cases
- High-stakes decisions need human judgment
- Builds user trust and accountability

### Types of Human Oversight

| Type | When | Trade-off |
|------|------|-----------|
| **Pre-approval** | Before major actions | Slower but safer |
| **Post-action Review** | After agent acts | Faster but reactive |
| **Monitoring & Alerting** | Continuous; detect anomalies | Proactive oversight |
| **Escalation Chains** | Route by complexity level | Clear responsibilities |
| **Feedback Loops** | Humans correct mistakes | Agent learns over time |

### When to Escalate to Humans

✅ Agent confidence is low
✅ Action is high-stakes (financial, medical, legal)
✅ Decision ambiguous or nuanced
✅ Outside agent's training domain
✅ User explicitly requests

---

## Layered Safety Strategy

```
LAYER 1: Guardrails (automated filters)
           ↓
LAYER 2: Agent reasoning (trained to be careful)
           ↓
LAYER 3: Monitoring & alerting (detect anomalies)
           ↓
LAYER 4: Human oversight (final decision)
           ↓
LAYER 5: Logging & audit (track what happened)
```

**Key Principle:** No single layer is perfect. Combine multiple layers for robust safety.

---

## Real-World Example: Customer Support Agent

**Problems Observed:**
- Agent asking for info already provided
- Missing context from earlier interactions
- Not escalating frustrated users

**Solution:**

| Layer | Mechanism | Implementation |
|-------|-----------|-----------------|
| **Input Guardrail** | Check if question already answered | Use memory to avoid re-asking |
| **Output Guardrail** | Verify tone-match with user emotion | If user frustrated → escalate |
| **Tool Guardrail** | Restrict certain actions without approval | Confirm before major changes |
| **Monitoring** | Track customer satisfaction | Alert if satisfaction dropping |
| **Escalation** | Automatic handoff for complex cases | Frustrated users → human |
| **Feedback** | Human resolution fed back to agent | Agent improves over time |

---

## Quick Interview Points

✅ **"Guardrails are automated safety mechanisms at input, output, and tool-use points—they catch risky behavior before it causes harm."**

✅ **"Balance safety/utility with tiered approaches: strict for high-risk (financial), loose for low-risk (recommendations)."**

✅ **"Human oversight is essential for high-stakes decisions, edge cases, and trust. Use pre-approval, post-review, monitoring, escalation."**

✅ **"Layered safety = guardrails + reasoning + monitoring + oversight + logging. No single layer is perfect."**

✅ **"Escalate to humans when: confidence low, stakes high, decision ambiguous, outside agent's domain, or user requests."**
