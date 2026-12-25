# Agent Model Selection Guide

**Choose the right model for your agent. Not about raw power—it's about capability + cost + latency for your specific task.**

---

## Core Principle

Bigger model ≠ Better agent. 

- GPT-4o might be brilliant at complex reasoning but costs 100x more
- GPT-4o mini might be 95% as good for routing but costs 1/100th
- Claude might excel at long context but add 2s latency
- Gemini 2.0 Flash might be fastest but worse at structured output

**Your job**: Match the model to your **agent's specific task**, not pick the "best" model.

---

## Model Comparison Matrix

| Model | Cost (Input/Output) | Speed | Context | Strength | Weakness |
|-------|-------------------|-------|---------|----------|----------|
| **GPT-4o mini** | $0.00015/$0.0006 | ⚡⚡⚡ Fast | 128K | Cheap, fast, good reasoning | Struggles with long documents |
| **GPT-4o** | $0.015/$0.03 | ⚡⚡ Medium | 128K | Best all-around reasoning | Expensive, slower |
| **Claude 3.5 Sonnet** | $0.003/$0.015 | ⚡⚡ Medium | 200K | Best at long context, nuanced | Slower latency (1-2s) |
| **Gemini 2.0 Flash** | $0.075/$0.30 | ⚡⚡⚡ Fastest | 1M | Ultra-fast, huge context | Less precise reasoning |
| **Llama 3.1 (self-hosted)** | $0.50-5k/month | ⚡ Varies | 128K | Full control, no API costs | Requires infrastructure |

---

## Real Cost Impact

**Scenario**: 1000 QPS agent, running 24/7

**Daily token usage**: 10M tokens (5M input, 5M output)

| Model | Daily Cost | Monthly Cost | Annual Cost |
|-------|-----------|-------------|-----------|
| GPT-4o mini | $750 | $22.5k | $270k |
| GPT-4o | $900 | $27k | $324k |
| Claude 3.5 Sonnet | $900 | $27k | $324k |
| Gemini 2.0 Flash | $4,500 | $135k | $1.6M |
| Llama (self-hosted, 2 GPU) | $500 | $15k | $180k |

**Key insight**: Model choice can be 5-10x difference in costs at scale.

---

## Decision Framework

### Step 1: Identify Agent Task Type

```
1. ROUTING → Where should this request go?
   Example: "Is this customer complaint or sales inquiry?"
   Model needed: Fast + cheap (GPT-4o mini)
   
2. REASONING → What's the best answer?
   Example: "Given customer history, what's the best offer?"
   Model needed: Good reasoning + moderate cost (GPT-4o mini or Claude mini)
   
3. GENERATION → Create original content?
   Example: "Write customer response email"
   Model needed: Quality over speed (GPT-4o or Claude)
   
4. LONG CONTEXT → Process 100K+ tokens?
   Example: "Analyze this 50-page contract"
   Model needed: Big context window (Claude 200K or Gemini 1M)
   
5. SPEED CRITICAL → <500ms latency required?
   Example: "Classify message in real-time chat"
   Model needed: Ultra-fast (Gemini Flash or local)
```

### Step 2: Check Constraints

**Cost constraint**:
- Budget < $10k/month → GPT-4o mini or Llama
- Budget $10-50k/month → Claude or GPT-4o
- Budget > $50k/month → Any model, consider self-hosted

**Latency constraint**:
- < 100ms needed → Gemini Flash or local Llama
- < 500ms needed → GPT-4o mini or Gemini
- < 2s acceptable → Claude or GPT-4o

**Context constraint**:
- < 10K tokens → Any model
- 10-128K tokens → GPT-4o, Claude, Gemini
- 128K+ tokens → Claude (200K) or Gemini (1M)

**Output constraint**:
- Structured (JSON) → GPT-4o or Claude (better at function calling)
- Free text → Any model
- Deterministic → Consider workflow instead of agent

### Step 3: Evaluate on Your Task

