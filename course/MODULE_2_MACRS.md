# MODULE 2: Multi-Agent Conversational Recommender System (MACRS)

## Scaling from Single Agents to Multi-Agent Systems

In Module 1, we learned how individual agents work through the perception-reasoning-action-reflection cycle. Now we explore how **multiple specialized agents** can coordinate to solve complex problems more effectively than any single agent could.

### The MACRS System: Problem Statement

**Challenge:** Build a conversational system that can:
1. **Understand** diverse user preferences through dialogue
2. **Plan** a sequence of recommendations adaptively
3. **Recommend** items that best match the user's actual needs (not just stated preferences)
4. **Reflect** on successes and failures to improve strategies
5. **Coordinate** multiple agents toward a shared goal

**Key Innovation:** Instead of one monolithic agent trying to do everything, MACRS uses **specialized agents** that each handle a specific responsibility:

```
User Query
    ↓
┌───────────────────────────────────────────────────┐
│          Orchestrator Agent                      │
│  - Routes request to appropriate specialist      │
│  - Manages conversation flow                     │
└───────────────┬───────────────────────────────────┘
                │
    ┌───────────┼───────────┬──────────────┐
    ↓           ↓           ↓              ↓
┌────────┐ ┌────────┐ ┌──────────┐ ┌──────────┐
│Planner │ │Analyzer│ │Recommender│ │Evaluator │
│        │ │        │ │          │ │          │
│- Plan  │ │- Assess│ │- Rank    │ │- Judge   │
│  next  │ │  user  │ │  items   │ │  success │
│  step  │ │  needs │ │          │ │          │
└────────┘ └────────┘ └──────────┘ └──────────┘
    │           │           │              │
    └───────────┼───────────┴──────────────┘
                ↓
            Response
```

### MACRS Architecture

#### Agent 1: Planner Agent
**Responsibility:** Decide what should happen next in the conversation

```python
class PlannerAgent:
    """Plans the conversation strategy."""
    
    def plan_next_action(self, context: ConversationContext) -> Action:
        """
        Reasoning: What is the best next step?
        
        Options:
        1. ASK: Clarify user preferences further
        2. RECOMMEND: Suggest items matching current understanding
        3. REFINE: Ask follow-up questions to improve recommendations
        4. CONCLUDE: End conversation (found satisfactory item)
        """
        
        # Analyze what we know and don't know
        confidence_level = self.assess_understanding(context)
        
        if confidence_level < 0.4:
            # Low confidence: Ask more questions
            return Action(type='ASK', question=self.generate_clarifying_question())
        
        elif confidence_level < 0.7:
            # Medium confidence: Try a recommendation
            return Action(type='RECOMMEND')
        
        else:
            # High confidence: Ready to conclude
            return Action(type='CONCLUDE')
```

**Example Flow:**
- User: "I'm looking for a laptop"
- Planner reasons: We know WHAT (laptop) but not WHY or WHAT FEATURES
- Planner action: ASK about budget and primary use case

#### Agent 2: User Preference Analyzer
**Responsibility:** Understand what the user actually wants

```python
class PreferenceAnalyzer:
    """Analyzes user preferences from dialogue."""
    
    def analyze_preferences(self, user_message: str, history: List[str]) -> Preferences:
        """
        Reasoning: What can we infer about the user's real needs?
        
        Techniques:
        1. Explicit preferences: "I want a laptop under $1000"
        2. Implicit preferences: Rejecting expensive items → price sensitive
        3. Preference drift: User feedback might reveal changing priorities
        4. Contradiction detection: "I want fast AND budget" → need trade-off help
        """
        
        # Extract explicit preferences
        explicit = self.extract_explicit_preferences(user_message)
        
        # Infer implicit preferences from past behavior
        implicit = self.infer_implicit_preferences(history)
        
        # Detect contradictions requiring resolution
        conflicts = self.detect_preference_conflicts(explicit, implicit)
        
        return Preferences(
            explicit=explicit,
            implicit=implicit,
            conflicts=conflicts,
            confidence=self.calculate_confidence(explicit, implicit)
        )
```

**Example:**
```
Turn 1: "I need a laptop"
Explicit: category = laptop
Implicit: none yet

Turn 2: "My budget is $1000"
Explicit: category = laptop, max_price = $1000
Implicit: price-conscious

Turn 3: "But I need it to be fast for video editing"
Explicit: category = laptop, max_price = $1000, use_case = video_editing
Implicit: performance matters, willing to spend within budget for good specs
Conflicts: "fast" + "$1000 budget" might be difficult - may need to explore tradeoffs
```

