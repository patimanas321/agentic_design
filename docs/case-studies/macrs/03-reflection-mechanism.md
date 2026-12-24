# MACRS: User Feedback-Aware Reflection Mechanism

## Core Principle
Good agents don't just act—they reflect and adapt in real-time based on how users respond.

**Key insight**: Failed recommendations, skipped suggestions, and disengagement aren't dead ends; they're learning opportunities.

## Two-Level Reflection Architecture

### 1. Information-Level Reflection
**Purpose**: Understand what the user really wants (beyond what they say)

#### Types of Signals Tracked
- **Browsing behavior**: Clicked, skipped, or spent time viewing items
- **Response patterns**: Answered, ignored, or changed topic
- **Engagement signals**: Responsive vs. passive vs. disengaged turns

#### How It Works
1. Observe user actions (implicit feedback)
2. Infer true preferences from behavior
3. Update user profile with refined understanding
4. Provide personalized context to responder agents

#### Output: Updated User Profile
- Responder agents receive enriched context
- **Asking agent**: Stops repeating avoided questions
- **Recommending agent**: Prioritizes items user engaged with (even if not mentioned)
- **Chit-chatting agent**: References recently viewed content

**Timing**: Ongoing during each turn
**Targets**: Responder agents

### 2. Strategy-Level Reflection
**Purpose**: Improve how the system behaves (not just understand the user)

#### Step 1: Detect Failure Patterns
Triggers include:
- Recommendation rejection (skipped, disliked)
- User disengagement (short replies, vague answers)
- Repetitive dialogue without progress

**Implementation**:
- **Rule-based triggers**: Fast checks for explicit "no", "wrong", "not interested"
- **Model-based classification**: Lightweight classifier detects subtle disengagement signals

#### Step 2: Generate Agent Feedback
When failure detected, LLM-based evaluator agents produce:

**Strategy suggestions** (for responder agents):
- "Avoid generic questions like 'What do you like?'"
- "Use context-aware prompts based on browsing history"
- "Try different recommendation angle (not genre-based)"

**Corrective experiences** (for planner agent):
- "This plan sequence led to failure; avoid similar patterns"
- "Aggressive recommendations backfired; shift to safer options"

#### Step 3: Update Future Dialogue
Reflection outputs modify:
- **Agent prompts**: Updated instructions for next turn
- **User profile**: Refined understanding feeds back to responder agents
- **Planner reasoning**: Avoids previous missteps

**Timing**: Within current conversation (real-time adaptation)
**Targets**: Both responder agents AND planner agent

## Comparison: Information vs. Strategy Reflection

| Aspect | Information-Level | Strategy-Level |
|--------|-------------------|-----------------|
| **Purpose** | Understand user wants | Improve system behavior |
| **Input** | Behavior patterns (clicks, skips) | Dialogue failures, disengagement |
| **Output** | Updated user profile | Strategy suggestions, corrective experiences |
| **Target** | Responder agents | Responder + planner agents |
| **Question answered** | "What does the user want?" | "How should we talk to them?" |
| **Timing** | Ongoing personalization | Adaptive strategy refinement |

## Real-World Example: Failure → Adaptation

```
Turn 1: Recommending Agent suggests "Space Thriller"
User: Skips it without comment
Information-Level Reflection: "User not interested in space themes"
Strategy-Level Reflection: "Recommendation rejected - trigger failure detection"

Turn 2: Planner sees failure signal
Updated reasoning: "Direct recommendations failing; shift to asking mode"
Asking Agent: Asks more targeted question about preferences
User: Provides more detailed feedback
Refined user profile used for next recommendation

Turn 3: Recommending Agent suggests "Adventure Drama"
Result: User accepts
Success reinforces new strategy
```

## Why This Matters for Agentic Systems

### Self-Improvement Without Retraining
- Agents learn mid-conversation
- No external retraining loops needed
- Adaptation is immediate and contextual

### Handling Dynamic Environments
- Users change minds, preferences evolve
- System responds gracefully to unexpected behavior
- Conversational missteps become corrective data

### Enhanced Trustworthiness
- System learns from errors
- Behavior becomes more aligned with user needs
- Transparency: Users see the system adapting

## Implementation Notes

### Real-Time vs. Offline Learning
- **Real-time**: Within-session adaptation (what MACRS does)
- **Offline**: System-wide model retraining (periodic, not immediate)
- MACRS focuses on immediate, in-session learning

### Persistence
- Reflection updates modify context and instructions for agents
- Do NOT permanently retrain underlying LLMs
- Do NOT trigger system-wide re-weighting
- Dynamic modification of prompts and memory modules only

## The Closed-Loop Learning System

```
Planning & Response
       ↓
User Feedback
       ↓
Information-Level Reflection → Updated User Profile
       ↓
Strategy-Level Reflection → Adjusted Agent Tactics
       ↓
Next Turn Planning (better informed, adapted approach)
```

**Result**: Dialogue that learns, adapts, and improves within a single conversation.
