# Module 4: Interview Design — 10 Agent Design Problems

**Master the 10 most common AI agent design interview questions asked by top tech companies.**

---

## 🎯 What This Module Is

This is **not theoretical**. These are the exact questions interviewers ask at:
- **Atlassian** (Rovo agent platform)
- **Google** (DeepMind, Cloud AI)
- **Meta** (Llama ecosystem)
- **OpenAI** (agent research)
- **Anthropic** (agent patterns)
- **Stripe, Shopify, Intercom** (customer-facing agents)
- **Financial firms** (advisory agents)

---

## 🏆 Top 10 Design Questions

### **Learn in This Order** (Easy → Hard):

| # | Question | Companies | Key Topics | Time |
|---|----------|-----------|------------|------|
| **Q1** | Customer Support Agent | Atlassian, Intercom | Tools, guardrails, escalation | 60m |
| **Q10** | Help Desk Agent | Under Armour, Microsoft | Routing, hand-off strategy | 60m |
| **Q2** | Document Processing | Thomson Reuters | Multi-modal, hallucination | 60m |
| **Q9** | Data Analysis | Databricks, Snowflake | Code generation, safety | 60m |
| **Q6** | Search/Retrieval | Google, Atlassian | Scale, permissions, latency | 60m |
| **Q3** | Code Review | GitHub, GitLab | Safety-critical, evaluation | 60m |
| **Q4** | Multi-Agent Collaboration | OpenAI, Anthropic | Orchestration, state | 60m |
| **Q5** | Financial Advisory | Fidelity, Morgan Stanley | Regulation, risk, transparency | 60m |
| **Q7** | Copilot/Knowledge Worker | Microsoft, Google | Context, continuity, learning | 60m |
| **Q8** | Autonomous Testing | Datadog, Sauce Labs | UI exploration, adaptation | 60m |

**Total**: ~600 minutes (10 hours) of deep learning

---

## 📖 Files in This Module

| # | Question | File | Focus Area |
|---|----------|------|-----------|
| **00** | Overview & Framework | INTERVIEW-DESIGN-QUESTIONS.md | All 10 Qs, methodology, traps |
| **Q1** | Customer Support Agent | DESIGN-Q1-CUSTOMER-SUPPORT.md | *Complete walkthrough* |
| **Q2** | Document Processing | (Coming) | Multi-modal, hallucination |
| **Q3** | Code Review | (Coming) | Safety-critical systems |
| **Q4** | Multi-Agent Collaboration | (Coming) | Orchestration patterns |
| **Q5** | Financial Advisory | (Coming) | Regulated industries |
| **Q6** | Search/Retrieval | (Coming) | Scale & permissions |
| **Q7** | Copilot | (Coming) | Context & learning |
| **Q8** | Autonomous Testing | (Coming) | Adaptive systems |
| **Q9** | Data Analysis | (Coming) | Code generation |
| **Q10** | Help Desk | (Coming) | Routing & strategy |

---

## 🎓 Learning Path

### **Step 1: Read the Overview** (20 min)
Start with **INTERVIEW-DESIGN-QUESTIONS.md**:
- Understand the 8-phase framework
- See all 10 questions
- Identify common traps
- Learn the winning approach

### **Step 2: Study Q1 Completely** (90 min)
Dive deep into **DESIGN-Q1-CUSTOMER-SUPPORT.md**:
- Phase 1: Clarifying questions (what to ask)
- Phase 2: Workflow vs. agent decision
- Phase 3: System architecture (diagrams)
- Phase 4: Tool design (7 specific tools)
- Phase 5: Guardrails & safety (4-layer model)
- Phase 6: Error handling & edge cases
- Phase 7: Evaluation metrics (3 levels)
- Phase 8: Improvements & removals

### **Step 3: Design Q10 Yourself** (60 min)
Now that you understand the framework, design Help Desk Agent:
- Clarify the scenario
- Decide workflow vs. agent
- Sketch architecture
- Define tools
- Explain guardrails
- Compare to Q1 approach

