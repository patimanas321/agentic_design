# MACRS: Multi-Agent Act Planning Framework

## Overview
Central control mechanism that orchestrates specialized responder agents to generate and select the best conversational action at each dialogue turn.

## The Three Responder Agents

Each handles a distinct conversational role:

### 1. Asking Agent
**Role**: Elicit user preferences through questions
- Generates contextual, targeted questions
- Avoids repeating questions about avoided topics
- Uses browsing history to inform queries

### 2. Recommending Agent
**Role**: Propose relevant items to user
- Ranks items based on user profile
- Times recommendations strategically
- Handles recommendation rejection gracefully

### 3. Chit-Chatting Agent
**Role**: Build rapport and maintain engagement
- Makes dialogue feel natural and friendly
- References past interactions
- Keeps conversation flowing

## The Central Planner

**Core Function**: Decides which agent's response to use at each turn

### Planning Process
1. **Collect candidates**: Ask all three agents for their proposed responses
2. **Evaluate context**: Consider:
   - Dialogue state (preferences gathered so far)
   - User profile (what we know about them)
   - Conversation history (what just happened)
   - Goal progress (are we moving toward recommendation?)
3. **Select action**: Choose which responder's output surfaces to user
4. **Update state**: Log decision for learning and reflection

### Key Decisions
- **When to ask more questions?** → Insufficient preference data
- **When to recommend?** → Enough data + good candidate items available
- **When to chat?** → User disengaged or recommendation just failed

## Shared Memory Components

### User Profile
Persistent, structured memory capturing:
- **Preferences**: Genres, themes, styles user likes/dislikes
- **Interests**: Topics they engage with
- **Constraints**: Boundaries or restrictions
- **Implicit signals**: Inferred from browsing, response patterns

**Updated by**: Information-level reflection (see reflection mechanism)
**Used by**: All three responder agents for personalization

### Dialogue State
Tracks:
- Questions already asked (avoid repetition)
- Items already recommended (avoid re-suggesting)
- Recommendation rejection count (adjust approach if too many failures)
- User engagement level (passive vs. responsive)

## Why This Structure Works

**Specialization**: Each agent excels at its role; asks better questions than chit-chatter
**Coordination**: Planner prevents conflicts (e.g., asking and recommending simultaneously)
**Adaptability**: Easy to modify one agent without breaking others
**Transparency**: Can see which agent was chosen and why (debuggable)

## Example Flow

```
Turn 1 (Initial):
  Asking Agent → "What genres do you enjoy?"
  Planner decides: Asking is best to gather baseline data
  User responds: "I like sci-fi and fantasy"
  User Profile updated: preferences = {sci-fi, fantasy}

Turn 3 (Mid-Conversation):
  Asking Agent → "Any specific directors you prefer?"
  Recommending Agent → "You might enjoy Inception"
  Chit-Chatter → "By the way, we have some great new releases..."
  Planner decides: Recommending is best (enough data + relevant items)
  User response: Accepts "Inception"
  Dialogue ends in success
```

## Integration with Reflection
- Planner decisions inform strategy-level reflection
- Failed choices are logged as "corrective experiences"
- Successful patterns guide future planning adjustments
