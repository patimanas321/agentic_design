"""
Simple Recommendation Agent - MODULE 1 Example

A working agent implementing:
- Perception (gather environment state)
- Reasoning (decide what to do)
- Action (interact with environment)
- Reflection (learn from outcomes)

Usage:
    python recommendation_agent.py
"""

from typing import Dict, List, Optional
import json
from dataclasses import dataclass, asdict
from enum import Enum


class Intent(Enum):
    """User intents our agent can recognize."""
    ASK_FOR_RECOMMENDATION = "asking_for_recommendation"
    PROVIDE_FEEDBACK = "providing_feedback"
    CLARIFY = "clarify"
    END_CONVERSATION = "end_conversation"
    UNKNOWN = "unknown"


@dataclass
class Item:
    """Represents an item in our inventory."""
    id: str
    name: str
    price: float
    category: str
    features: List[str]
    score: float = 0.0


@dataclass
class Perception:
    """What the agent perceives from the environment."""
    user_input: str
    intent: Intent
    inventory: List[Item]
    user_preferences: Dict
    conversation_history: List[str]


@dataclass
class Decision:
    """What the agent decides to do."""
    action: str  # 'recommend', 'acknowledge', 'clarify', 'end'
    reasoning: str
    recommendation: Optional[Item] = None
    message: Optional[str] = None