### **Step 4: Work Through Q2-Q9** (5-6 hours)
Study each design as we release them, following the same 8-phase framework.

---

## 🔥 Why These 10?

**Research-backed selection from real interviews:**
- Covers all major design dimensions (tools, state, evaluation, safety)
- Tests both breadth (different domains) and depth (trade-offs)
- Includes easy/medium/hard difficulty levels
- Spans the agentic spectrum (workflow → hybrid → autonomous)
- Covers regulated + unregulated industries

---

## 🎯 The 8-Phase Framework (Used in ALL Designs)

Every agent design follows this structure:

```
Phase 1 (5 min):  Clarifying Questions
                  ↓ Understand requirements, constraints, scale

Phase 2 (5 min):  Workflow vs. Agent Decision
                  ↓ Determine the right architectural approach

Phase 3 (15 min): Architecture & Components
                  ↓ Sketch system, flow, all major pieces

Phase 4 (10 min): Deep Dive 1 — Tool Design
                  ↓ Define specific tools with parameters, errors

Phase 5 (10 min): Deep Dive 2 — Guardrails & Safety
                  ↓ Design multi-layer safety mechanisms

Phase 6 (10 min): Error Handling & Edge Cases
                  ↓ Handle failures gracefully, prevent catastrophes

Phase 7 (10 min): Evaluation & Metrics
                  ↓ Measure success at three levels

Phase 8 (5 min):  What You'd Improve & Remove
                  ↓ Show thinking beyond current design
```

**Apply this to all 10 questions.** It's the interview gold standard.

---

## 🔍 Q1 Deep Dive Summary

**Customer Support Agent** (the template):

**Clarifying Questions Asked**:
- 10,000 customers/day, 500 concurrent
- English only, mobile + web
- Max $200 refund, 30-day return window
- Real-time order DB, hourly inventory

**Decision**: Hybrid workflow + agent
- Workflow backbone (known happy path)
- Agent for decision-making (escalate when unsure)

**Components**: 7 pieces
1. Input guardrails (jailbreak detection)
2. Classifier agent (understand intent)
3. Policy service (deterministic rules)
4. Tool router (which action to take?)
5. Output guardrails (fact-check responses)
6. Executor (do the action)
7. Escalator (hand to human)

**7 Tools**:
1. `get_order` - Retrieve order details
2. `check_policy` - Verify eligibility
3. `process_refund` - Issue refund (max $200)
4. `create_return` - Generate return label
5. `get_customer` - Basic customer info
6. `update_address` - Change shipping (before dispatch only)
7. `escalate_to_human` - Hand off to agent

