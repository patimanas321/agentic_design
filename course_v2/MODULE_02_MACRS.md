# Module 2: Multi-Agent Conversational Recommender System (MACRS)

**Duration:** 4 Lessons + 1 Breakout Session | **Estimated Time:** 120 minutes

## Overview

MACRS is a production multi-agent system that demonstrates how to design and implement complex agent workflows for real-world applications. Through MACRS, you'll learn how multiple specialized agents coordinate, provide user feedback, and reflect on their performance to continuously improve recommendations.

---

## Learning Objectives

By the end of this module, you will:

- **Understand** the architecture of multi-agent systems through MACRS
- **Analyze** how agents coordinate using planning and feedback mechanisms
- **Apply** reflection mechanisms to enable continuous improvement
- **Evaluate** multi-agent system performance using metrics and insights
- **Design** similar multi-agent systems for other domains

---

## Lesson 1: Introduction to MACRS and the Design Challenge

### What is MACRS?

**MACRS** = **Multi-Agent Conversational Recommender System**

MACRS is a system where multiple specialized agents work together to provide personalized product recommendations through natural conversation. Each agent has specific responsibilities:

```
┌─────────────────────────────────────────────────────────┐
│                   USER CONVERSATION                     │
└──────────────────────┬──────────────────────────────────┘
                       │
       ┌───────────────┼───────────────┐
       ↓               ↓               ↓
  ┌─────────┐    ┌────────────┐  ┌──────────────┐
  │ Query   │    │ Planning   │  │ Recommender  │
  │ Agent   │    │ Agent      │  │ Agent        │
  │         │    │            │  │              │
  │ Parses  │    │ Breaks     │  │ Generates    │
  │ user's  │    │ down goals │  │ personalized │
  │ request │    │ into steps │  │ recommendations
  └────┬────┘    └─────┬──────┘  └──────┬───────┘
       │                │               │
       └────────────────┼───────────────┘
                        ↓
            ┌───────────────────────┐
            │ Feedback Aggregator   │
            │ Collects & synthesizes│
            │ feedback from user    │
            └───────────┬───────────┘
                        ↓
            ┌───────────────────────┐
            │ Reflection Agent      │
            │ Analyzes performance  │
            │ Improves future runs  │
            └───────────────────────┘
```

### Real-World Example: E-Commerce Recommendation

**User:** "I'm looking for a waterproof backpack under $100 for hiking"

**What Happens Behind the Scenes:**

1. **Query Agent** parses the request
   - Goal: Find backpack
   - Constraints: Waterproof, hiking, <$100
   - Preference: Quality matters

2. **Planning Agent** creates a strategy
   - Step 1: Search product database for hiking backpacks
   - Step 2: Filter by price under $100
   - Step 3: Verify waterproof rating
   - Step 4: Rank by user reviews and durability

3. **Recommender Agent** finds best matches
   - Searches inventory
   - Applies constraints
   - Ranks by relevance
   - Formats results for user

4. **User Feedback**
   - "These are great, but can they fit a sleeping bag?"
   - "Any options in red?"

5. **Feedback Aggregator** processes feedback
   - Updates search criteria
   - Prioritizes answers

6. **Reflection Agent** learns
   - User cares about capacity too
   - Color preference matters
   - Updates recommendation model for future similar users

### Why Multi-Agent Design?

**Monolithic Approach (Single Agent):**
```
Agent: "Find backpack for hiking..."
← Tries to do parsing, planning, searching, ranking, feedback handling all at once
← Errors compound
← Hard to fix specific problems
← Difficult to test/update individual components
```

**Multi-Agent Approach (MACRS):**
```
Each agent specializes
↓
Clear responsibilities
↓
Easy to update one agent without breaking others
↓
Better separation of concerns
↓
Testable components
↓
Scalable to complex workflows
```

### Key Design Challenges in MACRS

1. **Coordination:** How do agents pass information and decisions?
2. **Feedback Integration:** How do we incorporate user feedback quickly?
3. **Reflection:** How do agents learn from experience?
4. **Scalability:** How does it handle complex queries or many users?
5. **Performance:** How fast can the system respond?

---

## Lesson 2: MACRS Multi-Agent Act Planning Framework

### The Planning Layer

The **Planning Agent** is crucial to MACRS. Its job: break down user requests into actionable steps that other agents can execute.

### Why Planning Matters

**Without Planning:**
```
User: "Find me a backpack like my old one, but lighter"
Agent A: Searches "backpack"
Agent B: Searches "lightweight"
Agent C: Scores results arbitrarily
← Agents work at cross-purposes, results are poor
```

