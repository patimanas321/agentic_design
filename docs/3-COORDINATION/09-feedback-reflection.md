# Module 3.3: 🔄 Feedback and Reflection

## 🎯 Why Feedback Matters

**Agents that never get feedback stagnate.** They repeat mistakes, miss improvements, and don't adapt to changing circumstances. Effective feedback mechanisms are what transform good agents into great ones.

> **Feedback Purpose**: Tells agents when they made mistakes, provides examples of what good looks like, reveals failure patterns, and enables continuous improvement.

---

## 📊 Types of Feedback

| Feedback Type | Collection | Pros | Cons |
|---|---|---|---|
| **Explicit** | Direct user rating/comment | Clear, direct signal | Requires user effort |
| **Implicit** | Inferred from user behavior | Passive, abundant | Signals can be noisy |
| **Comparative** | User compares two options | Directly teaches preferences | Need multiple examples |
| **Outcome** | Observe results after action | Ground truth | Delayed feedback |

---

## 🧠 Reflection Mechanisms

**Reflection** is when agents think about their performance and identify improvements. It's the bridge between feedback and actual improvement:

| Reflection Level | Focus | Example |
|---|---|---|
| **Simple** | What went wrong? | "I recommended $700 item when user needed under $500" |
| **Causal** | Why did it go wrong? | "I didn't ask about budget early enough" |
| **Counterfactual** | What if I'd done differently? | "If I'd asked about priorities, would I rank differently?" |
| **Meta** | Is this a system-level issue? | "Third failure this week—my clarification strategy is weak" |

---

```python
import asyncio
from typing import Dict, Any, Optional
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient

class FeedbackCollector:
    def __init__(self) -> None:
        self.feedback_buffer: list = []
    
    def collect_explicit(self, item_id: str, rating: int, comment: str = "") -> None:
        """User provides explicit rating (1-5)."""
        feedback = {
            "type": "explicit",
            "item_id": item_id,
            "rating": rating,
            "comment": comment,
        }
        self.feedback_buffer.append(feedback)
    
    def collect_implicit(self, action: str, item_id: str) -> None:
        """Infer feedback from user action."""
        strength_map = {
            "click": 1,
            "share": 2,
            "purchase": 3,
            "ignore": -1,
            "skip": -1
        }
        
        feedback = {
            "type": "implicit",
            "item_id": item_id,
            "action": action,
            "rating": strength_map.get(action, 0),
        }
        self.feedback_buffer.append(feedback)
    
    def collect_comparative(self, item_a_id: str, item_b_id: str, preferred: str, reason: str = "") -> None:
        """User compares two items."""
        feedback = {
            "type": "comparative",
            "items": [item_a_id, item_b_id],
            "preferred": preferred,
            "reason": reason,
        }
        self.feedback_buffer.append(feedback)
    
    def collect_outcome(self, item_id: str, outcome: Dict[str, Any]) -> None:
        """Observe outcome after action."""
        feedback = {
            "type": "outcome",
            "item_id": item_id,
            "outcome": outcome.get("status", "unknown"),
            "details": outcome.get("details", ""),
        }
        self.feedback_buffer.append(feedback)
    
    def get_aggregated_feedback(self, item_id: str) -> Dict[str, Any]:
        """Combine all feedback for an item."""
        relevant = [f for f in self.feedback_buffer if f.get("item_id") == item_id]
        
        ratings = [f["rating"] for f in relevant if "rating" in f]
        avg_rating = sum(ratings) / len(ratings) if ratings else None
        
        return {
            "item_id": item_id,
            "avg_rating": avg_rating,
            "count": len(relevant),
            "distribution": self._categorize(relevant)
        }
    
    def _categorize(self, feedback_list: list) -> Dict[str, int]:
        """Categorize feedback by type."""
        counts: Dict[str, int] = {}
        for f in feedback_list:
            ftype = f["type"]
            counts[ftype] = counts.get(ftype, 0) + 1
        return counts
```

