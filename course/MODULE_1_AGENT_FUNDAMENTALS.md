# MODULE 1: Agent Fundamentals

## Understanding AI Agents: From Models to Autonomous Systems

### What is an AI Agent?

An **AI agent** is an autonomous system that perceives its environment, reasons about it, and takes actions to achieve specified goals. Unlike traditional machine learning models that passively transform inputs to outputs, agents actively interact with their environment across multiple steps.

#### Key Distinction: Models vs Agents

**Traditional ML Model:**
```
Input → Model → Output
(One-shot inference, no memory, no state)
```

**AI Agent:**
```
Environment → Perception → Reasoning → Action → Environment Update → (loop)
(Multi-step, maintains state, adapts behavior)
```

### Core Components of AI Agents

Every agent system consists of four essential components working in concert:

#### 1. **Perception** (Environment Sensing)
The agent observes and interprets its environment.

**Example:**
```python
class PerceptionModule:
    def perceive_environment(self) -> dict:
        """Gather environmental information."""
        return {
            'user_query': 'Find me a good laptop',
            'available_items': ['Laptop A', 'Laptop B'],
            'user_preferences': {'budget': 1000, 'brand': 'Dell'},
            'conversation_history': [...]
        }
```

**Real-world Application (MACRS):**
In a conversational recommendation system, perception includes:
- Understanding user questions
- Tracking conversation context
- Monitoring user reactions to suggestions
- Detecting preference changes

#### 2. **Reasoning** (Decision-Making)
The agent uses its knowledge, models, and goals to decide what to do next.

**Example:**
```python
class ReasoningModule:
    def reason_about_action(self, perception: dict) -> str:
        """Decide next action based on perception."""
        
        # Strategy: Analyze user preferences and available items
        user_prefs = perception['user_preferences']
        items = perception['available_items']
        
        # Reasoning: Which item best matches preferences?
        best_match = self.find_best_match(items, user_prefs)
        
        # Decide: What action should we take?
        if self.confidence(best_match) > 0.8:
            return 'recommend'  # High confidence
        else:
            return 'ask_for_clarification'  # Need more info
```

**Real-world Application (Eureka):**
In reward learning, reasoning generates candidate reward functions:
```python
class RewardReasoning:
    def generate_reward_candidates(self, task_description: str) -> List[str]:
        """Generate possible reward functions for the task."""
        # LLM reasons about what makes a good reward
        # - What behaviors should be encouraged?
        # - How to measure success?
        # - What penalties prevent undesired behavior?
        
        candidates = [
            "reward = forward_speed - penalty_energy_use",
            "reward = forward_speed + stability_bonus - fall_penalty",
            # ... more candidates
        ]
        return candidates
```

#### 3. **Action** (Environment Interaction)
The agent executes its decision and modifies the environment.

**Example:**
```python
class ActionModule:
    def take_action(self, decision: str, perception: dict) -> dict:
        """Execute action in the environment."""
        
        if decision == 'recommend':
            item = perception['best_match']
            # Action: Present recommendation to user
            return {
                'action_type': 'recommend',
                'item': item,
                'explanation': f"I think you'll like {item} because..."
            }
        elif decision == 'ask_for_clarification':
            # Action: Ask a clarifying question
            return {
                'action_type': 'ask',
                'question': 'What matters most to you: price or performance?'
            }
```

**Real-world Application (Web Agents):**
In web automation, actions interact with websites:
```python
class WebActions:
    def take_action(self, decision: str):
        """Execute action on web page."""
        if decision == 'click_button':
            self.page.click('button.search')
        elif decision == 'fill_form':
            self.page.fill('input.search-box', 'query text')
        elif decision == 'extract_data':
            return self.page.query_selector('.product-price')
```

#### 4. **Reflection** (Learning & Improvement)
The agent observes outcomes and adjusts future behavior.

**Example:**
```python
class ReflectionModule:
    def reflect_on_outcome(self, action: dict, feedback: dict) -> str:
        """Learn from action outcomes."""
        
        user_feedback = feedback.get('user_response')
        
        if user_feedback == 'accepted':
            # Positive: This strategy works
            return "The recommendation was good. Similar preferences = recommendation acceptance."
        elif user_feedback == 'rejected':
            # Negative: Need different approach
            return "User rejected the recommendation. Need to understand price sensitivity better."
        
        # Update internal model for next iteration
        self.update_strategy(user_feedback)
```

**Real-world Application (Eureka Reflection):**
Agents learn which reward functions lead to better policies:
```python
class RewardReflection:
    def reflect_on_training_results(self, results: dict) -> str:
        """Analyze which reward functions worked best."""
        
        analysis = f"""
        Analysis of training iteration:
        - Best reward: {results['best_reward']}
        - Score improved by: {results['improvement']}%
        - Policy learned: {results['policy_description']}
        
        Insights for next iteration:
        - {results['insight_1']}
        - {results['insight_2']}
        """
        return analysis
```

### The Agent Loop: Perception → Reasoning → Action → Reflection

These four components create a continuous cycle:

