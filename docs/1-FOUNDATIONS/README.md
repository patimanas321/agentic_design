# Module 1: Fundamentals

**Master the core concepts of AI agents—everything you need to understand how agents think, decide, and act.**

> **Important**: This course uses **MAF (Microsoft Agent Framework) hosted in Azure AI Foundry**, which provides enterprise-grade memory, multi-user isolation, and production-ready features.

## 📚 What You'll Learn

This module covers the foundational concepts that every agent interview will test:
- What AI agents are and why they matter
- The ReAct loop (the most common interview question)
- Agent architecture and components
- **Memory management in MAF + AI Foundry** (critical for production agents)
- Orchestration patterns for single and multi-agent systems
- Design strategies, patterns, and anti-patterns

## 📖 Files in This Module

| # | Topic | Description |
|---|-------|-------------|
| 1 | **Agent Fundamentals** | What are AI agents? Components, design principles |
| 2 | **ReAct Loop** | The core decision cycle (Reasoning + Acting) |
| 3 | **Agent Architecture** | Components: perception, reasoning, action, evaluation |
| 4 | **Azure Services for Agents** | 🆕 Azure AI Search (Foundry IQ), Azure AI Foundry, Cognitive Services, Azure OpenAI |
| 5 | **Orchestration Patterns** | Coordinating single and multiple agents |
| 6 | **Design Strategies** | Patterns, challenges, anti-patterns, best practices |
| 7 | **Memory Management** | 🆕 Memory in MAF + Azure AI Foundry (3 types, examples, Foundry APIs) |
| 8 | **Tools** | 🆕 Local tools, MCP servers, Stdio/HTTP protocols, FAST MCP |
| 9 | **Skills** | 🆕 Reusable behavioral guidance (SKILL.md format, versioning, 3 deployment modes) |
| 10 | **Knowledge & RAG** | 🆕 Ground agents in data (Foundry IQ, agentic RAG, citations, grounding) |
| 11 | **Prompt Engineering** | 🆕 Structuring prompts for agents, tool descriptions, testing |
| 12 | **Context Engineering** | 🆕 What agents see (retrieval, ordering, token budgets, security) |
| 13 | **Semantic Caching** | 🆕 Reuse answers to similar questions (Azure Managed Redis, API Management) |
| 14 | **Model Routing** | 🆕 Send each request to the right model (Foundry Model Router) |
| 15 | **RAG in Depth** | 🆕 Chunking, hybrid search, reranking, document permissions |
| 16 | **Structured Output** | 🆕 Get results your code can use, and check them |
| 17 | **Streaming & Speed** | 🆕 Make an agent feel fast and be fast |

## 🎯 Learning Path

**Start here** if you're new to agents:
1. Read `01-agent-fundamentals.md` - Understand what agents are
2. Read `02-react-loop.md` - The most important pattern
3. Read `03-agent-architecture.md` - How agents are built
4. Read `04b-azure-services-for-agents.md` - 🆕 Real Azure services for production
5. Read `04-orchestration-patterns.md` - How to structure systems
6. Read `05-design-strategies.md` - Patterns and best practices
7. Read `06-MEMORY.md` - 🆕 Memory systems (critical for production)
8. Read `07-TOOLS.md` - 🆕 Tools and MCP servers
9. Read `08-SKILLS.md` - 🆕 Reusable behavioral guidance (Foundry-specific)
10. Read `09-KNOWLEDGE-AND-RAG.md` - 🆕 Grounding agents in data
11. Read `10-PROMPT-ENGINEERING.md` - 🆕 Effective prompt design
12. Read `11-CONTEXT-ENGINEERING.md` - 🆕 Context design and optimization
13. Read `12-SEMANTIC-CACHING.md` - 🆕 Reuse answers to repeated questions
14. Read `13-MODEL-ROUTING.md` - 🆕 Pick the right model for each request
15. Read `14-RAG-IN-DEPTH.md` - 🆕 Make search and answers reliable
16. Read `15-STRUCTURED-OUTPUT.md` - 🆕 Answers your code can trust
17. Read `16-STREAMING-AND-SPEED.md` - 🆕 Cut waiting time

**Time**: 7-8 hours | **Difficulty**: Beginner to Intermediate

## 🔑 Key Concepts You'll Master

