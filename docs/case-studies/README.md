# Case Studies in Agentic System Design

Deep dives into real-world multi-agent systems. Each case study demonstrates specific patterns, challenges, and solutions that can be applied to other domains.

## 📚 Case Studies

### **MACRS: Multi-Agent Conversational Recommender System**
Learn how to balance fluency with strategic control through role specialization, centralized planning, and adaptive reflection.

**Best for**: Understanding multi-agent coordination in conversational systems
**Read time**: ~25 minutes
[→ Go to MACRS →](macrs/)

### **Eureka: Automating Reward Design with Coding LLMs**
Discover how to build fully autonomous systems that generate and refine code iteratively, without human examples or templates.

**Best for**: Understanding code generation, evolutionary search, self-improvement loops
**Read time**: ~30 minutes
[→ Go to Eureka →](eureka/)

---

## 🔄 Shared Patterns Across Case Studies

### Pattern 1: Specialization Through Role-Based Agents
- **MACRS**: Asking agent, recommending agent, chit-chatting agent
- **Eureka**: Coding LLM, GPU simulator, reflection module
- **Principle**: Each component excels at its specific task; together they're more capable than any single system

### Pattern 2: Explicit Planning & Coordination
- **MACRS**: Central planner decides which agent responds
- **Eureka**: Evolutionary search orchestrates candidate generation and selection
- **Principle**: Strategic reasoning beats reactive generation; plan → execute → evaluate → refine

### Pattern 3: Feedback-Aware Reflection
- **MACRS**: Information-level (what user wants) + strategy-level (how to respond) reflection
- **Eureka**: Reward reflection breaks down component performance into actionable feedback
- **Principle**: Agents that understand their own outputs can improve intelligently

### Pattern 4: Tool Augmentation
- **MACRS**: Relies on dialogue state and user profile as external memory
- **Eureka**: Leverages GPU-accelerated Isaac Gym simulator for 1000x speedup
- **Principle**: Specialized tools solve specific problems efficiently; integrate them into agent loops

### Pattern 5: Iterative Self-Improvement
- **MACRS**: Learns from user behavior in real-time within a conversation
- **Eureka**: Learns from fitness scores across iterations
- **Principle**: Systems that improve autonomously require minimal human intervention at scale

---

## 🎯 Choosing a Case Study

**Start with MACRS if you want to:**
- Understand multi-agent orchestration
- Design systems with clear roles and responsibilities
- Learn about dialogue systems and user adaptation
- See how reflection improves real-time interactions

**Start with Eureka if you want to:**
- Understand code generation and self-improvement
- See how evolutionary search optimizes complex tasks
- Learn about tool augmentation and GPU acceleration
- Explore how agents can automate expert-level work

**Read both if you want to:**
- Grasp the fundamental principles of agentic design
- See different architectural approaches to similar problems
- Build a mental model of how to design agents for any domain
- Prepare for in-depth interviews on agentic systems

---

## 📊 Comparative Summary

| Aspect | MACRS | Eureka |
|--------|-------|--------|
| **Domain** | Dialogue/recommendations | Reinforcement learning |
| **Core challenge** | Fluency vs. control | Reward design bottleneck |
| **Key innovation** | Multi-agent coordination | Zero-shot code generation + evolutionary search |
| **Reflection type** | User feedback-aware | Performance-driven (component-level) |
| **Self-improvement** | Real-time, in-conversation | Iterative, across epochs |
| **Tool integration** | Dialogue history/user profile | GPU simulator |
| **Team size** | 5 agents (3 responders + planner + reflection) | 4 components (LLM + simulator + reflection + selection) |

---

## 🚀 Applying Patterns to Your Domain

After reading these case studies, ask yourself:

1. **What are the competing goals** my system must balance? (MACRS: fluency vs. control; Eureka: automation vs. optimality)
2. **Should I use multiple agents or one?** (Multi-agent if goals conflict; single-agent if one clear task)
3. **What feedback mechanisms do I need?** (MACRS: user signals; Eureka: fitness scores + component analysis)
4. **Which external tools could accelerate my system?** (MACRS: dialogue state; Eureka: GPU simulation)
5. **How should the system improve over time?** (Real-time like MACRS? Iterative like Eureka?)

These questions, grounded in real examples, will guide your own agentic design.