```
┌─────────────────────────────────────────────────────────────┐
│                       AGENT CYCLE                           │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  1. PERCEPTION: Sense environment & context                │
│     ↓                                                        │
│  2. REASONING: Analyze & plan next action                  │
│     ↓                                                        │
│  3. ACTION: Execute decision in environment                │
│     ↓                                                        │
│  4. REFLECTION: Learn from outcome                         │
│     ↓                                                        │
│  5. REPEAT: Use insights to improve next cycle             │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### Full Agent Implementation Example

Here's a complete agent implementing all four components:

```python
class SimpleRecommendationAgent:
    """A conversational recommendation agent combining all components."""
    
    def __init__(self):
        self.conversation_history = []
        self.learned_preferences = {}
        self.recommendation_scores = {}
    
    def perceive(self) -> dict:
        """PERCEPTION: Gather current state."""
        return {
            'user_input': self.get_latest_user_message(),
            'inventory': self.load_inventory(),
            'user_profile': self.learned_preferences,
            'conversation': self.conversation_history
        }
    
    def reason(self, perception: dict) -> dict:
        """REASONING: Decide next action."""
        
        # Parse user intent
        intent = self.extract_intent(perception['user_input'])
        
        if intent == 'asking_for_recommendation':
            # Strategy: Find best matching items
            candidates = self.find_matching_items(perception)
            best = max(candidates, key=lambda x: x['score'])
            
            return {
                'action': 'recommend',
                'item': best,
                'confidence': best['score']
            }
        
        elif intent == 'providing_feedback':
            # Strategy: Update preferences based on feedback
            self.learned_preferences.update(
                self.extract_preference_feedback(perception['user_input'])
            )
            return {
                'action': 'acknowledge',
                'message': 'Got it! I\'ve updated my understanding of your preferences.'
            }
        
        else:
            # Default: Ask clarifying question
            return {
                'action': 'clarify',
                'message': 'Could you tell me more about what you\'re looking for?'
            }
    
    def act(self, decision: dict) -> dict:
        """ACTION: Execute in environment."""
        
        if decision['action'] == 'recommend':
            # Present recommendation to user
            response = f"I think you'd like {decision['item']['name']}. It has: {decision['item']['features']}"
            self.send_to_user(response)
            
            return {
                'sent_message': response,
                'recommended_item': decision['item']
            }
        
        elif decision['action'] == 'acknowledge':
            self.send_to_user(decision['message'])
            return {'status': 'acknowledged'}
        
        elif decision['action'] == 'clarify':
            self.send_to_user(decision['message'])
            return {'status': 'waiting_for_response'}
    
    def reflect(self, action_outcome: dict) -> None:
        """REFLECTION: Learn from outcome."""
        
        # Get user response to our action
        user_response = self.wait_for_user_input()
        
        if action_outcome.get('recommended_item'):
            # We made a recommendation - track its performance
            item_id = action_outcome['recommended_item']['id']
            
            if 'accepted' in user_response.lower():
                # Success: Increase weight of features that led here
                self.boost_recommendation_model(action_outcome['recommended_item'])
                self.recommendation_scores[item_id] = \
                    self.recommendation_scores.get(item_id, 0) + 1
            else:
                # Failure: Adjust model to avoid similar recommendations
                self.penalize_recommendation_model(action_outcome['recommended_item'])
                self.recommendation_scores[item_id] = \
                    self.recommendation_scores.get(item_id, 0) - 0.5
    
    def run_conversation(self):
        """Main loop: Perception → Reasoning → Action → Reflection."""
        
        while True:
            # 1. PERCEPTION
            perception = self.perceive()
            
            # 2. REASONING
            decision = self.reason(perception)
            
            # 3. ACTION
            outcome = self.act(decision)
            
            # 4. REFLECTION
            self.reflect(outcome)
            
            # Check if conversation should end
            if self.should_end_conversation():
                break
```

### Why This Architecture Matters

1. **Autonomous Behavior**: Agents don't just respond to inputs; they proactively work toward goals
2. **Continuous Improvement**: Reflection enables learning across interactions
3. **Adaptability**: Agents adjust to changing environments and user preferences
4. **Transparency**: Each component can be monitored and improved independently
5. **Modularity**: Each component can be swapped or enhanced

### Real-World Challenges

Building effective agents faces several key challenges:

#### 1. **Reasoning Under Uncertainty**
- Agents must decide with incomplete information
- Solution: Confidence-based decision making, uncertainty quantification

#### 2. **Balancing Exploration vs Exploitation**
- Should the agent try new strategies or stick with proven ones?
- Solution: Reinforcement learning techniques, epsilon-greedy policies

#### 3. **Safety and Alignment**
- How to ensure agents don't harm users or the system?
- Solution: Guardrails, human oversight, constrained reasoning

#### 4. **Scaling Complexity**
- How to handle multi-step reasoning and long-horizon planning?
- Solution: Hierarchical agents, planning frameworks, state abstraction

#### 5. **Multi-Agent Coordination**
- How do multiple agents work together effectively?
- Solution: Communication protocols, shared goals, negotiation

### Next Steps

In this module, you've learned:
- ✅ What distinguishes agents from traditional ML models
- ✅ The four core components: Perception, Reasoning, Action, Reflection
- ✅ How these components form a continuous improvement loop
- ✅ Real-world challenges in agent design

**In the next section, we'll explore:**
- Orchestration patterns for managing agent behavior
- Safety and trustworthiness mechanisms
- Multi-agent coordination strategies

---

## Code Examples: Running Agents

### Example 1: Simple Recommendation Agent

See `/agents/examples/recommendation_agent.py` for a working implementation.

```bash
cd agents
python examples/recommendation_agent.py
```

### Example 2: Web Navigation Agent

See `/agents/examples/web_agent.py` for browser automation.

```bash
python examples/web_agent.py
```

### Challenge: Build Your Own Agent

Implement a custom agent in `/agents/examples/my_agent.py` with:
- [ ] Perception module (sense environment)
- [ ] Reasoning module (make decisions)
- [ ] Action module (affect environment)
- [ ] Reflection module (learn from outcomes)

---

**Next Module: Module 2 - Multi-Agent Conversational Recommender Systems (MACRS)**