✅ Agent definition and components
✅ Perception → Reasoning → Action cycle
✅ **Azure AI Foundry Memory Types** (Chat Summary, User Profile, Procedural Memory)
✅ **Azure AI Foundry Memory Stores** (persistent, per-user isolated)
✅ **Memory Search Tool** (how agents use memories)
✅ **Tools and MCP** (Local tools, Stdio/HTTP protocols, FAST MCP)
✅ **Skills** (Reusable guidance, SKILL.md format, versioning, 3 deployment modes)
✅ **Knowledge & RAG** (Grounding in data, Foundry IQ, agentic retrieval, citations)
✅ **Tool descriptions** (critical for agent behavior)
✅ **Prompt engineering for agents** (structure, testing, iteration)
✅ **Context engineering** (what agents see, retrieval, security, optimization)
✅ Evaluation and feedback loops
✅ Single-agent vs multi-agent patterns
✅ Agent design anti-patterns
✅ Common pitfalls and how to avoid them

## 🎓 Interview Prep

**Common interview questions from this module:**
1. "What is an AI agent?" - See `01-agent-fundamentals.md`
2. "Explain the ReAct loop" - See `02-react-loop.md`
3. "How would you design an agent?" - See `03-agent-architecture.md`
4. "What Azure services would you use to build an agent?" - See `04b-azure-services-for-agents.md` 🆕
5. "How does Azure AI Search help with RAG?" - See `04b-azure-services-for-agents.md` 🆕
6. "Design a customer support agent using Azure services" - See `04b-azure-services-for-agents.md` 🆕
7. "What's the difference between classic RAG and agentic retrieval?" - See `04b-azure-services-for-agents.md` 🆕
8. "When would you use Prompt Agent vs Hosted Agent in Foundry?" - See `04b-azure-services-for-agents.md` 🆕
9. "How do you scale agents?" - See `04-orchestration-patterns.md`
10. "What patterns do you use?" - See `05-design-strategies.md`
11. "How does memory work in production agents?" - See `06-MEMORY.md` 🆕
12. "How do you handle multi-user memory isolation?" - See `06-MEMORY.md` 🆕
13. "What are MCP servers? When do you use them?" - See `07-TOOLS.md` 🆕
14. "What are Skills? How do they differ from Tools?" - See `08-SKILLS.md` 🆕
15. "How do you version and deploy Skills in Foundry?" - See `08-SKILLS.md` 🆕
16. "What is RAG? How does it prevent hallucinations?" - See `09-KNOWLEDGE-AND-RAG.md` 🆕
17. "What is agentic RAG vs traditional RAG?" - See `09-KNOWLEDGE-AND-RAG.md` 🆕
18. "How do you write effective agent prompts?" - See `10-PROMPT-ENGINEERING.md` 🆕
19. "How do tool descriptions affect agent behavior?" - See `10-PROMPT-ENGINEERING.md` 🆕
20. "What is context engineering? How is it different from prompt engineering?" - See `11-CONTEXT-ENGINEERING.md` 🆕
21. "How do you optimize context for long conversations?" - See `11-CONTEXT-ENGINEERING.md` 🆕
22. "How do you prevent prompt injection in agents?" - See `11-CONTEXT-ENGINEERING.md` 🆕
23. "How do you handle many users asking the same question?" - See `12-SEMANTIC-CACHING.md` 🆕
24. "How do you choose which model to use?" - See `13-MODEL-ROUTING.md` 🆕
25. "The answer is wrong. Is it the search or the model?" - See `14-RAG-IN-DEPTH.md` 🆕
26. "How does your code trust what the model returns?" - See `15-STRUCTURED-OUTPUT.md` 🆕
27. "It takes 20 seconds. What do you do?" - See `16-STREAMING-AND-SPEED.md` 🆕

## 💡 After This Module

You'll be able to:
- Explain agents clearly to non-technical people
- Design a basic agent architecture
- Understand trade-offs in agent design
- Discuss patterns and anti-patterns
- Handle questions about scaling and orchestration
- **Explain memory management in production systems** 🆕
- **Implement memory-aware agents using Foundry** 🆕
- **Handle multi-user isolation and privacy** 🆕
- **Design and deploy reusable Skills in Foundry** 🆕
- **Ground agents in real data using Foundry IQ and RAG** 🆕
- **Explain agentic RAG and when to use it** 🆕

---

**Next Step**: Continue to [Module 2: Trustworthiness](../2-PRODUCTION/README.md) for safety and guardrails
