# Agent Model Selection Guide

**Choose the right model for your agent. Verified with 2025 real-world pricing, latency, and accuracy data.**

---

## Core Principle

Bigger model ≠ Better agent.

- GPT-4o excels at structured output but costs 16.7x more than mini
- GPT-4o mini handles 92-96% of routing tasks accurately (overkill intelligence, right cost)
- Claude has 3% tool hallucination vs GPT-4o's 7% (reliability matters for agents with many tools)
- Gemini Flash: 280ms TTFT (fastest TTFT) but weaker reasoning
- DeepSeek V3.2: 10x cheaper than V3, competitive AIME scores

**Your job**: Match the model to your **agent's specific task + constraints**.

---

## Model Comparison Matrix (January 2025)

| Model | Cost (1M tokens) | TTFT | Context | Key Strength | Trade-off |
|-------|------------------|------|---------|--------------|-----------|
| **GPT-4o mini** | $0.15/$0.60 | 400ms | 128K | 95%+ routing accuracy, cheapest | Needs GPT-4o for complex reasoning |
| **GPT-4o** | $2.50/$10.00 | 758ms | 128K | Best structured output, reasoning | 16.7x mini cost |
| **Claude 3.5 Sonnet** | $3.00/$15.00 | 310ms | 200K | 3% tool hallucination (vs 7%), nuanced | Slower throughput |
| **Gemini 2.0 Flash** | $0.10/$0.40 | 280ms ⚡ | 1M | Fastest TTFT, cheapest input, huge context | Weaker reasoning |
| **DeepSeek V3.2** | $0.026/$0.39 | ~400ms | 128K | 10x cheaper than V3, strong benchmarks | Newer, less ecosystem |
| **DeepSeek V3** | $0.27/$1.10 | ~300ms | 128K | Balanced speed + reasoning, IMO/CMO gold | 2x more than V3.2 |
| **Llama 3.3 70B** | $0.23/$0.40 (via Groq) | ~200ms | 128K | GPT-4 level on benchmarks, 50x cheaper | Requires ecosystem |

---

## Real Cost Impact at Scale

**Scenario**: 1000 QPS agent, 24/7, typical 5K input + 2K output tokens/request

**Daily**: ~100B tokens input, ~40B tokens output

| Model | Daily Cost | Monthly | Annual | Use Case |
|-------|-----------|---------|--------|----------|
| **GPT-4o mini** | $225 | $6,750 | $81k | Standard routing (90% of agents) |
| **Gemini 2.0 Flash** | $260 | $7,800 | $94k | Speed-critical + same price tier |
| **DeepSeek V3.2** | $60 | $1,800 | $22k | Budget-conscious, strong reasoning |
| **Claude 3.5 Sonnet** | $900 | $27k | $324k | Long-context tasks only (200K tokens) |
| **GPT-4o** | $3,750 | $112.5k | $1.35M | Complex reasoning only (10% of calls) |
| **Llama 3.3 (Groq)** | $230 | $6,900 | $83k | No vendor lock-in |

**Key insight**: Model choice is 5-56x cost difference. DeepSeek V3.2 is disruptively cheap.

---

## Decision Framework

### Step 1: Identify Agent Task Type

```
1. ROUTING → Where should this request go?
   Example: Customer complaint vs sales vs refund?
   Model: GPT-4o mini ✓ (95% accurate, cheap)
   
2. REASONING → What's the best answer?
   Example: Given customer history, calculate offer
   Model: GPT-4o mini (80%) or GPT-4o (95%)
   
3. GENERATION → Create original content?
   Example: Write customer response email
   Model: GPT-4o or Claude (quality > speed)
   
4. LONG CONTEXT → Process 50K+ tokens?
   Example: Analyze 50-page contract
   Model: Claude (200K) or Gemini (1M)
   
5. SPEED CRITICAL → <500ms latency required?
   Example: Real-time chat classification
   Model: Gemini Flash (280ms) or Llama
```

### Step 2: Check Constraints

**Cost constraint**:
- < $10k/month → DeepSeek V3.2 or mini
- $10-50k/month → Claude or GPT-4o
- > $50k/month → Any model, consider self-hosted

