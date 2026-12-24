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

---

```python
import asyncio
from typing import Dict, Any
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient

def create_recommendation_agents() -> Dict[str, Agent]:
    """Create specialized MACRS agents using MAF."""
    preference_analyst = Agent(
        client=OpenAIChatClient(),
        name="PreferenceAnalyst",
        instructions="Analyze user statements to extract preferences for laptops. Extract budget, use case, and feature importance.",
    )

    recommender = Agent(
        client=OpenAIChatClient(),
        name="Recommender",
        instructions="Generate laptop recommendations based on user preferences and explain the reasoning.",
    )

    explainer = Agent(
        client=OpenAIChatClient(),
        name="Explainer",
        instructions="Help users understand recommendations by explaining tradeoffs and benefits.",
    )

    return {
        "analyzer": preference_analyst,
        "recommender": recommender,
        "explainer": explainer,
    }

async def run_laptop_recommendation_system(user_query: str) -> Dict[str, Any]:
    """Run multi-agent laptop recommendation system."""
    agents = create_recommendation_agents()
    
    # Step 1: Analyze preferences
    preferences = await agents["analyzer"].chat(
        f"User request: {user_query}\nExtract their preferences."
    )
    
    # Step 2: Generate recommendations
    recommendations = await agents["recommender"].chat(
        f"User preferences: {preferences}\nGenerate laptop recommendations with reasoning."
    )
    
    # Step 3: Explain recommendations
    explanation = await agents["explainer"].chat(
        f"Recommendations: {recommendations}\nExplain the tradeoffs and benefits."
    )
    
    return {
        "query": user_query,
        "preferences": preferences,
        "recommendations": recommendations,
        "explanation": explanation,
    }

async def main() -> None:
    # Example conversation
    user_query = "I want a laptop for programming and light gaming with a $1500 budget"
    result = await run_laptop_recommendation_system(user_query)
    
    print(f"Preferences: {result['preferences']}")
    print(f"Recommendations: {result['recommendations']}")
    print(f"Explanation: {result['explanation']}")

if __name__ == "__main__":
    asyncio.run(main())
```
```

## Multi-Agent Collaboration Patterns

Agents in MACRS communicate through several patterns:

**Sequential**: One agent finishes, passes output to next. Example: Preference analyst → Recommender → Explainer.

**Parallel**: Multiple agents work simultaneously then combine. Example: Multiple recommender agents run different recommendation algorithms in parallel, then results are merged.

**Voting**: Multiple agents vote on best recommendation. If 3 out of 5 recommender agents agree on a pick, confidence is high.

**Debate**: Agents argue for and against recommendations. Example: "This laptop is best for gaming" vs. "This one offers better value". Dialogue shows users the tradeoffs.

## Handling User Feedback

User feedback improves recommendations:

```python
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient
from agent_framework import tool
# Create a feedback handling agent using MAF
feedback_agent = Agent(
        client=OpenAIChatClient(),
        name="FeedbackHandler",
        instructions="You process user feedback and suggest recommendation refinements.",
    )

# Register tools for handling different feedback types
def handle_negative_feedback(recommendation: str, reason: str) -> str:
    """Handle feedback when user didn't like a recommendation"""
    return f"Downweighting recommendations similar to '{recommendation}' because: {reason}"

def handle_partial_feedback(liked: list, disliked: list) -> str:
    """Handle feedback for aspects user liked/disliked"""
    return f"Positive aspects to emphasize: {liked}, Negative aspects to avoid: {disliked}"

def refine_recommendations(current_set: list, diversity_level: str) -> str:
    """Generate diverse alternative recommendations"""
    return f"Generating {diversity_level} diverse alternatives to: {current_set}"

# Register these functions as tools the agent can use
# User proxy to test feedback handling
# Test the feedback handling workflow
# Access feedback history from agent's chat_messages
print("\nFeedback handling conversation:")
for msg in feedback_agent.chat_messages:
    print(f"{msg['role']}: {msg['content'][:80]}...")
```

## 🎯 Key Advantages of MACRS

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
