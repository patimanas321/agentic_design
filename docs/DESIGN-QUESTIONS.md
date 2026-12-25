# Agent Design Questions: 10 Real-World Scenarios

Each question follows the 6-phase methodology:
1. Ask/Question
2. Clarifying Questions  
3. Requirements (Functional/Technical)
4. The Plan (Workflow/Agent/Hybrid)
5. LLD (Low-Level Design)
6. HLD (High-Level Design)

---

## Q1: Customer Support Router ✅ DONE

**Problem**: Incoming support tickets need to be triaged, some auto-resolved via FAQ, some routed to teams, some need escalation.

**Type**: HYBRID (Workflow backbone + Agent reasoning)

**Key Requirements**:
- Parse multi-channel tickets (email, chat, forms)
- Classify intent into 15-20 categories
- FAQ matching and auto-resolution
- Route to appropriate team
- Handle edge cases (refund disputes, escalations)
- Auto-approve in-policy refunds up to $200; exceptions go to a human

**Where**: [`designs/Q1-CUSTOMER-SUPPORT-ROUTER.md`](../designs/Q1-CUSTOMER-SUPPORT-ROUTER.md)

---

## Q2: Help Desk Agent (Internal Support)

**Problem**: Company employees need IT support (password resets, software requests, hardware issues). Currently handled by help desk team, response time is slow.

**Goal**: Reduce response time for common issues, auto-resolve 40%+ of tickets, escalate complex issues.

**Key Decisions Needed**:
- Workflow vs Agent vs Hybrid?
- What counts as "auto-resolvable"?
- How to handle sensitive requests (permissions, access)?
- Integration with identity management system?

**Where**: [`designs/Q2-HELP-DESK-AGENT.md`](../designs/Q2-HELP-DESK-AGENT.md)

---

## Q3: Document Processing Agent

**Problem**: Company receives 1000s of documents (contracts, invoices, forms, reports) daily. Currently manually processed.

**Goal**: Extract key information, classify documents, route to relevant departments, flag anomalies.

**Key Decisions Needed**:
- Structured extraction (workflow) vs flexible understanding (agent)?
- How to handle format variations?
- When to flag for human review?
- OCR + AI pipeline?

**Where**: [`designs/Q3-DOCUMENT-PROCESSING.md`](../designs/Q3-DOCUMENT-PROCESSING.md)

---

## Q4: Data Analysis Agent

**Problem**: Business teams need to analyze data, run queries, create visualizations. Currently requires data engineering support.

**Goal**: Natural language interface to data warehouse. User asks questions, agent returns answers with charts.

**Key Decisions Needed**:
- SQL generation (workflow rules) vs semantic understanding (agent)?
- How to prevent SQL injection / data leakage?
- Handling ambiguous questions?
- Caching expensive queries?

**Start Here**: Create `designs/Q4-DATA-ANALYSIS.md`

---

## Q5: Search & Retrieval Agent

**Problem**: Company has 10M+ documents/articles. Keyword search is insufficient. Users need semantic search with ranking.

**Goal**: Find most relevant documents across repositories using semantic understanding.

**Key Decisions Needed**:
- Vector DB + embedding model selection?
- Reranking workflow?
- Personalization based on user role?
- Freshness of search index?

**Start Here**: Create `designs/Q5-SEARCH-RETRIEVAL.md`

---

## Q6: Code Review Agent

**Problem**: Pull requests need review for bugs, style, security issues. Human reviewers are bottleneck.

**Goal**: Automated first-pass review, flag high-priority issues, reduce review time.

**Key Decisions Needed**:
- What can be automated (style, obvious bugs) vs needs human (architecture)?
- Dangerous patterns to catch (SQL injection, hardcoded secrets)?
- How much context needed (repo history, tests)?
- False positive tolerance?

**Start Here**: Create `designs/Q6-CODE-REVIEW.md`

---

## Q7: Multi-Agent Collaboration System

**Problem**: Complex tasks (e.g., customer complaint) need multiple agents: sentiment analysis → routing → resolution → follow-up. How do agents coordinate?

**Goal**: Design system where agents hand off work, maintain context, escalate intelligently.

**Key Decisions Needed**:
- State management across agents?
- Hand-off protocol?
- Conflict resolution if agents disagree?
- Latency budget for multi-agent chains?

**Start Here**: Create `designs/Q7-MULTI-AGENT.md`

---

## Q8: Financial Advisory Agent

**Problem**: Customers want personalized investment advice. Can't scale human advisors.

**Goal**: AI agent that understands customer profile, financial goals, risk tolerance, and recommends portfolio.

**Key Decisions Needed**:
- Compliance & regulations (can AI give financial advice)?
- When must human advisor review before sending?
- Sensitive data handling (account balances, SSN)?
- Accuracy vs safety trade-off?

**Start Here**: Create `designs/Q8-FINANCIAL-ADVISORY.md`

---

## Q9: Copilot Assistant (IDE Integration)

**Problem**: Developers need context-aware code suggestions, explanations, documentation while coding.

**Goal**: Real-time agent in IDE that understands codebase and provides intelligent completions/explanations.

**Key Decisions Needed**:
- Latency budget (must be < 500ms for IDE feel)?
- Context window (how much of codebase to analyze)?
- Local vs remote inference?
- Privacy (sending code to cloud?)?

**Start Here**: Create `designs/Q9-COPILOT-ASSISTANT.md`

---

## Q10: Testing Agent

**Problem**: Writing test cases is tedious. Developers want auto-generated tests.

**Goal**: Given function/API, generate comprehensive test cases covering edge cases, happy path, error cases.

**Key Decisions Needed**:
- Workflow (enumerate cases) vs agent (understand logic)?
- Coverage metric (aim for X% coverage)?
- When to run tests (pre-commit, CI)?
- Handling flaky tests?

**Start Here**: Create `designs/Q10-TESTING-AGENT.md`

---

## Progress Tracker

| Q | Name | Status | Link |
|---|------|--------|------|
| Q1 | Customer Support Router | ✅ DONE | [Q1](../designs/Q1-CUSTOMER-SUPPORT-ROUTER.md) |
| Q2 | Help Desk Agent | 📝 IN REVIEW | [Q2](../designs/Q2-HELP-DESK-AGENT.md) |
| Q3 | Document Processing | 📝 IN REVIEW | [Q3](../designs/Q3-DOCUMENT-PROCESSING.md) |
| Q4 | Data Analysis | ⏳ PENDING | - |
| Q5 | Search & Retrieval | ⏳ PENDING | - |
| Q6 | Code Review | ⏳ PENDING | - |
| Q7 | Multi-Agent Collaboration | ⏳ PENDING | - |
| Q8 | Financial Advisory | ⏳ PENDING | - |
| Q9 | Copilot Assistant | ⏳ PENDING | - |
| Q10 | Testing Agent | ⏳ PENDING | - |