Create a scorecard:

```
Task: Classify customer support tickets (routing agent)

Capability needed (1-10 scale):
- Reasoning: 6 (medium - rules are clear)
- Context understanding: 5 (medium - ticket is 200 tokens)
- Creativity: 2 (low - just classify)
- Precision: 8 (high - wrong classification = escalation)

Constraints:
- Latency: 500ms max (real-time chat integration)
- Cost: < $5k/month (startup budget)
- Context: < 5K tokens per request

Best fit: GPT-4o mini
- 95%+ accuracy at classification
- 200ms latency ✅
- $750/month cost ✅
- Overkill capabilities (reasoning score 6) = waste, but acceptable
```

---

## Model Profiles with Examples

### 1. GPT-4o Mini (The Workhorse)

**Cost**: $0.00015/input, $0.0006/output  
**Speed**: 100-300ms  
**Context**: 128K tokens  

**When to use**:
- ✅ Routing decisions (simple classification)
- ✅ Extracting structured data
- ✅ Fallback for high-volume (1000+ QPS)
- ✅ When you're budget-conscious

**When NOT to use**:
- ❌ Complex multi-step reasoning
- ❌ Long document analysis (>50K tokens)
- ❌ Creative content generation
- ❌ Code generation (less accurate)

**Example agent**:
```
Agent: Customer support ticket classifier
Input: "My order hasn't arrived in 2 weeks"
Task: Route to [refund, replacement, tracking]

Model choice: GPT-4o mini ✅
Reason: 
- Task is simple classification (not complex reasoning)
- No long context needed (ticket ~300 tokens)
- Speed requirement: 500ms ✅
- Cost at 1000 QPS: $22.5k/month ✅
```

**Cost-benefit**: 🟢 Best value for high-volume simple tasks

---

### 2. GPT-4o (The Balanced Choice)

**Cost**: $0.015/input, $0.03/output  
**Speed**: 400-600ms  
**Context**: 128K tokens  

**When to use**:
- ✅ Complex reasoning required
- ✅ Multi-step problem solving
- ✅ Code generation + debugging
- ✅ Creative content (essays, stories)
- ✅ Medium volume (100-500 QPS)

**When NOT to use**:
- ❌ High-volume, simple tasks (use mini instead)
- ❌ Cost-sensitive applications
- ❌ Very long documents (use Claude)
- ❌ Ultra-fast required (<100ms)

**Example agent**:
```
Agent: Sales offer optimizer
Input: Customer history, purchase patterns, inventory
Task: Recommend best offer (price, bundle, timeline)

Model choice: GPT-4o ✅
Reason:
- Complex reasoning needed (what offer maximizes both conversion + margin?)
- Multi-step logic (check inventory, calculate margins, predict acceptance)
- Input ~2K tokens (customer context)
- Latency tolerance: 2s acceptable (not real-time)
- Expected benefit: 10% higher acceptance vs mini
```

**Cost-benefit**: 🟡 Higher cost, noticeably better reasoning

---

### 3. Claude 3.5 Sonnet (The Specialist)

**Cost**: $0.003/input, $0.015/output  
**Speed**: 1-2 seconds  
**Context**: 200K tokens  

**When to use**:
- ✅ **Long document analysis** (20-100K tokens)
- ✅ Nuanced understanding (legal, medical)
- ✅ Detailed explanations required
- ✅ Customer service with memory (chat history)
- ✅ Research + synthesis tasks

**When NOT to use**:
- ❌ Real-time requirements (<500ms)
- ❌ Simple routing tasks (overkill)
- ❌ Cost-sensitive at high volume
- ❌ Function calling (GPT-4o better)

**Example agent**:
```
Agent: Contract review assistant
Input: 50-page contract (40K tokens) + previous contracts (50K tokens)
Task: Flag risks, compare to precedent, suggest edits

Model choice: Claude 3.5 Sonnet ✅
Reason:
- 200K context fits entire contract + history
- Needs nuanced understanding (not just extraction)
- 1-2s latency acceptable (async review)
- Cost: $3-5 per contract analysis (high but worth it)
- mini would struggle with 90K tokens, lose precision
```