**With Planning:**
```
User: "Find me a backpack like my old one, but lighter"
Planning Agent:
  1. Retrieve user's old backpack (from history)
  2. Extract key features (size, material, pocket count)
  3. Identify "lighter" means lower weight
  4. Search with same features + weight constraint
  5. Score by weight (primary) + feature similarity (secondary)
← Coordinated, coherent action
```

### The Planning Framework

```
REQUEST
  ↓
[Plan Generation]
  - Parse user intent
  - Identify constraints
  - Create step-by-step plan
  ↓
[Plan Validation]
  - Check feasibility
  - Identify dependencies
  ↓
[Plan Execution]
  - Assign steps to agents
  - Monitor progress
  - Handle failures
  ↓
[Plan Adaptation]
  - If step fails, replan
  - If feedback arrives, adjust plan
  - Learn for future similar requests
```

### MACRS Planning Process

#### Step 1: Intent Recognition
```
Input: "Show me winter running shoes that are on sale"

Recognized Intent: Search + Filter
  - Primary: Search (product category: running shoes)
  - Secondary: Filter (season: winter, condition: on sale)
  - Optional: Sort (by what? user preference?)
```

#### Step 2: Constraint Extraction
```
Constraints:
  - Hard: Must be winter shoes
  - Hard: Must be on sale
  - Soft: Running-specific features
  - Soft: Good reviews

Variables:
  - Price: Flexible (dependent on sale availability)
  - Brand: Not specified (use user preferences if available)
  - Size: Use user's profile
```

#### Step 3: Plan Generation
```
Step 1: Retrieve user profile
        → Size, style preferences, budget range
        
Step 2: Search products
        → Category: Running shoes
        → Season: Winter
        
Step 3: Filter by sale status
        → Active promotions only
        
Step 4: Score results
        → Relevance to user's historical preferences
        → Review ratings
        → Availability
        
Step 5: Format and present top 5
```

#### Step 4: Dependency Analysis
```
Step 1 (Retrieve profile) must complete before Step 2
Step 2 must complete before Step 3
Steps 3 and 4 can run in parallel (independent)
Step 5 depends on Steps 3-4
```

### Multi-Step Interaction Example

**User:** "Show me winter running shoes on sale"

**Planning Agent's Plan:**
```
PLAN: winter_running_shoes_sale
├─ Parallel Block 1 (can happen simultaneously):
│  ├─ Retrieve user profile
│  └─ Check current sales/promotions
│
├─ Sequential: Search products (after profile retrieved)
│
├─ Parallel Block 2:
│  ├─ Filter by winter + sale
│  └─ Score by user preferences
│
└─ Present results
```

**Execution Timeline:**
```
Time 0s:   Retrieve profile + Check promotions (parallel)
Time 0.5s: Search begins (after profile ready)
Time 1s:   Filter + Score (parallel, after search completes)
Time 1.5s: Present results
Total:     ~1.5 seconds (vs. sequential would be ~3 seconds)
```

### Handling Plan Failures

What if the sale check fails?

```
Plan Step: "Check current sales"
Status: FAILED (Promotion API down)

Agent Options:
  A. Use cached promotions from 1 hour ago (inaccurate but fast)
  B. Skip sale filter, show all shoes (might disappoint user)
  C. Skip search, apologize (bad UX)
  D. Retry with backoff (wastes time)
  
Chosen: B (Best trade-off)
  → User gets results
  → User can manually filter sales
  → System logs error for debugging
```

---

## Lesson 3: MACRS User Feedback-Aware Reflection Mechanism

### Why Feedback Matters

**Initial Recommendation:**
```
User: "Find winter running shoes on sale"
Agent recommends:
  1. Nike Trail Runner (highly rated, popular)
  2. Adidas Winter Boot (good reviews, waterproof)
  3. Brooks Stability (good for running, some winter models)
```

**User Feedback:**
```
User: "These are too expensive. I need something under $80"
← System learns: User has budget constraint!
```

**Without Reflection:**
- Same recommendations every time
- System doesn't learn from feedback
- Users get frustrated

**With Reflection:**
- System updates its understanding
- Future searches incorporate new constraints
- System improves for similar requests

### The Feedback Loop