**Latency constraint**:
- < 200ms → Gemini Flash or Llama (Groq)
- < 500ms → GPT-4o mini, Gemini, DeepSeek
- < 2s acceptable → Claude or GPT-4o

**Context constraint**:
- < 50K → Any model
- 50-200K → Claude (200K)
- > 200K → Gemini (1M)

**Quality constraint**:
- Simple classification (90%+) → mini
- Complex reasoning (95%+) → GPT-4o or Claude
- Safety-critical (99%+) → Claude + fine-tuning

### Step 3: Evaluate on Your Task

**Example scorecard**:

```
Task: Classify customer support tickets (routing agent)

Capability needed:
- Reasoning: 6/10 (rules are clear, not complex)
- Context: 5/10 (ticket ~300 tokens)
- Creativity: 2/10 (just classify)
- Precision: 8/10 (wrong classification = escalation)

Constraints:
- Latency: 500ms max ✓
- Cost: < $5k/month ✓
- Context: < 5K tokens ✓
- Accuracy: 92%+ acceptable ✓

RESULT: GPT-4o mini ✓
- Accuracy: 95-96% (exceeds 92% need)
- Latency: 400ms (within 500ms)
- Cost: $750/month (well under $5k)
- Overkill capabilities? Yes, but acceptable
```

---

## Model Profiles with Real Data

### 1. GPT-4o Mini (The Workhorse)

**Pricing**: $0.15/M input, $0.60/M output  
**Latency**: 400ms TTFT  
**Context**: 128K tokens  

**When to use**:
- ✅ Routing decisions (simple classification)
- ✅ Extracting structured data
- ✅ Fallback for high-volume (1000+ QPS)
- ✅ Budget-conscious deployments

**When NOT to use**:
- ❌ Complex multi-step reasoning (GPT-4o better)
- ❌ Long document analysis (>50K, use Claude)
- ❌ Creative content generation
- ❌ Structured data extraction (GPT-4o stronger)

**Real agent example**:
```
Agent: Customer support ticket classifier
Input: "My order hasn't arrived in 2 weeks"
Output: [refund, replacement, tracking]

Why mini? 
- Task: Simple routing (not complex)
- Accuracy: 95-96% sufficient
- Speed: 400ms < 500ms requirement
- Cost: $750/month vs $3.75k for GPT-4o
Savings: 80% cost reduction
```

**Cost-benefit**: 🟢 Best value for high-volume simple tasks

---

### 2. GPT-4o (The Precision Choice)

**Pricing**: $2.50/M input, $10.00/M output  
**Latency**: 758ms TTFT  
**Context**: 128K tokens  
**Hallucination rate**: 7% on tool calls  

**When to use**:
- ✅ Complex reasoning required
- ✅ Multi-step problem solving
- ✅ Code generation + debugging
- ✅ Structured data extraction (91% accuracy)
- ✅ Medium volume (100-500 QPS)

**When NOT to use**:
- ❌ Simple routing (use mini, not 16.7x overkill)
- ❌ Cost-sensitive applications
- ❌ Very long documents (use Claude 200K)
- ❌ Ultra-fast required (<300ms)

**Real agent example**:
```
Agent: Sales offer optimizer
Input: Customer history, purchase patterns, inventory (2K tokens)
Task: Recommend best offer (price, bundle, timing)

Why GPT-4o?
- Complex reasoning: 7-step logic needed
- Accuracy: 95% vs mini's 85% = 10% higher conversion
- Speed: 758ms acceptable (not real-time)
- Cost: Higher but ROI positive ($3.75k/month)
Expected benefit: 10% higher acceptance rate = $20k/month revenue boost
```

**Cost-benefit**: 🟡 Higher cost, noticeably better reasoning

---

### 3. Claude 3.5 Sonnet (The Specialist)

**Pricing**: $3.00/M input, $15.00/M output  
**Latency**: 310ms TTFT  
**Context**: 200K tokens (largest among major APIs)  
**Hallucination rate**: 3% on tool calls (best in class)  