**Cost-benefit**: 🟢 Best for context-heavy, complex tasks

---

### 4. Gemini 2.0 Flash (The Speed Demon)

**Cost**: $0.075/input, $0.30/output  
**Speed**: 50-150ms ⚡  
**Context**: 1M tokens  

**When to use**:
- ✅ **Ultra-low latency** required (<200ms)
- ✅ Huge context window needed (500K+ tokens)
- ✅ Real-time applications (live chat, trading)
- ✅ Fallback when other models too slow

**When NOT to use**:
- ❌ Budget constraints (10x more expensive)
- ❌ Precision-critical (less accurate than mini)
- ❌ Structured output (function calling weaker)
- ❌ Cost-sensitive workloads

**Example agent**:
```
Agent: Real-time trading signal analyzer
Input: 100 stocks × 1000 price points (200K tokens)
Task: Identify anomalies + generate buy/sell signals in <100ms

Model choice: Gemini Flash ✅
Reason:
- Latency requirement: 100ms max (Gemini only option)
- 1M context supports all historical data
- Speed > accuracy trade-off acceptable
- Cost: High but unavoidable for latency requirement
```

**Cost-benefit**: 🔴 Expensive, only when speed is non-negotiable

---

### 5. Llama 3.1 (The Control Freak)

**Cost**: $500-5k/month (self-hosted), $0.75/input (via API)  
**Speed**: Varies (100ms-3s depending on infra)  
**Context**: 128K tokens (can extend)  

**When to use**:
- ✅ Full control over inference
- ✅ 10,000+ QPS (amortize infrastructure)
- ✅ Latency SLA must be guaranteed
- ✅ Data cannot leave your servers (compliance)
- ✅ Fine-tuning needed for domain

**When NOT to use**:
- ❌ Startup or small scale (<1000 QPS)
- ❌ No infrastructure team
- ❌ Need bleeding-edge capabilities
- ❌ Complex reasoning (GPT-4o still better)

**Example agent**:
```
Agent: Internal compliance checker (bank)
Input: Transaction details (compliance sensitive)
Task: Classify as ok/review/block

Model choice: Llama (self-hosted) ✅
Reason:
- Data cannot leave private servers (regulatory)
- 10,000 TPS = $15k/month infrastructure vs $135k Gemini API
- Llama 95% accurate enough for routing (review tier catches edge cases)
- Fine-tune on internal policies for 99%+ precision
```

**Cost-benefit**: 🟡 High upfront, pays off at scale/compliance

---

## Practical Decision Trees

### For Startups (Early Stage)

```
Task identified?
├─ Routing (simple classification)
│  └─ GPT-4o mini
├─ Reasoning (need to think)
│  └─ GPT-4o mini (good 80%) or GPT-4o (great 95%)
├─ Generation (create content)
│  └─ GPT-4o
└─ Analysis (long documents)
   └─ Claude 3.5 Sonnet
```

**Rule**: Start with mini, upgrade only if accuracy not acceptable.

---

### For Scale (1000+ QPS)

```
Cost budget?
├─ < $50k/month
│  ├─ Latency sensitive? → Gemini Flash
│  └─ Otherwise → GPT-4o mini
├─ $50-200k/month
│  ├─ Context heavy? → Claude
│  ├─ Reasoning heavy? → GPT-4o
│  └─ Speed critical? → Gemini
└─ > $200k/month
   └─ Self-hosted Llama (amortize infrastructure)
```

**Rule**: Optimize cost per token * accuracy.

---

### For Precision (High stakes)

```
Domain?
├─ Legal/Medical/Finance
│  └─ Claude 3.5 Sonnet (nuance matters)
├─ Code
│  └─ GPT-4o (best coding)
├─ Customer Service
│  └─ GPT-4o mini → escalate to human
└─ General
   └─ GPT-4o (balanced)
```