```
┌─────────────────────────────────────────┐
│          MACRS FEEDBACK CYCLE           │
└──────────────────┬──────────────────────┘
                   │
            [1. Initial Response]
            (Recommendation Agent)
                   │
                   ↓
            [2. User Feedback]
            ("Too expensive, need X, don't like Y")
                   │
                   ↓
            [3. Feedback Aggregation]
            (Synthesize feedback)
                   │
                   ↓
            [4. Reflection Analysis]
            (What can we learn?)
                   │
            ┌──────┴──────┐
            ↓             ↓
        Update      Update System
        Plan         Knowledge
            │             │
            └──────┬──────┘
                   ↓
            [5. Re-execute Plan]
            (New search with updated understanding)
                   │
                   ↓
            [6. Present Refined Results]
                   │
                   ↓
            Loop back to [2] if more feedback
```

### Types of Feedback in MACRS

#### 1. **Explicit Feedback**
Direct statements from user:
- "This is too expensive"
- "I prefer lightweight"
- "Show me blue color"
- "Remove Nike results"

**Processing:**
```
Feedback: "This is too expensive"
↓
Extracted Constraint: price_max = $80
↓
Added to Plan: Filter results by price < $80
↓
Re-execute search with new constraint
```

#### 2. **Implicit Feedback**
Inferred from user behavior:
- User clicks on certain results (they're interested)
- User ignores others (not relevant)
- User clicks multiple items then stops (satisfied)
- User quickly leaves without clicking (disappointed)

**Processing:**
```
Behavior: User viewed 3 recommendations, clicked 2 Adidas, 0 Nike
↓
Inference: User prefers Adidas over Nike
↓
Added to Preference Model: adidas_preference = +2
↓
Future searches: Rank Adidas higher
```

#### 3. **Comparative Feedback**
Comparisons between options:
- "I prefer this one over that one"
- "Make future recommendations like this, not like that"
- "This is better because..."

**Processing:**
```
Feedback: "Show more like Option 1, less like Option 3"
↓
Analyze: What features do 1 and 3 differ on?
  - Option 1: Lightweight, expensive, minimalist
  - Option 3: Heavy, cheap, traditional support
↓
Learn: User values lightweight > cheap
↓
Update Preference Model
```

### Reflection Agent's Analysis

The **Reflection Agent** processes feedback and learns:

```python
def reflect_on_session(user_feedback, recommendations_shown, user_clicked):
    """
    Analyze what happened and what to learn.
    """
    
    # What did we recommend?
    recommendations = {
        "Nike Trail": {"price": 120, "weight": 500g, "reviews": 4.5},
        "Adidas Winter": {"price": 110, "weight": 450g, "reviews": 4.7},
        "Brooks Stability": {"price": 100, "weight": 600g, "reviews": 4.3},
    }
    
    # What did user like?
    user_clicked = ["Adidas Winter"]  # Clicked this one
    
    # Feedback
    feedback = "Too expensive, prefer lightweight"
    
    # Analysis
    clicked_product = recommendations["Adidas Winter"]
    # - Most expensive? No ($110, not highest)
    # - Most lightweight? Almost! ($450g, 2nd best)
    # - Best reviewed? Yes! ($4.7, highest)
    
    # Insight: User values review_score + lightweight > price
    # Insight: User willing to spend up to ~$110
    
    # Learn for future
    return {
        "max_price": 110,
        "priority": ["review_score", "weight", "price"],
        "avoid": ["ultra-cheap", "heavy"]
    }
```

### Session Reflection Example

**Session with Feedback:**

```
Turn 1:
  User: "Winter running shoes on sale"
  Response: [Nike Trail $120, Adidas Winter $110, Brooks Stability $100]
  User Feedback: "Too expensive, prefer lightweight"

Reflection Analysis:
  - User clicked: Adidas Winter
  - Budget signal: "Too expensive" on $120 Nike
  - Preference signal: "lightweight" explicitly stated
  - Inference: Max budget ~$110, care about weight > price

Turn 2:
  User: (Sees new results)
  New Results: [Saucony Fast $95, ASICS Gel-Lyte $89, Adidas Ultra $105]
  (All under $110, all lightweight options)
  User Feedback: "Perfect! Show me more like this"

Updated Reflection:
  - Confirmed max budget: $110
  - Confirmed lightweight priority
  - User satisfied with <$110 lightweight shoes
  - System ready to recommend similar in future
```

---

## Lesson 4: Evaluating MACRS Performance and Insights

### Key Performance Metrics

#### 1. **Recommendation Quality Metrics**

**Click-Through Rate (CTR):**
```
CTR = (Number of users who clicked on a recommendation) / (Total recommendations shown)

Target: > 25% for good recommender
MACRS Result: 42% CTR

Insight: Users finding recommendations relevant and clicking through
```

**Conversion Rate:**
```
Conversion = (Users who bought) / (Users who clicked)

Target: > 5% acceptable
MACRS Result: 12% conversion

Insight: Recommendations not just getting clicks, but actual purchases!
```

**Average Rating:**
```
Users rate recommendations: 1-5 stars
MACRS Average: 4.2 stars

Insight: Users satisfied with quality
```

#### 2. **User Satisfaction Metrics**

**Explicit Satisfaction:**
```
Post-session survey: "How satisfied were you?"
  1 = Very Dissatisfied
  5 = Very Satisfied

MACRS Result: 4.3/5 average

Insight: Users generally happy with the system
```

**Implicit Satisfaction:**
```
Behavioral signals:
- Session length: Average 3.2 minutes (good - users engage)
- Items viewed: Average 4.5 items (engaged)
- Feedback given: 68% provide some feedback (high engagement)
- Return rate: 35% return for another session (good loyalty)
```

#### 3. **System Performance Metrics**

**Response Time:**
```
Average query processing time: 1.8 seconds

Breakdown:
- Query parsing: 0.1s
- Planning: 0.3s
- Search/retrieval: 1.0s
- Ranking/filtering: 0.2s
- Formatting: 0.2s

Insight: Search/retrieval is bottleneck; consider caching
```

**Feedback Integration Time:**
```
Time from user feedback to updated results: 0.5 seconds

Insight: Fast enough for good UX; user sees improvements immediately
```

#### 4. **Feedback Quality Metrics**

**Feedback Type Distribution:**
```
Explicit feedback: 55% (user directly states preferences)
Implicit feedback: 35% (inferred from clicks/behavior)
Comparative feedback: 10% (direct comparisons)

Insight: Mix is good; system captures multiple feedback types
```

**Feedback Accuracy:**
```
When user says "too expensive":
- System correctly interprets as "need lower price": 94%
- System misinterprets: 6%

Insight: Good interpretation; occasional misses are edge cases
```

### Session-by-Session Analysis

#### Successful Session Example

```
Session ID: S_2024_12_24_001

User Flow:
1. Query: "Winter running shoes under $80, lightweight"
   → Plan: Search + Filter + Score
   → Results: [Saucony FastRunner $78, ASICS Gel-Lite $72, Mizuno Wave $75]
   
2. Feedback: "Show more like ASICS, less like Mizuno"
   → Reflection: User prefers light cushioning over heavy support
   → Update: Prioritize "light" in future searches
   
3. Refined Results: [ASICS Gel-Lyte $70, Saucony Kinvara $75, New Balance Fresh $78]
   
4. User Click: Bought ASICS Gel-Lyte $70

Metrics:
- Satisfaction: 5/5
- Time to purchase: 4.2 minutes
- Feedback given: Yes (explicit)
- System learned: User preference for light cushioning

Impact: Future similar users get better recommendations
```

#### Failed Session Example

```
Session ID: S_2024_12_24_002

User Flow:
1. Query: "Professional running shoes for marathons"
   → Plan: Search + Filter by marathons + Score
   → Results: [Nike Pegasus $130, Adidas Ultraboost $140, Brooks Ghost $125]
   
2. Feedback: "These are road shoes, I need trail shoes!"
   → ERROR: System misunderstood "professional" as "road racing"
   
3. Re-search: Trail shoes found
   → Results: [Nike Trail $140, Salomon XA $150]
   
4. Feedback: "These are way too expensive for trail"
   → System adjusted to budget, but trail selection poor
   
5. User Left: No purchase

Metrics:
- Satisfaction: 2/5
- Time spent: 8 minutes (frustrated)
- Feedback given: Yes (critical)
- System learned: "Professional" ≠ "road-specific"; need better parsing

Action Item: Improve Query Agent's intent recognition for trail vs. road
```

### Insights and Improvements

#### Insight 1: Intent Recognition Gaps

**Finding:**
- 15% of users have to clarify their request in Turn 2
- Most common: "Road vs Trail" confusion

**Root Cause:**
- Query Agent doesn't distinguish between road and trail shoes well

**Solution:**
- Fine-tune Query Agent on trail/road language patterns
- Add clarifying question: "Road or trail running?"
- Improve training data

#### Insight 2: Price Sensitivity

**Finding:**
- Users who provide budget constraints have 3x higher conversion
- Average budget constraint: $95

**Root Cause:**
- Many users initially don't state budget; system must infer

**Solution:**
- Pro-active clarification: "What's your budget?"
- Learn from behavior: When users reject expensive items, infer budget
- Personalize based on price sensitivity profile

#### Insight 3: Feedback Timing

**Finding:**
- Users who give feedback in Turn 1-2 have 70% conversion
- Users who give feedback only in Turn 3+: 20% conversion

**Root Cause:**
- Early feedback = engaged users who know what they want
- Late feedback = users struggling to find what they want

**Solution:**
- Encourage early feedback with leading questions
- Detect "struggle" signals and ask for clarification sooner
- Optimize for early-feedback users first

---

## Breakout Session: Design Your First Agent (Mock Interview)

### Scenario

You're designing a new agent system for a streaming service. Users can ask questions like:

- "Find me action movies similar to Mission Impossible"
- "What's new in comedy?"
- "Show me documentaries my friends are watching"
- "Find movies I can watch with kids"

### Design Challenge

Design a multi-agent system (like MACRS) for this streaming service. You should include:

1. **What agents would you need?** (List and explain each)
2. **What would each agent do?** (Responsibilities)
3. **How would they coordinate?** (Communication/planning)
4. **How would feedback improve recommendations?** (Reflection mechanism)
5. **What metrics would you track?** (Performance evaluation)

### Solution Framework

#### 1. Agent Architecture

```
Proposed Agents:
├─ Query Agent (Movie Streaming Edition)
│  └ Parses: Genre, mood, cast/crew, accessibility (kids, length)
│
├─ Recommendation Engine
│  └ Finds similar movies, trending, friend-watch data
│
├─ Planning Agent
│  └ Creates retrieval + filtering + personalization plan
│
├─ Personalization Agent
│  └ Applies user profiles, watch history, ratings
│
├─ Social Agent
│  └ Incorporates friends' preferences and viewing
│
└─ Reflection Agent
   └ Learns from user interactions (ratings, completion %, skips)
```

#### 2. Coordination Strategy

```
User: "Find action like Mission Impossible for movie night"

Planning Agent's Plan:
  1. Query Agent: Extract intent
     → Genre: Action, Reference: Mission Impossible
  
  2. Recommendation Engine: Find similar movies
     → Search: action + spy + stunts
     → Return: 100 candidates
  
  3. Personalization Agent: Rank by user profile
     → Apply: User prefers Tom Cruise films
     → Apply: User watches 2-3 hours per week
     → Apply: User prefers theatrical cuts
  
  4. Social Agent: Incorporate friends' data
     → Check: What action movies do friends like?
     → Apply: Boost movies friends are watching
  
  5. Final Ranking: Combine all signals
     → Return: Top 10 recommendations
  
Result: [Movie A ranked 1st, Movie B ranked 2nd, ...]
```

#### 3. Feedback Integration

```
Explicit Feedback:
  "I don't like spy movies, prefer heist movies"
  → Update user profile: spy_preference = -1, heist_preference = +2
  
Implicit Feedback:
  - User watched Mission Impossible (completion: 95%) → engagement signal
  - User started Fast & Furious (completion: 20%) → not interested
  → Learn: User prefers spy over street racing
  
Reflects in next session:
  → Recommend more spy thrillers
  → De-prioritize racing movies
```

#### 4. Key Metrics

```
Recommendation Metrics:
- Click-to-watch rate: % who actually play recommended movies
- Completion rate: % who finish recommendations
- Rating given: Average user rating of recommendations
- Time to discovery: Minutes to find satisfactory movie

Engagement Metrics:
- Feedback given: % providing feedback (goal: > 50%)
- Session length: Minutes spent in app (goal: > 15 min)
- Return rate: % returning for another session (goal: > 40%)

Business Metrics:
- Subscription retention: % continuing subscription
- Watch-time: Hours watched per user per month
- Churn rate: % canceling subscription
```

---

## Summary & Key Takeaways

| Concept | Key Idea |
|---------|----------|
| **MACRS** | Multi-agent system for personalized recommendations |
| **Planning Framework** | Breaking requests into coordinated agent steps |
| **Feedback Integration** | Capturing user preferences from explicit + implicit signals |
| **Reflection Mechanism** | Learning from sessions to improve future recommendations |
| **Metrics** | Tracking recommendation quality, user satisfaction, system performance |

---

## Next Steps

You now understand how complex multi-agent systems work in production. Coming up:

- **Module 3:** Eureka - How agents autonomously design reward functions
- **Module 4:** Building agents with Google ADK - Implementation deep dive

---

## Additional Resources

- **Tools Mentioned:**
  - [LangChain Agents](https://python.langchain.com/docs/modules/agents/)
  - [AutoGen Multi-Agent Patterns](https://microsoft.github.io/autogen/)

- **Concepts to Explore:**
  - Collaborative filtering (recommendations)
  - Reinforcement learning from feedback (RLHF)
  - Semantic similarity (embedding-based search)