**When to use**:
- ✅ **Long document analysis** (20-100K tokens)
- ✅ **Multi-turn conversations** (chat history accumulates)
- ✅ Nuanced understanding (legal, medical, compliance)
- ✅ Detailed explanations required
- ✅ Research + synthesis tasks

**When NOT to use**:
- ❌ Real-time requirements (<300ms)
- ❌ Simple routing tasks
- ❌ Cost-sensitive at high volume
- ❌ Function calling (GPT-4o better)

**Real agent example**:
```
Agent: Contract review assistant
Input: 50-page contract (40K tokens) + precedent contracts (50K tokens)
Task: Flag risks, compare, suggest edits

Why Claude?
- Context: 200K window fits entire request
- Quality: 3% hallucination vs GPT-4o 7% = 2.3x more reliable
- Nuance: Legal language requires instruction-following Claude excels at
- Speed: 310ms acceptable (async review, not live)
- Cost: $5-10 per contract analysis (high but worth it)
Accuracy improvement: 95% recall of risks vs mini's 60%
```

**Cost-benefit**: 🟢 Best for context-heavy, complex tasks. 3% hallucination is game-changer for agents with many tools.

---

### 4. Gemini 2.0 Flash (The Speed Demon)

**Pricing**: $0.10/M input, $0.40/M output (cheapest input)  
**Latency**: 280ms TTFT ⚡ (fastest)  
**Context**: 1M tokens (10x largest)  
**Throughput**: 185 tokens/sec  

**When to use**:
- ✅ **Ultra-low latency** required (<300ms)
- ✅ **Huge context window** needed (500K+ tokens)
- ✅ Real-time applications (live chat, trading)
- ✅ Cost-sensitive on input tokens

**When NOT to use**:
- ❌ Precision-critical (weaker reasoning than GPT-4o)
- ❌ Function calling (less accurate)
- ❌ Structured output (GPT-4o better)
- ❌ Complex reasoning

**Real agent example**:
```
Agent: Real-time market anomaly detector
Input: 100 stocks × 1000 price points (200K tokens)
Task: Identify anomalies + generate buy/sell signals in <100ms

Why Gemini Flash?
- Latency: 280ms TTFT (only model fast enough)
- Context: 1M supports all historical data in single request
- Cost: $260/month for 1000 QPS (competitive with mini)
- Speed tradeoff: Accuracy 85% vs GPT-4o 95%
  → Acceptable for anomaly detection (false positives OK)
```

**Cost-benefit**: 🔴 Expensive only when speed is non-negotiable. Otherwise mini is better value.

---

### 5. DeepSeek V3.2 (The Disruptor)