**Rule**: Invest in better model for high-stakes. Mistakes are expensive.

---

## Real Cost Optimization Patterns

### Pattern 1: Two-Tier Routing

**Idea**: Use cheap model first, upgrade for hard cases.

```
Request comes in
  ↓
GPT-4o mini (5ms, $0.0001)
  ├─ Confidence > 90%? → Send to tier-1 agent (simple)
  │  Cost: $0.0001 average
  └─ Confidence < 90%? → Escalate to GPT-4o (100ms, $0.001)
     Cost: $0.001 average
     
Blended cost: 70% @ $0.0001 + 30% @ $0.001 = $0.00031 per request
vs always using GPT-4o: $0.001 per request
Savings: 70%
```

**Example**:
```
Input: "I want to cancel my order"
mini confidence: 95% (clear routing to cancellation flow)
→ Direct to workflow (no agent cost)

Input: "I want to cancel but maybe modify instead"
mini confidence: 60% (ambiguous)
→ Escalate to GPT-4o for nuanced understanding
```

---

### Pattern 2: Cached Context for Long Content

**Idea**: Pay once for processing, amortize across many requests.

```
Day 1: Lawyer reviews 50-page contract with Claude
Cost: $5 (one-time analysis)
Stores findings in DB

Day 1-30: 100 customer support agents reference findings
Cost: $0 (retrieved from DB, no model calls)

vs analyzing fresh each time:
100 × $5 = $500
```

---

### Pattern 3: Fallback Chain

**Idea**: Try cheap first, degrade gracefully.

```
Request → mini (100ms, cheap)
  ├─ Success → Done ✅
  ├─ Timeout → Fallback to Gemini (faster) ✅
  └─ Error → Fallback to Claude (robust) ✅
```

**Cost**: Average of all three, but SLA guaranteed.

---

## Accuracy vs Cost Trade-offs

### Real Data: Document Classification

**Task**: Classify support tickets (refund vs replacement vs shipping)

| Model | Accuracy | Cost/request | Pick when |
|-------|----------|-------------|-----------|
| GPT-4o mini | 92% | $0.0001 | Budget tight, 92% OK |
| GPT-4o | 97% | $0.001 | Accuracy critical |
| Claude | 96% | $0.001 | Need nuanced reasoning |

**Decision**:
- 92% accuracy → 8% errors = escalation to human (cost: $5 per escalation)
- At 1000 QPS, 80 escalations/day = $400/day human review
- Upgrade to GPT-4o mini → 97% → 30 escalations/day = $150/day
- Savings: $250/day = $7,500/month
- Extra model cost: $900/month
- **Net win: $6,600/month**

---

## Model Benchmarks for Agents

### Speed (Latency)

```
Task: Classify single request (500 tokens)

Gemini Flash:     50-100ms ⚡⚡⚡
GPT-4o mini:      150-300ms ⚡⚡
GPT-4o:           400-600ms ⚡
Claude:           1000-2000ms (slower)
Llama (GPU):      100-500ms (varies)
```

### Reasoning Quality

```
Task: Multi-step problem solving

GPT-4o:           ⭐⭐⭐⭐⭐ Excellent
Claude:           ⭐⭐⭐⭐⭐ Excellent
GPT-4o mini:      ⭐⭐⭐⭐ Good (80% of GPT-4o)
Gemini Flash:     ⭐⭐⭐ Decent (70% of GPT-4o)
Llama:            ⭐⭐⭐⭐ Good (fine-tuned)
```

### Context Handling

```
Task: Understand and reason about long documents

Gemini (1M):      ⭐⭐⭐⭐⭐ Perfect (entire codebase)
Claude (200K):    ⭐⭐⭐⭐⭐ Excellent (full documents)
GPT-4o (128K):    ⭐⭐⭐⭐ Good (most use cases)
GPT-4o mini:      ⭐⭐⭐ Decent (struggles >50K)
```

