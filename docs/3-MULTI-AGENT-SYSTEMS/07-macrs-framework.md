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
from autogen import AssistantAgent, UserProxyAgent, GroupChat, GroupChatManager

# Create specialized MACRS agents using MAF
preference_analyst = AssistantAgent(
    name="PreferenceAnalyst",
    llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
    system_message="You analyze user statements to extract preferences for laptops. Extract budget, use case, and feature importance."
)

recommender = AssistantAgent(
    name="Recommender",
    llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
    system_message="You generate laptop recommendations based on user preferences and explain the reasoning."
)

explainer = AssistantAgent(
    name="Explainer",
    llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
    system_message="You help users understand recommendations by explaining tradeoffs and benefits."
)

dialogue_manager = UserProxyAgent(
    name="DialogueManager",
    human_input_mode="NEVER",
    code_execution_config={"work_dir": "tmp"},
    system_message="You orchestrate the conversation between agents."
)

# Create multi-agent system using GroupChat
groupchat = GroupChat(
    agents=[preference_analyst, recommender, explainer, dialogue_manager],
    messages=[],
    max_round=10,
)

manager = GroupChatManager(groupchat=groupchat, llm_config={"model": "gpt-4"})

# Start conversation - agents maintain chat_messages history automatically
user_query = "I want a laptop for programming and light gaming with a $1500 budget"
dialogue_manager.initiate_chat(manager, message=f"User request: {user_query}")

# Access conversation history via agent's chat_messages
print("Conversation history:")
for msg in dialogue_manager.chat_messages:
    print(f"{msg['role']}: {msg['content'][:100]}...")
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
from autogen import AssistantAgent, UserProxyAgent, register_function_for_executor

# Create a feedback handling agent using MAF
feedback_agent = AssistantAgent(
    name="FeedbackHandler",
    llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
    system_message="You process user feedback and suggest recommendation refinements."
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
register_function_for_executor(handle_negative_feedback, feedback_agent)
register_function_for_executor(handle_partial_feedback, feedback_agent)
register_function_for_executor(refine_recommendations, feedback_agent)

# User proxy to test feedback handling
user = UserProxyAgent(
    name="user",
    human_input_mode="NEVER",
)

# Test the feedback handling workflow
user.initiate_chat(
    feedback_agent, 
    message="User feedback: 'The Dell laptop you recommended is too expensive. I liked the specs though. Can you suggest something with similar features but lower price?'"
)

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
