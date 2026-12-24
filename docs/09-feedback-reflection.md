# Module 3.3: Feedback and Reflection

## Why Feedback Matters

Agents that never get feedback stagnate. They repeat mistakes, miss improvements, and don't adapt to changing circumstances. Effective feedback mechanisms are what transform good agents into great ones.

Feedback serves multiple purposes: it tells agents when they made mistakes, it provides examples of what good looks like, it reveals patterns in failures, and it enables continuous improvement.

## Types of Feedback

**Explicit Feedback**: Users directly rate or comment on agent performance. "This recommendation was perfect (5 stars)" or "This didn't address my question." Direct but requires effort from users.

**Implicit Feedback**: Inferred from user behavior. If a user clicks a recommendation and buys something, that's positive feedback. If they ignore recommendations, that's negative feedback. Passive collection but signals can be noisy.

**Comparative Feedback**: User compares two options. "I preferred recommendation A over B because..." This directly teaches preferences.

**Outcome Feedback**: After the agent's recommendation is acted on, observe results. "That restaurant recommendation was great—food was excellent!" or "That laptop you suggested has reliability issues." Ground truth but delayed.

```python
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
class ReflectiveAgent:
    def __init__(self, base_agent):
        self.agent = base_agent
        self.reflection_log = []
        self.learned_patterns = []
    
    def run_with_reflection(self, goal):
        # Execute task
        result = self.agent.run(goal)
        
        # Collect feedback asynchronously
        feedback_future = self.collect_feedback_async(result)
        
        return {
            "result": result,
            "on_feedback": lambda fb: self.reflect_and_learn(goal, result, fb)
        }
    
    def reflect_and_learn(self, goal, result, feedback):
        """Reflect on performance given feedback"""
        
        if feedback["rating"] < 3:
            # Failed to satisfy user, reflect on why
            reflection = self.simple_reflection(goal, result, feedback)
            
            # Analyze causal factors
            causes = self.identify_causes(goal, result, reflection)
            
            # Extract learnable patterns
            pattern = self.extract_pattern(causes)
            self.learned_patterns.append(pattern)
            
            # Update agent behavior
            self.agent.incorporate_pattern(pattern)
            
            self.reflection_log.append({
                "goal": goal,
                "result": result,
                "feedback": feedback,
                "reflection": reflection,
                "causes": causes,
                "pattern": pattern
            })
    
    def simple_reflection(self, goal, result, feedback):
        prompt = f"""
        Goal: {goal}
        My recommendation: {result}
        User feedback: {feedback['comment']}
        
        What went wrong with my recommendation?
        """
        return self.agent.model.reflect(prompt)
    
    def identify_causes(self, goal, result, reflection):
        """Identify root causes of failure"""
        causes = []
        
        # Analyze conversation history
        if "insufficient_information" in reflection.lower():
            causes.append("didn't ask clarifying questions")
        
        if "wrong_preference" in reflection.lower():
            causes.append("misunderstood user preferences")
        
        if "outdated_data" in reflection.lower():
            causes.append("used stale product information")
        
        return causes
    
    def extract_pattern(self, causes):
        """Extract reusable lesson"""
        # If common cause appears multiple times, it's a pattern to address
        return {
            "causes": causes,
            "lesson": self.generate_lesson(causes),
            "applies_to": self.determine_scope(causes)
        }
    
    def generate_lesson(self, causes):
        cause_text = ", ".join(causes)
        return f"When addressing queries related to {self.scope}, pay attention to: {cause_text}"
```

## Adaptive Conversations

As agents gather feedback, they should adapt their conversation strategies:

**Question Ordering**: If certain questions consistently reveal important information, ask them earlier.

**Clarification Depth**: If users often misunderstand recommendations, ask deeper clarifying questions.

**Explanation Style**: If users prefer concise explanations, give shorter ones. If they want details, provide more.

```python
class AdaptiveDialogueAgent:
    def __init__(self):
        self.dialogue_patterns = {}
        self.user_preferences = {}  # Learned from feedback
        self.effectiveness_metrics = {}
    
    def learn_question_effectiveness(self, question, resulted_in_success):
        """Track which questions lead to good outcomes"""
        if question not in self.effectiveness_metrics:
            self.effectiveness_metrics[question] = {"success": 0, "total": 0}
        
        self.effectiveness_metrics[question]["total"] += 1
        if resulted_in_success:
            self.effectiveness_metrics[question]["success"] += 1
    
    def get_recommended_questions(self, context):
        """Select questions most likely to succeed"""
        all_questions = self.get_available_questions(context)
        
        # Score by effectiveness
        scored = []
        for q in all_questions:
            metrics = self.effectiveness_metrics.get(q, {"success": 0, "total": 0})
            if metrics["total"] > 0:
                score = metrics["success"] / metrics["total"]
            else:
                score = 0.5  # Neutral if untested
            scored.append((q, score))
        
        # Return highest-scoring questions first
        scored.sort(key=lambda x: x[1], reverse=True)
        return [q for q, score in scored]
    
    def adapt_explanation_style(self, user_id):
        """Get user's preferred explanation style"""
        if user_id in self.user_preferences:
            return self.user_preferences[user_id]["explanation_style"]
        
        # Default to balanced if unknown
        return "balanced"
```