### Cost Efficiency

```
$ per 1M tokens (input)

GPT-4o mini:      $0.15 ⭐⭐⭐⭐⭐ Cheapest
Llama (self):     $0.50 ⭐⭐⭐⭐
Claude:           $3.00 ⭐⭐⭐
GPT-4o:           $15.00 ⭐⭐
Gemini Flash:     $75.00
```

---

## Decision Checklist

For any new agent, answer these:

**[ ] Task Type**
- [ ] Routing (simple) → mini
- [ ] Reasoning (complex) → GPT-4o or Claude
- [ ] Generation (creative) → GPT-4o or Claude
- [ ] Long context → Claude or Gemini
- [ ] Real-time speed → Gemini Flash

**[ ] Cost Constraint**
- [ ] < $10k/month → mini or Llama
- [ ] $10-50k/month → Claude or GPT-4o
- [ ] > $50k/month → Any model, consider self-hosted

**[ ] Latency Requirement**
- [ ] < 100ms → Gemini Flash or local
- [ ] < 500ms → GPT-4o mini or Gemini
- [ ] < 2s → Claude or GPT-4o
- [ ] No requirement → Optimize for cost

**[ ] Context Need**
- [ ] < 10K → Any model
- [ ] 10-128K → GPT-4o or Claude
- [ ] > 128K → Claude (200K) or Gemini (1M)

**[ ] Accuracy Need**
- [ ] 85% OK → GPT-4o mini
- [ ] 95% needed → GPT-4o or Claude
- [ ] 99% required → Domain-specific fine-tuned model

**[ ] Fallback Strategy**
- [ ] Yes → Plan tier-1 (cheap) + tier-2 (accurate)
- [ ] No → Single model, test before launch

---

## Common Mistakes

❌ **"I'll just use GPT-4o for everything"**
- Too expensive at scale (100x more than mini)
- Overkill for simple routing
- Better strategy: mini for 90%, GPT-4o for 10%

❌ **"Llama is cheap, we'll self-host"**
- Infrastructure costs: $5k-20k/month
- Engineering overhead: hiring, monitoring, updates
- Only worth at 10k+ QPS scale

❌ **"Bigger model = better agent"**
- Not true. Claude better at some things, GPT-4o at others
- Matter: capability for YOUR task + constraints
- Example: Claude better at long context, GPT-4o better at coding

❌ **"We'll optimize later"**
- Model choice has 10x cost impact
- Switching later is expensive (rewrite prompts, retrain)
- Choose right model at day 1

---

## Model Selection Flowchart

```
START: Need an agent?

Is task routing/classification?
├─ YES → GPT-4o mini (97% rule)
└─ NO → Continue

Is latency critical (<100ms)?
├─ YES → Gemini Flash
└─ NO → Continue

Is context > 50K tokens?
├─ YES → Claude (200K) or Gemini (1M)
└─ NO → Continue

Is reasoning complex (5+ steps)?
├─ YES → GPT-4o
└─ NO → GPT-4o mini

Do you have $200k+/month budget?
├─ YES → Consider Llama self-hosted (amortize)
└─ NO → Use API model chosen above

DONE. Test accuracy. If <95%, upgrade model.
```

---

## Final Rule

**Start cheap, upgrade when it fails.**

```
Deploy with GPT-4o mini
  ↓
Measure accuracy/latency/cost
  ↓
95% accuracy + 500ms latency?
├─ YES → Keep mini ✅
└─ NO → Upgrade to GPT-4o or Claude
           Re-measure
           Still not good?
           ├─ Accuracy issue → More data, fine-tune
           ├─ Latency issue → Gemini Flash
           └─ Cost issue → Llama self-hosted
```

**Most agents run on GPT-4o mini perfectly fine. Use expensive models only when cheap doesn't work.**