**Pricing**: $0.026/M input, $0.39/M output (10x cheaper than V3)  
**Latency**: ~400ms TTFT  
**Context**: 128K tokens  
**Benchmarks**: AIME 96.0% (beats R1's 79.8%)  

**When to use**:
- ✅ Aggressive cost optimization
- ✅ Routing + classification (competitive with mini)
- ✅ Reasoning tasks (surprisingly good for price)
- ✅ Startups / budget constraints

**When NOT to use**:
- ❌ Requires ecosystem lock-in (via Together, Fireworks)
- ❌ Less production-tested than OpenAI/Anthropic
- ❌ Lower community support

**Real agent example**:
```
Agent: Customer support router
Input: Support ticket (500 tokens)
Task: Route to [billing, technical, refund]

Comparison:
- GPT-4o mini: $0.00075 per request, 95% accuracy
- DeepSeek V3.2: $0.00013 per request, 92% accuracy
- Savings: 83% cost reduction

At 1000 QPS (86M requests/month):
- mini: $64,500/month
- DeepSeek: $11,000/month
- Savings: $53,500/month = $642k/year
```

**Cost-benefit**: 🟢 Disruptively cheap. Worth testing for non-critical paths.

---

## Accuracy vs Cost Trade-offs

### Real Data: Document Classification

**Task**: Classify support tickets (refund vs replacement vs shipping)

| Model | Accuracy | Cost/request | Pick when |
|-------|----------|-------------|-----------|
| GPT-4o mini | 92% | $0.0001 | Budget tight, 92% OK |
| DeepSeek V3.2 | 90% | $0.00013 | Aggressive cost optimization |
| GPT-4o | 97% | $0.001 | Accuracy critical |
| Claude | 96% | $0.001 | Need reliability |

**Cost-benefit decision**:
```
92% accuracy → 8% errors = escalation to human (cost: $5 per escalation)
1000 QPS × 86M requests/month × 8% = 6.88M escalations/month
Human cost: $34.4M/month ❌ UNACCEPTABLE

97% accuracy → 3% errors = 2.58M escalations/month
Human cost: $12.9M/month ❌ STILL BAD

Decision: Use routing agent to identify uncertain cases → escalate only low-confidence
1000 QPS: GPT-4o mini flags 20% low-confidence (172M requests)
→ Escalate 172M to human review
Cost: Mini ($6.75k) + Review ($860k) = $866.75k/month

vs sending all to human: $5M/month
Savings: $4.1M/month by using agent
ROI: Invest $6.75k to save $4.1M ✓
```

---

## Common Mistakes

❌ **"I'll just use GPT-4o for everything"**
- 16.7x more expensive than mini
- Overkill for 90% of routing tasks
- Better strategy: mini for 90%, GPT-4o for 10%

❌ **"Bigger model = better agent"**
- Not true. Claude better at long context, GPT-4o at structured output
- Matter: capability for YOUR specific task
- Example: Claude 3% hallucination vs GPT-4o 7% compounds at scale

❌ **"DeepSeek isn't production-ready"**
- It's cheaper and competitive, worth testing
- Not for mission-critical first, but great for non-core paths

❌ **"Latency doesn't matter, we're async"**
- If users wait 2s, they bounce. TTFT is CRITICAL for perceived performance
- Gemini Flash 280ms vs Claude 310ms matters for real-time

---

## Model Selection Flowchart

```
START: Need an agent?

Is task routing/classification?
├─ YES → GPT-4o mini ($750/month at 1000 QPS)
└─ NO → Continue

Is latency critical (<300ms)?
├─ YES → Gemini Flash (280ms TTFT)
└─ NO → Continue

Is context > 50K tokens?
├─ YES → Claude (200K) or Gemini (1M)
└─ NO → Continue

Is reasoning complex (5+ steps)?
├─ YES → GPT-4o or Claude
└─ NO → GPT-4o mini

Do you have $200k+/month budget?
├─ YES → Consider self-hosted Llama (amortize)
└─ NO → Use API model chosen above

DONE. Test accuracy. If <92%, upgrade model.
If cost > budget, downgrade or add caching.
```

---

## Final Rule

**Start cheap, upgrade when it fails.**

```
Deploy with GPT-4o mini
  ↓
Measure: accuracy, latency, cost
  ↓
95%+ accuracy + 500ms latency + profitable?
├─ YES → Keep mini ✓ (Most agents here)
└─ NO → Continue

Accuracy issue? → Upgrade to GPT-4o or Claude
Latency issue? → Switch to Gemini Flash
Cost issue? → Try DeepSeek V3.2 or Llama

Re-measure → Iterate
```

**Most agents run perfectly on GPT-4o mini. Use expensive models only when cheap doesn't work.**

---

## 2025 Pricing Reference

Updated January 2025. Always verify before deploying.

**Cheapest models**:
1. DeepSeek V3.2: $0.026/$0.39
2. Llama 3.3 (Groq): $0.23/$0.40
3. Gemini Flash: $0.10/$0.40

**Best reasoning** ($ per capability):
1. Claude 3.5 Sonnet: 3% hallucination, 200K context
2. GPT-4o: 7% hallucination, 128K context
3. DeepSeek V3: Competitive, cheaper than both

**Best speed**:
1. Gemini 2.0 Flash: 280ms TTFT
2. Llama 3.3: 200ms TTFT (requires setup)
3. GPT-4o mini: 400ms TTFT

**Best context**:
1. Gemini: 1M tokens
2. Claude: 200K tokens
3. GPT-4o: 128K tokens
