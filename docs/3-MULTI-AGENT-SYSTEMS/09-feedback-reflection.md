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

---```python
class FeedbackCollector:
    def __init__(self):
        self.feedback_buffer = []
    
    def collect_explicit(self, item_id, rating, comment=""):
        """User provides explicit rating"""
        feedback = {
            "type": "explicit",
            "item_id": item_id,
            "rating": rating,  # 1-5
            "comment": comment,
            "timestamp": time.time()
        }
        self.feedback_buffer.append(feedback)
    
    def collect_implicit(self, action, item_id):
        """Infer feedback from user action"""
        # Click = mild positive, purchase = strong positive,
        # ignore = mild negative, etc.
        strength = {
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
            "rating": strength.get(action, 0),
            "timestamp": time.time()
        }
        self.feedback_buffer.append(feedback)
    
    def collect_comparative(self, item_a_id, item_b_id, preferred, reason=""):
        """User compares two items"""
        feedback = {
            "type": "comparative",
            "items": [item_a_id, item_b_id],
            "preferred": preferred,
            "reason": reason,
            "timestamp": time.time()
        }
        self.feedback_buffer.append(feedback)
    
    def collect_outcome(self, item_id, outcome):
        """Observe outcome after action"""
        feedback = {
            "type": "outcome",
            "item_id": item_id,
            "outcome": outcome,  # "success", "failure", "partial"
            "details": outcome.get("details", ""),
            "timestamp": time.time()
        }
        self.feedback_buffer.append(feedback)
    
    def get_aggregated_feedback(self, item_id):
        """Combine all feedback for an item"""
        relevant = [f for f in self.feedback_buffer if f.get("item_id") == item_id]
        
        ratings = [f["rating"] for f in relevant if "rating" in f]
        avg_rating = sum(ratings) / len(ratings) if ratings else None
        
        return {
            "item_id": item_id,
            "avg_rating": avg_rating,
            "count": len(relevant),
            "feedback_distribution": self._categorize(relevant)
        }
    
    def _categorize(self, feedback_list):
        counts = {}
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
from autogen import AssistantAgent, UserProxyAgent, GroupChat, GroupChatManager

# Reflective agent using MAF - learns from feedback
class ReflectiveAgentMAF:
    def __init__(self):
        # Main task agent that performs the work
        self.task_agent = AssistantAgent(
            name="TaskAgent",
            llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
            system_message="You solve tasks and provide recommendations."
        )
        
        # Reflection agent analyzes performance from chat_messages
        self.reflection_agent = AssistantAgent(
            name="ReflectionAgent",
            llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
            system_message="You analyze task performance and extract lessons learned."
        )
    
    def run_with_reflection(self, goal: str, user_feedback: str):
        # Task execution - conversation stored in chat_messages
        user = UserProxyAgent(name="user", human_input_mode="NEVER")
        user.initiate_chat(self.task_agent, message=goal)
        
        # Extract result and history from task agent's chat_messages
        task_result = self.task_agent.chat_messages[-1]['content'] if self.task_agent.chat_messages else ""
        
        # Create GroupChat for reflection discussion
        groupchat = GroupChat(
            agents=[self.task_agent, self.reflection_agent],
            messages=[],
            max_round=3,
        )
        
        manager = GroupChatManager(groupchat=groupchat, llm_config={"model": "gpt-4"})
        
        # Start reflection - all agents' chat_messages updated
        self.reflection_agent.initiate_chat(
            manager,
            message=f"Task: {goal}\nResult: {task_result}\nFeedback: {user_feedback}\nAnalyze what went wrong."
        )
        
        # Return results with full chat history
        return {
            "task_result": task_result,
            "reflection": self.reflection_agent.chat_messages[-1]['content'] if self.reflection_agent.chat_messages else "",
            "task_history": self.task_agent.chat_messages,
            "reflection_history": self.reflection_agent.chat_messages
        }

# Example usage
reflective_system = ReflectiveAgentMAF()

result = reflective_system.run_with_reflection(
    goal="Recommend a laptop for video editing with $2000 budget",
    user_feedback="Your recommendation was too focused on gaming, not video editing specs"
)

# Access full conversation history via chat_messages
print(f"Task result: {result['task_result']}")
print(f"Reflection: {result['reflection']}")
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
