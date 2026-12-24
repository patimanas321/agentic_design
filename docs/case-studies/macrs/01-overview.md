# MACRS: Multi-Agent Conversational Recommender System

## Problem Space: Goal-Directed Dialogue in CRS

### Why This Matters
- Conversational recommenders are replacing traditional interfaces (sliders, forms, static suggestions)
- Users interact via natural dialogue for personalized recommendations
- Challenge: balancing **fluency** (natural language) with **control** (goal achievement)

### The LLM-Only Flaw
- **LLMs are fluent** but lack:
  - Explicit planning mechanisms
  - Robust state management over extended conversations
  - Consistent strategy for reaching goals

| Approach | Strengths | Weaknesses |
|----------|-----------|-----------|
| **Traditional CRS** | Goal-oriented, structured | Rigid, low adaptability |
| **LLM-only CRS** | Fluent, flexible | Poor control, inconsistent planning |

### Core Challenge
CRS must simultaneously:
- Gather preference data
- Find relevant recommendations
- Present persuasively
- Keep user engaged

## Why Multi-Agent Architecture?

### Design Dilemma
**Single Agent**: Feed entire dialogue to one LLM → simpler but brittle at scale
**Multi-Agent**: Distribute roles to specialists → complex orchestration but robust and modular

### MACRS Chose Multi-Agent Because:
- **Decomposition principle**: Break complex tasks into specialized roles
- **Manageability**: Easier to debug, test, and modify individual agents
- **Robustness**: Specialized agents handle edge cases better
- **Strategic control**: Central planner ensures progress toward goals

### Single-Agent vs. Multi-Agent Comparison

| Feature | Single-Agent LLM | Multi-Agent MACRS |
|---------|------------------|-------------------|
| Fluency | ✅ | ✅ |
| Modular roles | ❌ | ✅ |
| Explicit strategy | ❌ | ✅ |
| Memory separation | ❌ | ✅ |
| Debugging ease | ❌ | ✅ |

## Design Goals for MACRS

**Switch conversation styles**
- Ask questions → Recommend → Chat naturally
- Blend all three naturally

**Learn from behavior**
- Implicit signals matter (skipped items, browsing patterns)
- Adjust strategy mid-conversation

**Decide what to say**
- Coordinate competing goals between agents
- Choose the optimal next move

**Remember what matters**
- Maintain persistent user preferences
- Reference past interactions

**Keep on track**
- Guide conversation toward recommendation goal
- Make measurable progress per turn

## MACRS System Architecture

### Two Core Modules

**1. Multi-Agent Act Planning Framework**
- Determines best conversational act at each turn
- Specialized agents collaborate to generate and select responses
- Controls dialogue flow toward goals

**2. User Feedback-Aware Reflection Mechanism**
- Learns and adapts based on user interactions
- Continually refines strategy
- Real-time optimization during conversation

### The Improvement Cycle

```
Planning → Response → User Feedback → Reflection → Updated Strategy
   ↑                                                      ↓
   └──────────────────────────────────────────────────────
```

**Result**: Dialogue adapted to real-world outcomes, not static rules