class SimpleRecommendationAgent:
    """A conversational recommendation agent."""
    
    def __init__(self):
        """Initialize the agent."""
        self.conversation_history: List[str] = []
        self.learned_preferences: Dict[str, any] = {
            'budget_range': (0, 10000),
            'preferred_brands': [],
            'important_features': [],
            'price_sensitivity': 'medium'
        }
        self.recommendation_scores: Dict[str, float] = {}
        self.interaction_count = 0
    
    # =====================================
    # 1. PERCEPTION: Gather Environment
    # =====================================
    
    def perceive(self, user_input: str) -> Perception:
        """
        PERCEPTION PHASE: Gather information about current state.
        
        Args:
            user_input: What the user just said
            
        Returns:
            Perception object containing all relevant information
        """
        
        # Gather inventory
        inventory = self._load_inventory()
        
        # Understand user intent
        intent = self._extract_intent(user_input)
        
        # Return perception
        perception = Perception(
            user_input=user_input,
            intent=intent,
            inventory=inventory,
            user_preferences=self.learned_preferences.copy(),
            conversation_history=self.conversation_history.copy()
        )
        
        return perception
    
    # =====================================
    # 2. REASONING: Decide What To Do
    # =====================================
    
    def reason(self, perception: Perception) -> Decision:
        """
        REASONING PHASE: Analyze perception and decide next action.
        
        Args:
            perception: Environmental state from perception phase
            
        Returns:
            Decision object describing what action to take
        """
        
        # Dispatch to appropriate strategy based on intent
        if perception.intent == Intent.ASK_FOR_RECOMMENDATION:
            return self._reason_recommendation(perception)
        
        elif perception.intent == Intent.PROVIDE_FEEDBACK:
            return self._reason_feedback(perception)
        
        elif perception.intent == Intent.END_CONVERSATION:
            return Decision(
                action='end',
                reasoning='User indicated conversation should end',
                message='Thank you for chatting! Goodbye!'
            )
        
        else:  # CLARIFY or UNKNOWN
            return Decision(
                action='clarify',
                reasoning='User intent unclear, need more information',
                message='Could you tell me more about what you\'re looking for?'
            )
    
    def _reason_recommendation(self, perception: Perception) -> Decision:
        """Reasoning strategy when user asks for a recommendation."""
        
        # Find items matching user preferences
        candidates = self._find_matching_items(perception)
        
        if not candidates:
            return Decision(
                action='clarify',
                reasoning='No items match current preferences',
                message='I didn\'t find anything matching your criteria. Can you tell me more?'
            )
        
        # Score and rank candidates
        ranked = sorted(candidates, key=lambda x: x.score, reverse=True)
        best = ranked[0]
        
        # Decide action based on confidence
        if best.score >= 0.7:
            reasoning = f"Found strong match: {best.name} matches {best.score:.0%} of preferences"
            return Decision(
                action='recommend',
                reasoning=reasoning,
                recommendation=best,
                message=f"I think you'd like the {best.name}! It's {best.price}$ and has: {', '.join(best.features)}"
            )
        else:
            reasoning = f"Found potential match but confidence ({best.score:.0%}) is medium"
            return Decision(
                action='clarify',
                reasoning=reasoning,
                message=f"The {best.name} could work, but tell me: what's most important to you?"
            )
    
    def _reason_feedback(self, perception: Perception) -> Decision:
        """Reasoning strategy when user provides feedback."""
        
        return Decision(
            action='acknowledge',
            reasoning='User provided feedback, update preferences',
            message='Got it! I\'ve updated my understanding of what you like.'
        )
    
    # =====================================
    # 3. ACTION: Interact with Environment
    # =====================================
    
    def act(self, decision: Decision) -> Dict:
        """
        ACTION PHASE: Execute the decision in the environment.
        
        Args:
            decision: What we decided to do
            
        Returns:
            Outcome of the action
        """
        
        print(f"\n[AGENT ACTION] {decision.action.upper()}")
        print(f"  Reasoning: {decision.reasoning}")
        
        if decision.message:
            print(f"  Response: {decision.message}\n")
        
        # Record action outcome
        outcome = {
            'action': decision.action,
            'message': decision.message,
            'recommended_item': asdict(decision.recommendation) if decision.recommendation else None,
            'timestamp': self.interaction_count
        }
        
        return outcome
    
    # =====================================
    # 4. REFLECTION: Learn from Outcomes
    # =====================================
    
    def reflect(self, action_outcome: Dict, user_feedback: str) -> None:
        """
        REFLECTION PHASE: Learn from action outcomes.
        
        Args:
            action_outcome: Result of our action
            user_feedback: User's response to our action
        """
        
        print("[AGENT REFLECTION]")
        
        if action_outcome['action'] == 'recommend' and action_outcome['recommended_item']:
            item_id = action_outcome['recommended_item']['id']
            item_name = action_outcome['recommended_item']['name']
            
            if 'accept' in user_feedback.lower() or 'like' in user_feedback.lower():
                # SUCCESS: User accepted our recommendation
                print(f"  ✓ Recommendation '{item_name}' was accepted!")
                print(f"  → Boosting this item in future recommendations")
                
                # Increase item's reputation
                self.recommendation_scores[item_id] = \
                    self.recommendation_scores.get(item_id, 0) + 2
                
                # Learn: Reinforce the features of this item
                self._reinforce_features(action_outcome['recommended_item'])
            
            else:
                # FAILURE: User rejected our recommendation
                print(f"  ✗ Recommendation '{item_name}' was rejected")
                print(f"  → Penalizing this item and learning from mistake")
                
                # Decrease item's reputation
                self.recommendation_scores[item_id] = \
                    self.recommendation_scores.get(item_id, 0) - 1
                
                # Learn: Analyze why we failed
                self._analyze_rejection(action_outcome['recommended_item'], user_feedback)
        
        elif action_outcome['action'] == 'acknowledge':
            # Extract preferences from user feedback
            self._extract_preferences_from_feedback(user_feedback)
            print(f"  → Updated preferences based on user feedback")
        
        print()
    
    # =====================================
    # Main Conversation Loop
    # =====================================
    
    def run_conversation(self):
        """Main loop: Perception → Reasoning → Action → Reflection → Repeat."""
        
        print("=" * 60)
        print("SIMPLE RECOMMENDATION AGENT")
        print("=" * 60)
        print("\nAgent initialized. Starting conversation loop...\n")
        
        while True:
            self.interaction_count += 1
            
            # Get user input
            user_input = input("You: ").strip()
            
            if not user_input:
                continue
            
            # 1. PERCEPTION: Gather state
            perception = self.perceive(user_input)
            self.conversation_history.append(user_input)
            
            # 2. REASONING: Decide action
            decision = self.reason(perception)
            
            # 3. ACTION: Execute decision
            outcome = self.act(decision)
            
            # 4. REFLECTION: Learn from outcome
            if decision.action != 'end':
                # Get user response to our action
                user_response = input("You: ").strip()
                self.conversation_history.append(user_response)
                
                # Learn from the outcome
                self.reflect(outcome, user_response)
            else:
                break
        
        print("\n" + "=" * 60)
        print("Conversation ended. Summary:")
        print("=" * 60)
        self._print_summary()
    
    # =====================================
    # Helper Methods
    # =====================================
    
    def _load_inventory(self) -> List[Item]:
        """Load available items."""
        return [
            Item(
                id='laptop_1',
                name='Dell XPS 13',
                price=999,
                category='laptop',
                features=['portable', 'fast', 'lightweight'],
            ),
            Item(
                id='laptop_2',
                name='MacBook Pro',
                price=1299,
                category='laptop',
                features=['premium', 'fast', 'ecosystem'],
            ),
            Item(
                id='laptop_3',
                name='ThinkPad X1',
                price=899,
                category='laptop',
                features=['durable', 'keyboard', 'business'],
            ),
            Item(
                id='laptop_4',
                name='ASUS VivoBook',
                price=599,
                category='laptop',
                features=['budget-friendly', 'colorful', 'light'],
            ),
        ]
    
    def _extract_intent(self, text: str) -> Intent:
        """Determine what the user is trying to do."""
        text_lower = text.lower()
        
        keywords_recommendation = ['recommend', 'suggest', 'find', 'looking for', 'want', 'need']
        keywords_feedback = ['like', 'love', 'hate', 'dislike', 'prefer', 'prefer']
        keywords_end = ['bye', 'exit', 'quit', 'done', 'thank']
        
        if any(kw in text_lower for kw in keywords_recommendation):
            return Intent.ASK_FOR_RECOMMENDATION
        elif any(kw in text_lower for kw in keywords_feedback):
            return Intent.PROVIDE_FEEDBACK
        elif any(kw in text_lower for kw in keywords_end):
            return Intent.END_CONVERSATION
        else:
            return Intent.UNKNOWN
    
    def _find_matching_items(self, perception: Perception) -> List[Item]:
        """Find items matching user preferences."""
        
        min_price, max_price = perception.user_preferences['budget_range']
        
        matching = []
        for item in perception.inventory:
            # Check price
            if not (min_price <= item.price <= max_price):
                continue
            
            # Score based on preferences
            score = 0.5  # Base score
            
            # Bonus for preferred features
            for feature in perception.user_preferences['important_features']:
                if feature in item.features:
                    score += 0.2
            
            # Bonus for preferred brands
            for brand in perception.user_preferences['preferred_brands']:
                if brand.lower() in item.name.lower():
                    score += 0.2
            
            item.score = score
            matching.append(item)
        
        return matching
    
    def _reinforce_features(self, item: Dict) -> None:
        """Learn features from successful recommendations."""
        for feature in item['features']:
            if feature not in self.learned_preferences['important_features']:
                self.learned_preferences['important_features'].append(feature)
    
    def _analyze_rejection(self, item: Dict, feedback: str) -> None:
        """Learn why a recommendation was rejected."""
        # Simple analysis
        if 'expensive' in feedback.lower():
            min_price, max_price = self.learned_preferences['budget_range']
            self.learned_preferences['budget_range'] = (min_price, item['price'] - 100)
            print(f"    - Adjusted budget range to below ${item['price']}")
        
        if 'features' in feedback.lower():
            print(f"    - Noted: User wants different features")
    
    def _extract_preferences_from_feedback(self, feedback: str) -> None:
        """Extract preferences from user feedback."""
        
        # Simple extraction logic
        if 'portability' in feedback.lower() or 'portable' in feedback.lower():
            if 'portable' not in self.learned_preferences['important_features']:
                self.learned_preferences['important_features'].append('portable')
        
        if 'performance' in feedback.lower() or 'fast' in feedback.lower():
            if 'fast' not in self.learned_preferences['important_features']:
                self.learned_preferences['important_features'].append('fast')
        
        if 'budget' in feedback.lower() or 'cheap' in feedback.lower():
            self.learned_preferences['price_sensitivity'] = 'high'
    
    def _print_summary(self) -> None:
        """Print conversation summary."""
        print(f"\nConversations: {self.interaction_count}")
        print(f"Learned Preferences: {json.dumps(self.learned_preferences, indent=2)}")
        print(f"Recommendation Scores: {self.recommendation_scores}")


# ========================================
# Example: Running the Agent
# ========================================

if __name__ == '__main__':
    agent = SimpleRecommendationAgent()
    
    try:
        agent.run_conversation()
    except KeyboardInterrupt:
        print("\n\nConversation interrupted by user.")
        agent._print_summary()