## Learning from Failures

Systematic analysis of failures creates opportunities to improve:

**Single Failure Analysis**: Why did this specific recommendation fail?

**Pattern Analysis**: Are there types of recommendations that consistently fail?

**Root Cause Analysis**: What systemic issues cause failures?

```python
class FailureAnalyzer:
    def __init__(self, agent):
        self.agent = agent
        self.failures = []
        self.failure_patterns = {}
    
    def record_failure(self, goal, result, feedback):
        failure = {
            "goal": goal,
            "result": result,
            "feedback": feedback,
            "timestamp": time.time()
        }
        self.failures.append(failure)
        
        self.analyze_failure(failure)
    
    def analyze_failure(self, failure):
        # Categorize the failure
        category = self.categorize(failure)
        
        if category not in self.failure_patterns:
            self.failure_patterns[category] = []
        
        self.failure_patterns[category].append(failure)
    
    def categorize(self, failure):
        """Determine type of failure"""
        feedback_text = failure["feedback"].get("comment", "").lower()
        
        if "too expensive" in feedback_text:
            return "budget"
        elif "doesn't have" in feedback_text or "missing" in feedback_text:
            return "feature_missing"
        elif "not applicable" in feedback_text:
            return "context_mismatch"
        else:
            return "other"
    
    def report_failures_by_type(self):
        """Generate report of failure patterns"""
        report = {}
        for category, failures in self.failure_patterns.items():
            report[category] = {
                "count": len(failures),
                "percentage": len(failures) / len(self.failures) * 100 if self.failures else 0
            }
        
        return report
    
    def suggest_improvements(self):
        """Based on failures, suggest how to improve"""
        report = self.report_failures_by_type()
        
        suggestions = []
        
        if report.get("budget", {}).get("count", 0) > 5:
            suggestions.append("Ask about budget constraints earlier in the conversation")
        
        if report.get("feature_missing", {}).get("count", 0) > 5:
            suggestions.append("Generate more diverse options with different feature combinations")
        
        if report.get("context_mismatch", {}).get("count", 0) > 5:
            suggestions.append("Better understand user context before making recommendations")
        
        return suggestions
```

## Feedback Loops in Agent Improvement

The complete cycle: Execution → Feedback → Reflection → Learning → Improved Execution

```python
class ContinuousImprovementLoop:
    def __init__(self, agent):
        self.agent = agent
        self.iteration = 0
        self.performance_history = []
    
    def run_iteration(self):
        self.iteration += 1
        
        # 1. EXECUTION: Run agent on tasks
        tasks = get_evaluation_tasks()
        results = []
        for task in tasks:
            result = self.agent.run(task)
            results.append(result)
        
        # 2. FEEDBACK: Collect evaluation
        evaluations = evaluate_results(results)
        
        # 3. REFLECTION: Analyze what happened
        analysis = reflect_on_performance(results, evaluations)
        
        # 4. LEARNING: Extract insights and patterns
        improvements = identify_improvements(analysis)
        
        # 5. IMPROVED EXECUTION: Update agent
        for improvement in improvements:
            self.agent.apply_improvement(improvement)
        
        # Track progress
        performance = {
            "iteration": self.iteration,
            "avg_rating": sum(e["rating"] for e in evaluations) / len(evaluations),
            "improvements": improvements
        }
        self.performance_history.append(performance)
        
        # Return progress
        return performance
```

## Key Takeaways

- Explicit feedback is direct but requires effort; implicit feedback is passive but noisy
- Reflection bridges feedback and improvement—analyzing why failures occurred
- Adaptive agents learn from interactions and improve dialogue strategies
- Systematic failure analysis identifies patterns and opportunities for improvement
- Continuous improvement loops create agents that get better over time
- Different feedback types (outcome, comparative, implicit) provide different signals
- Learned patterns should be tested and validated before full adoption

## See Also

- Module 3.1: MACRS Framework - Goal-directed dialogue with feedback
- Module 1.5: Design Strategies - Building robust systems
- Module 2: Building Trustworthy Agents - Monitoring and verification