#### Agent 3: Recommendation Generator
**Responsibility:** Suggest items that match current understanding

```python
class RecommendationGenerator:
    """Generates item recommendations."""
    
    def generate_recommendations(self, 
                                 preferences: Preferences,
                                 inventory: List[Item]) -> List[Recommendation]:
        """
        Reasoning: Which items best match the understood preferences?
        
        Strategy:
        1. Filter: Remove items violating hard constraints (budget, category)
        2. Score: Evaluate remaining items on soft preferences
        3. Rank: Order by overall match quality
        4. Explain: Generate natural language justifications
        """
        
        # Phase 1: Filter by hard constraints
        candidates = [
            item for item in inventory
            if self._meets_hard_constraints(item, preferences)
        ]
        
        if not candidates:
            # No items match - escalate to analyzer for clarification
            return []
        
        # Phase 2: Score by soft preferences
        scored = [
            (item, self._calculate_match_score(item, preferences))
            for item in candidates
        ]
        
        # Phase 3: Rank by score
        ranked = sorted(scored, key=lambda x: x[1], reverse=True)
        
        # Phase 4: Convert to recommendations with explanations
        recommendations = [
            Recommendation(
                item=item,
                score=score,
                explanation=self._generate_explanation(item, preferences)
            )
            for item, score in ranked[:3]  # Top 3 recommendations
        ]
        
        return recommendations
```

**Example Recommendation Explanation:**
```
Item: Dell XPS 13 ($1200)
Score: 0.85
Explanation: "This matches your needs well because:
  ✓ Powerful CPU (handles video editing)
  ✓ Lightweight (portable for travel)
  ✓ Quality screen (good for detailed work)
  ⚠ Slightly over budget (+$200), but worth considering for the performance boost"
```

#### Agent 4: Reflection & Learning Agent
**Responsibility:** Learn from user feedback and outcomes

```python
class ReflectionAgent:
    """Reflects on outcomes and improves strategy."""
    
    def reflect_on_recommendation_outcome(self, 
                                          recommendation: Recommendation,
                                          user_feedback: str,
                                          outcome: 'accepted' | 'rejected') -> Insight:
        """
        Reasoning: What did we learn from this interaction?
        
        Analysis:
        1. Was the recommendation good? (outcome metric)
        2. How confident were we? (confidence calibration)
        3. What would have made it better? (improvement areas)
        4. Update future behavior accordingly
        """
        
        analysis = {
            'recommendation_quality': self._assess_quality(recommendation, outcome),
            'confidence_calibration': self._check_if_confidence_matched_outcome(
                recommendation.score, outcome
            ),
            'failure_analysis': self._analyze_failure_reasons(
                recommendation, user_feedback, outcome
            ),
            'lessons_learned': self._extract_lessons(user_feedback, outcome)
        }
        
        # Store for training improvement models
        self.feedback_history.append(analysis)
        
        return Insight(
            analysis=analysis,
            recommended_action=self._suggest_strategy_adjustment(analysis)
        )
```

**Example Reflection:**
```
Recommendation: Dell XPS 13
User Feedback: "It's too expensive, I really can't go over $900"
Outcome: REJECTED

Reflection:
  Quality: Poor (confidence 0.85, but was rejected)
  Lesson: Budget is a HARD constraint, not soft preference
  Action: Next time, don't recommend items exceeding stated budget
  Future: Treat "I want it under $X" as absolute constraint
```

### The Orchestration Flow: Putting It Together

Here's how all four agents work together:

```python
class MACRSOrchestrator:
    """Orchestrates multi-agent recommendation system."""
    
    def __init__(self):
        self.planner = PlannerAgent()
        self.analyzer = PreferenceAnalyzer()
        self.recommender = RecommendationGenerator()
        self.reflector = ReflectionAgent()
        
        self.context = ConversationContext()
    
    def handle_user_message(self, user_message: str) -> str:
        """
        Process a user message through all agents.
        
        Flow:
        1. ANALYZER: Understand what user wants
        2. PLANNER: Decide what to do next
        3. RECOMMENDER: If plan is to recommend, get items
        4. REFLECTOR: If had prior recommendation, learn from feedback
        """
        
        # Step 1: Analyzer - What does the user want?
        preferences = self.analyzer.analyze_preferences(
            user_message,
            self.context.history
        )
        
        # Update context
        self.context.update_preferences(preferences)
        self.context.add_message('user', user_message)
        
        # Step 2: Planner - What should we do?
        plan = self.planner.plan_next_action(self.context)
        
        # Step 3: Recommender - Execute plan if it's RECOMMEND
        response = None
        if plan.action_type == 'RECOMMEND':
            recommendations = self.recommender.generate_recommendations(
                preferences,
                self.context.inventory
            )
            
            if recommendations:
                # Pick best recommendation
                best = recommendations[0]
                self.context.last_recommendation = best
                
                response = f"Based on what you've told me, I recommend {best.item.name}. {best.explanation}"
            else:
                response = "I need to understand your needs better. What's most important to you?"
        
        elif plan.action_type == 'ASK':
            response = plan.question
        
        elif plan.action_type == 'CONCLUDE':
            response = "I'm glad we found what works for you!"
        
        # Step 4: Reflector - If we had prior recommendation, learn
        if hasattr(self.context, 'last_recommendation') and self.context.last_recommendation:
            # Infer user's reaction to previous recommendation
            reaction = self._infer_reaction(user_message)
            
            insight = self.reflector.reflect_on_recommendation_outcome(
                self.context.last_recommendation,
                user_message,
                reaction
            )
            self.context.add_insight(insight)
        
        self.context.add_message('agent', response)
        return response
    
    def _infer_reaction(self, user_message: str) -> str:
        """Did user accept or reject the recommendation?"""
        message_lower = user_message.lower()
        
        if any(word in message_lower for word in ['like', 'good', 'yes', 'sounds', 'perfect']):
            return 'accepted'
        elif any(word in message_lower for word in ['no', 'don\'t', 'too', 'hate', 'bad']):
            return 'rejected'
        else:
            return 'neutral'
```

### Key Advantages of MACRS

| Advantage | Why It Matters | Example |
|-----------|----------------|---------|
| **Specialization** | Each agent is expert at their task | Analyzer focuses only on preference understanding, not recommendations |
| **Transparency** | Can see reasoning of each agent | "Planner says ASK because confidence is 0.3" |
| **Modularity** | Easy to improve individual agents | Upgrade recommendation algorithm without touching planner |
| **Scalability** | Easy to add new agents | Add a "Price Negotiator" agent if system supports haggling |
| **Robustness** | Failure of one agent doesn't break system | Bad recommendation doesn't crash planner |

### Real-World Challenges Solved

**Challenge 1: Multi-step Reasoning**
- Problem: Finding the right laptop requires multiple decisions (budget → use case → brand → specific model)
- Solution: Planner agent breaks it into sequential steps

**Challenge 2: User Understanding**
- Problem: Users don't always state their real needs ("I want cheap" but means "I want value")
- Solution: Analyzer agent infers implicit preferences from behavior

**Challenge 3: Adaptation**
- Problem: What works early in conversation (ask questions) doesn't work late (make recommendations)
- Solution: Planner adjusts strategy based on confidence level

**Challenge 4: Continuous Improvement**
- Problem: Same mistakes repeated if system doesn't learn
- Solution: Reflector agent analyzes failures and adjusts future behavior

---

## Code Example: Running MACRS

See `/agents/examples/macrs_agent.py` for a working implementation.

```bash
cd agents
python examples/macrs_agent.py
```

**Example Conversation:**
```
You: I'm looking for a laptop
Agent: To help you find the right one, what's your budget?

You: Under $1000
Agent: Got it. What will you mainly use it for?

You: Mostly video editing and some coding
Agent: I recommend the Dell XPS 13. It has a powerful processor for editing, great screen, and is very portable. It's $1200, slightly over budget, but the performance boost is worth considering.

You: That's more than I wanted to spend
Agent [Reflects]: Budget is a hard constraint. Next time, filter out items exceeding budget.
Agent: Let me suggest the ThinkPad X1 instead - it's $899 and has the performance you need.

You: Perfect! I'll take it.
Agent [Reflects]: Good recommendation - user accepted. ThinkPad is good for video editing. Reinforce this choice.
```

---

**Next Module: Module 3 - NVIDIA's Eureka Learning Agent**
