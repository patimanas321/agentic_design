# Module 3.1: 🎯 MACRS Framework

## 🤔 What is MACRS?

**MACRS** stands for **Multi-Agent Conversational Recommender System**. It's a framework for building systems where **multiple specialized agents collaborate through dialogue** to understand user needs and provide personalized recommendations.

> **Key Innovation**: Unlike traditional systems that analyze behavior in isolation, MACRS agents engage in natural conversation with users, ask clarifying questions, reason about preferences, and explain recommendations.

This conversational approach leads to better recommendations because agents can disambiguate ambiguous preferences and understand context that wouldn't be obvious from browsing history alone.

---

## ⚡ The Core Problem MACRS Solves

Imagine a user looking for a laptop recommendation. Traditional approaches fail:

| Approach | Problem |
|---|---|
| **Simple keyword matching** | "fast laptop" means different specs for programmer vs. gamer |
| **Collaborative filtering** | Might miss context-specific needs |
| **Pure LLM** | Might hallucinate specs or recommend outdated models |

> **MACRS Solution**: Dialogue-based discovery through clarifying questions: "What's your budget?", "What's your primary use case?", "Need specific software?". This uncovers actual needs, then agents collaborate to generate well-matched recommendations.

---

## 🏗️ MACRS Architecture

The framework typically includes these components:

| Component | Function |
|---|---|
| **Dialogue Manager** | Orchestrates conversation, maintains context, decides when to ask questions vs. provide recommendations |
| **Recommender Agent** | Specialized in generating candidate recommendations based on user preferences |
| **Preference Analyst Agent** | Interprets user statements to extract actual preferences |
| **Explainer Agent** | Helps users understand why recommendations were made |
| **User Preference Handler** | Maintains evolving model of user preferences |

---

## 🔄 The Dialogue Loop

A typical MACRS conversation follows this pattern:

```
User: "I want a laptop"
     ↓
Dialogue Manager: Identify key unknowns
     ↓
Preference Analyst: "What's the main use case?"
     ↓
User: "Programming and light gaming"
     ↓
Preference Analyst: Updates preference model
     ↓
Preference Analyst: "What's your budget?"
     ↓
User: "$1500"
     ↓
Recommender Agent: "Given programming + gaming + $1500 budget"
                   "Filter and rank candidates"
     ↓
Recommender Agent: "Top 3 candidates identified"
     ↓
Explainer Agent: "Here are my top 3..."
                 "Option A is best for gaming due to GPU..."
                 "Option B balances price and performance..."
     ↓
User: Provides feedback
```

---

## 🔀 Multi-Agent Collaboration Patterns

Agents in MACRS communicate through several patterns:

| Pattern | Function | Example |
|---|---|---|
| **Sequential** | One agent finishes, passes output to next | Preference analyst → Recommender → Explainer |
| **Parallel** | Multiple agents work simultaneously then merge | Multiple recommender algorithms run in parallel |
| **Voting** | Multiple agents vote on best recommendation | 3 of 5 recommender agents agree = high confidence |
| **Debate** | Agents argue for/against recommendations | "Best for gaming" vs "Best value" tradeoff discussion |

---

## 💡 Handling User Feedback

User feedback improves recommendations:

```python
import asyncio
from typing import Dict, Any, List
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient


class FeedbackHandler:
    """Handle user feedback to refine recommendations"""
    
    def __init__(self):
        self.feedback_agent = Agent(
            client=OpenAIChatClient(),
            name="FeedbackHandler",
            instructions="Process user feedback and suggest recommendation refinements."
        )
        self.feedback_history: List[Dict[str, str]] = []
    
    async def handle_negative_feedback(self, recommendation: str, reason: str) -> str:
        """Process feedback when user didn't like a recommendation"""
        feedback_msg = f"User didn't like: {recommendation}\nReason: {reason}"
        result = await self.feedback_agent.run(feedback_msg)
        self.feedback_history.append({"type": "negative", "result": result})
        return result
    
    async def handle_partial_feedback(self, liked: List[str], disliked: List[str]) -> str:
        """Process feedback for aspects user liked/disliked"""
        feedback_msg = f"Liked: {liked}\nDisliked: {disliked}"
        result = await self.feedback_agent.run(feedback_msg)
        self.feedback_history.append({"type": "partial", "result": result})
        return result
    
    async def refine_recommendations(
        self, 
        current_set: List[str], 
        diversity_level: str = "medium"
    ) -> str:
        """Generate diverse alternative recommendations based on feedback"""
        refine_msg = f"Current recommendations: {current_set}\nGenerate {diversity_level} diversity alternatives"
        result = await self.feedback_agent.run(refine_msg)
        self.feedback_history.append({"type": "refinement", "result": result})
        return result


async def main() -> None:
    handler = FeedbackHandler()
    
    # Test negative feedback handling
    result = await handler.handle_negative_feedback(
        "Laptop A",
        "Too expensive for the specs"
    )
    print(f"Negative feedback handled: {result[:100]}")
    
    # Test partial feedback
    result = await handler.handle_partial_feedback(
        liked=["Good GPU", "Long battery"],
        disliked=["Heavy", "Expensive"]
    )
    print(f"Partial feedback handled: {result[:100]}")
    
    # Refine recommendations
    result = await handler.refine_recommendations(
        current_set=["Laptop A", "Laptop B"],
        diversity_level="high"
    )
    print(f"Refined recommendations: {result[:100]}")


if __name__ == "__main__":
    asyncio.run(main())
```

---

## 🔀 Multi-Agent Collaboration Patterns

Agents in MACRS communicate through several patterns:

| Pattern | Function | Example |
|---|---|---|
| **Sequential** | One agent finishes, passes output to next | Preference analyst → Recommender → Explainer |
| **Parallel** | Multiple agents work simultaneously then merge | Multiple recommender algorithms run in parallel |
| **Voting** | Multiple agents vote on best recommendation | 3 of 5 recommender agents agree = high confidence |
| **Debate** | Agents argue for/against recommendations | "Best for gaming" vs "Best value" tradeoff discussion |

| Advantage | Benefit |
|---|---|
| **Better Recommendations** | Understanding context through conversation increases accuracy |
| **User Confidence** | Seeing reasoning builds trust and understanding |
| **Ambiguity Resolution** | Dialogue resolves unclear preferences algorithmically |
| **Personalization** | Conversation reveals individual preferences |
| **Explainability** | Users understand how preferences led to recommendations |

---

## ⚠️ Challenges and Solutions

| Challenge | Solution |
|---|---|
| **Dialogue Quality** | Maintain dialogue state to avoid re-asking known information |
| **Preference Conflicts** | Explicitly discuss tradeoffs ("cheapest" vs "top performance") |
| **Recommendation Failure** | Present best options with reasoning about tradeoffs |

---

## 🎯 Key Takeaways

✅ **MACRS combines conversation, reasoning, and recommendation** for personalized suggestions

✅ **Multiple specialized agents collaborate** to understand user needs

✅ **Dialogue manager orchestrates** the conversation flow

✅ **Multi-agent patterns** (sequential, parallel, voting, debate) enable different workflows

✅ **User feedback continuously improves** the recommendation model

✅ **Transparency about reasoning** builds user confidence
