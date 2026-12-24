# Glossary

## Core Concepts

**Agent:** Autonomous system that perceives environment, reasons about goals, and takes actions

**Model:** Trained neural network (e.g., LLM) used for reasoning within an agent

**Tool:** External function, API, or system that an agent can invoke to take action

**Instructions:** Prompts, system messages, and constraints that guide agent behavior

**Orchestration:** How an agent manages its decision-making flow and coordinates with other agents

---

## Memory

**Short-term Memory:** Session-based context; holds recent interactions

**Long-term Memory:** Persistent storage across sessions; user preferences, historical decisions

**External Memory:** Knowledge bases, vector databases; enables RAG

**Vector Database:** Database that stores information as numerical embeddings for semantic similarity search

**RAG (Retrieval-Augmented Generation):** Technique of retrieving relevant external data before generating agent response

---

## Orchestration Patterns

**Tool Calling Loop:** Agent decides which tool to use, executes it, observes result, continues

**ReAct:** Alternates explicit reasoning steps with tool actions (Thought → Act → Observe)

**Plan-and-Execute:** Agent creates full plan first, then executes steps sequentially

**Manager-Worker:** Central manager decomposes task and assigns to specialized worker agents

**Decentralized Handoff:** Peer-to-peer agents with no central manager; handoff based on specialization

---

## Safety & Trust

**Guardrail:** Automated safety mechanism that catches risky behavior before it causes harm

**Input Guardrail:** Validation applied before LLM receives input

**Output Guardrail:** Validation applied after LLM generates response

**Tool-use Guardrail:** Validation applied before agent invokes a tool

**Semantic Guardrail:** Checks for unintended consequences, consistency, policy violations

**Contextual Guardrail:** User history checks, domain-specific rules, confidence thresholds

**Human Oversight:** Manual review of agent decisions at pre-approval, post-action, or monitoring stages

**Escalation:** Routing a decision from agent to human for review/approval

---

## Production Challenges

**Inference Latency:** Delay in LLM response time; impacts user experience and cost

**Hallucination:** LLM generating false or inaccurate information

**Memory Consistency:** Ensuring agent doesn't forget or misremember information

**Integration Complexity:** Managing connections with multiple external systems and APIs

**Prompt Injection:** Malicious user input designed to manipulate agent behavior

**Least Privilege:** Principle of giving agent minimum access needed for its tasks

**Audit Logging:** Recording all agent actions for security and debugging

---

## Frameworks

**LangChain:** Framework for building LLM applications with agent executors and tool integration

**LangGraph:** LangChain's component for building agentic workflows as executable graphs

**AutoGen:** Microsoft framework for multi-agent collaboration via dialogue

**CrewAI:** Framework focused on Manager-Worker pattern for agent coordination

---

## Advanced Techniques

**Reflection:** Agent evaluating its own decisions and outputs

**Self-Critique:** Agent reviewing its answer against facts or constraints

**Ensemble Methods:** Multiple agents/models solving same problem; voting on answer

**Confidence Scoring:** Agent outputting confidence level in its response

**Fine-Tuning:** Training model on domain-specific high-quality examples

**Graceful Degradation:** System continues to function (partially) even when components fail

**Circuit Breaker:** Pattern to stop retrying when external system is down

**Mock Testing:** Testing agent with fake external systems before production

---

## Architectures & Patterns

**Modular Design:** System composed of independent, replaceable components

**Abstraction Layer:** Interface that hides complexity of external systems

**Event-Driven:** Agent triggered by events rather than constantly polling

**Synchronous:** Agent waits for all results before proceeding

**Asynchronous:** Agent processes results as they arrive without blocking

**Sandbox/Isolation:** Running agent in restricted environment to limit access

---

## Model Types

**Small Models:** Mistral, Gemma; fast and cheap; good for simple tasks

**Large Models:** GPT-6, Claude Opus; powerful reasoning; slower and expensive

**Specialized Models:** Trained for specific domains (e.g., domain-specific sentiment classifier)

**Ensemble:** Combination of multiple models voting on output

---

## Common Abbreviations

- **LLM:** Large Language Model
- **RAG:** Retrieval-Augmented Generation
- **API:** Application Programming Interface
- **STT:** Speech-to-Text
- **OCR:** Optical Character Recognition
- **RL:** Reinforcement Learning
- **ML:** Machine Learning
- **PII:** Personally Identifiable Information
- **DoS:** Denial of Service