## Reflection Mechanisms

Reflection is when agents think about their performance and identify areas for improvement. It's the bridge between feedback and actual improvement.

**Simple Reflection**: "That recommendation didn't work. What did I get wrong? The user said they needed under $500, and I recommended a $700 item."

**Causal Reflection**: "Why didn't I catch the budget constraint? I didn't ask about budget early enough. Future interactions: ask budget before generating options."

**Counterfactual Reflection**: "What if I'd asked different questions? If I'd asked about priorities, would I have ranked options differently?"

**Meta-Reflection**: "This is my third failed recommendation this week. The issue isn't just individual problems, it's that I'm not understanding user preferences well enough in conversation. I need better clarification strategies."

```python
import asyncio
from typing import Dict, Any
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient

class ReflectiveAgentMAF:
    """Agent that learns from feedback through reflection."""
    
    def __init__(self) -> None:
        # Main task agent that performs the work
        self.task_agent = Agent(
            client=OpenAIChatClient(),
            name="TaskAgent",
            instructions="You solve tasks and provide recommendations.",
        )
        
        # Reflection agent analyzes performance
        self.reflection_agent = Agent(
            client=OpenAIChatClient(),
            name="ReflectionAgent",
            instructions="You analyze task performance and extract lessons learned.",
        )
    
    async def run_with_reflection(self, goal: str, user_feedback: str) -> Dict[str, Any]:
        """Execute task and reflect on performance."""
        # Task execution
        task_result = await self.task_agent.chat(goal)
        
        # Reflection based on feedback
        reflection = await self.reflection_agent.chat(
            f"Task: {goal}\nResult: {task_result}\nFeedback: {user_feedback}\n"
            "Analyze what went wrong and suggest improvements."
        )
        
        return {
            "task_result": task_result,
            "reflection": reflection,
        }

# Example usage
async def main() -> None:
    reflective_system = ReflectiveAgentMAF()
    
    result = await reflective_system.run_with_reflection(
        goal="Recommend a laptop for video editing with $2000 budget",
        user_feedback="Your recommendation was too focused on gaming, not video editing specs"
    )
    
    print(f"Task result: {result['task_result']}")
    print(f"Reflection: {result['reflection']}")

if __name__ == "__main__":
    asyncio.run(main())
```

## 🔄 Adaptive Conversations

As agents gather feedback, they should adapt their conversation strategies:

| Adaptation | Purpose | Example |
|---|---|---|
| **Question Ordering** | Ask high-impact questions earlier | "What's your budget?" before listing options |
| **Clarification Depth** | Adjust detail level | Deeper questions if users often misunderstand |
| **Explanation Style** | Match user preferences | Concise for some, detailed for others |

---

## 🎯 Learning from Failures

Systematic analysis of failures creates opportunities to improve:

| Analysis Type | Focus |
|---|---|
| **Single Failure** | Why did this specific recommendation fail? |
| **Pattern Analysis** | Are types of recommendations consistently failing? |
| **Root Cause** | What systemic issues cause failures? |

---

## 🔄 Feedback Loops in Agent Improvement

The complete cycle: **Execution → Feedback → Reflection → Learning → Improved Execution**

```
Execution (Run agent on tasks)
     ↓
Feedback (Collect evaluation)
     ↓
Reflection (Analyze what happened)
     ↓
Learning (Extract insights and patterns)
     ↓
Improved Execution (Update agent)
     ↓
Repeat
```

---

## 🎯 Key Takeaways

✅ **Explicit feedback** is direct; **implicit feedback** is passive but noisy

✅ **Reflection bridges** feedback and improvement—analyzing why failures occurred

✅ **Adaptive agents learn** from interactions and improve dialogue strategies

✅ **Systematic failure analysis** identifies patterns and opportunities

✅ **Continuous improvement loops** create agents that get better over time

✅ **Different feedback types** (outcome, comparative, implicit) provide different signals

✅ **Learned patterns** should be tested and validated before full adoption