**4-Layer Safety**:
1. **Input**: Reject jailbreaks, out-of-scope requests
2. **Policy**: Deterministic checks (can't refund $5000)
3. **Output**: Fact-check, mask PII, confirm actions
4. **Action**: Idempotency keys (no double-refunds)

**Metrics**:
- Operational: Latency p95 < 1.5s, error rate < 1%
- Offline: LLM-as-judge evaluation on test set
- Business: First-contact resolution > 70%, satisfaction > 4.5/5

---

## 🎓 Interview Prep Strategy

### **Before the Interview**:
1. ✅ Read INTERVIEW-DESIGN-QUESTIONS.md (understand framework)
2. ✅ Study DESIGN-Q1-CUSTOMER-SUPPORT.md (master the pattern)
3. ✅ Design Q10 (Help Desk) on paper (practice)
4. ✅ Sketch Q6 (Search) architecture (stretch)

### **During the Interview** (60 min):
1. **Ask clarifying questions** (5 min) - Don't assume!
2. **Decide workflow vs. agent** (5 min) - State your reasoning
3. **Draw architecture** (15 min) - Boxes and flows
4. **Define tools** (10 min) - Specific, not generic
5. **Explain guardrails** (10 min) - Multi-layer safety
6. **Handle errors** (10 min) - Failure modes
7. **Define metrics** (5 min) - How you measure success
8. **Show evolution** (5 min) - What's next? What to cut?

### **After the Interview**:
- Explain how your design maps to modules 1-3 (Fundamentals, Trustworthiness, Multi-Agent)
- Discuss trade-offs (cost vs. quality, autonomy vs. safety)
- Ask clarifying questions about their system

---

## 🚀 What You'll Learn

By the end of this module, you can:

✅ **Design any agent in 60 minutes**
- Use the 8-phase framework
- Apply it to new, unseen scenarios

✅ **Ask the right clarifying questions**
- Understand requirements before designing
- Identify constraints and trade-offs

✅ **Make architecture decisions with confidence**
- Workflow vs. agent vs. hybrid
- Multi-agent vs. single agent

✅ **Design tools that actually work**
- Specific parameters (not "call a tool")
- Error handling for each tool
- Idempotency to prevent catastrophes

✅ **Build multi-layer safety**
- Input validation (jailbreak detection)
- Policy enforcement (deterministic rules)
- Output validation (fact-checking)
- Action verification (idempotency)

✅ **Define evaluation strategies**
- Real-time metrics (operational)
- Offline evaluation (quality)
- Business metrics (impact)

✅ **Show understanding of production**
- Cost awareness (token budgets)
- Scalability (QPS, concurrency)
- Monitoring (Application Insights, traces)
- Governance (permissions, audit trails)

---

## 🔥 Common Interview Traps (Don't Fall In!)

1. ❌ **Jumping to agents too fast**
   - ✅ Ask: "Can this be a workflow?"
   - ✅ Agents cost more, are less predictable

2. ❌ **Vague tool definitions**
   - ✅ Define every parameter (not "tools in general")
   - ✅ Specify return types and errors

3. ❌ **Forgetting guardrails**
   - ✅ Every production agent needs 4+ layers of safety
   - ✅ Policy > LLM judgment always

4. ❌ **No evaluation plan**
   - ✅ Be concrete (metrics, thresholds, baselines)
   - ✅ Measure safety first, quality second

5. ❌ **Vague escalation**
   - ✅ When exactly does the agent hand off?
   - ✅ What context does human get?

6. ❌ **Missing edge cases**
   - ✅ What if the tool fails?
   - ✅ What if data is stale?
   - ✅ What if the user is hostile?

7. ❌ **Hallucination hand-waving**
   - ✅ It's a real problem; don't ignore it
   - ✅ Specific mitigations (retrieval, fact-checking)

8. ❌ **Ignoring cost**
   - ✅ Token budgets matter at scale
   - ✅ Discuss cost tradeoffs

---

## ✅ Winning Approach (Always)

**Start with**:
1. **Clarifying questions** (ask, don't assume)
2. **Workflow vs. agent** (make explicit trade-offs)
3. **Tool design first** (before architecture)
4. **Guardrails everywhere** (input → process → output)
5. **Clear escalation** (when does human take over?)
6. **Defined metrics** (how do you measure success?)
7. **Production awareness** (cost, scale, monitoring)
8. **Show your thinking** (why these choices?)

---

## 🎯 Ready to Master Agent Design?

1. **Start**: Read `INTERVIEW-DESIGN-QUESTIONS.md` (20 min)
2. **Deep Dive**: Study `DESIGN-Q1-CUSTOMER-SUPPORT.md` (90 min)
3. **Practice**: Design Q10 on paper (60 min)
4. **Advance**: Work through Q2-Q9 as we release them

**You'll be ready for any agent design interview.** 🚀

---

## 📚 Connection to Other Modules

This module combines everything from Modules 1-3:

- **Module 1 (Fundamentals)**: ReAct loop, tools, memory, architecture
- **Module 2 (Trustworthiness)**: Safety, guardrails, oversight, evaluation
- **Module 3 (Multi-Agent Systems)**: Orchestration, coordination, state

Each design question applies multiple concepts from those modules.

---

**Next**: Read [INTERVIEW-DESIGN-QUESTIONS.md](./INTERVIEW-DESIGN-QUESTIONS.md) for the full framework →
