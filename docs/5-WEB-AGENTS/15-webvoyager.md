# Module 5.2: 🕸️ WebVoyager Architecture

---

## 🎯 What is WebVoyager?

WebVoyager is a web agent framework that uses a multimodal ReAct loop to navigate websites. It combines vision understanding, language reasoning, and tool use to complete complex web tasks.

The key innovation of WebVoyager is treating web navigation as a reasoning problem: rather than hand-coding sequences of clicks, the agent reasons about what needs to happen and how to accomplish it using available tools (browser interactions).

---

## 🔄 The WebVoyager Loop

Similar to the ReAct pattern, WebVoyager cycles through:

**Observation**: Take a screenshot and extract page structure. What's on the page?

**Thought**: Reason about what needs to happen next. "To book a flight, I need to enter dates and search."

**Action**: Execute a browser interaction—click, type, scroll. The action is based on reasoning about the current state and goal.

**Observation**: See what changed. Did my click work?

---

```python
import asyncio
from typing import Dict, Any, List
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient

class WebVoyagerMAF:
    """WebVoyager using MAF for autonomous web navigation."""
    
    def __init__(self) -> None:
        # Vision agent understands screenshots
        self.vision_agent = Agent(
            client=OpenAIChatClient(),
            name="VisionAnalyzer",
            instructions="Analyze screenshots and describe page state, elements, and possible actions.",
        )
        
        # Reasoning agent decides actions
        self.reasoning_agent = Agent(
            client=OpenAIChatClient(),
            name="ReasoningAgent",
            instructions="Given page state and goal, decide what action to take step by step.",
        )
    
    async def navigate_to_goal(self, goal: str, max_steps: int = 50) -> Dict[str, Any]:
        """Navigate web to achieve goal through ReAct loop."""
        step_history: List[Dict[str, str]] = []
        
        for step in range(max_steps):
            # Observation: Analyze current page
            observation = await self.vision_agent.chat(
                f"Goal: {goal}\nStep {step + 1}. Analyze current page state and describe what you see."
            )
            
            # Thought/Action: Decide what to do
            action = await self.reasoning_agent.chat(
                f"Page observation: {observation}\nGoal: {goal}\n"
                "What action should we take? Reason through it step by step."
            )
            
            step_history.append({
                "step": step + 1,
                "observation": observation,
                "action": action,
            })
            
            # Check if goal is achieved
            if "complete" in action.lower() or "done" in action.lower():
                break
        
        return {
            "goal": goal,
            "steps_taken": len(step_history),
            "history": step_history,
        }

async def main() -> None:
    # Example: Navigate web to book flight
    voyager = WebVoyagerMAF()
    result = await voyager.navigate_to_goal("Book a one-way flight from NYC to LA for tomorrow")
    print(f"Steps taken: {result['steps_taken']}")
    for step in result['history']:
        print(f"Step {step['step']}: {step['observation'][:100]}...")

if __name__ == "__main__":
    asyncio.run(main())
```

---

## 🎯 Skill Learning

WebVoyager can learn reusable skills for common web patterns:

**Skills** are sequences of actions that accomplish subtasks. Example: "search for a flight" is a skill consisting of filling a date field, selecting dates, and clicking search.

Once learned, skills can be reused. If the agent needs to "search for a hotel", it can apply its "search" skill rather than re-learning.

```python
import asyncio
from typing import Dict, Any, List
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient

class SkillLibraryMAF:
    """Skill learning and reuse with MAF."""
    
    def __init__(self) -> None:
        # Skill learner discovers reusable patterns
        self.skill_learner = Agent(
            client=OpenAIChatClient(),
            name="SkillLearner",
            instructions="Learn reusable skills from successful action sequences.",
        )
        
        # Skill applier adapts skills to new contexts
        self.skill_applier = Agent(
        client=OpenAIChatClient(),
        name="SkillApplier",
        instructions="Apply learned skills to new web navigation tasks. Adapt them to current page context.",
    )
    
    def register_skill(self, skill_name: str, action_steps: list):
        # Store skill via agent's reasoning
        self.skill_learner.receive_message({
            "role": "user",
            "content": f"Register skill '{skill_name}' with these steps: {action_steps}"
        })
        return self.skill_learner.chat_messages[-1]['content'] if self.skill_learner.chat_messages else "Registered"
    
    def apply_skill(self, skill_name: str, context: str):
        # Apply learned skill to new context via agent reasoning
        self.skill_applier.receive_message({
            "role": "user",
            "content": f"Apply skill '{skill_name}' to this context: {context}"
        })
        return self.skill_applier.chat_messages[-1]['content'] if self.skill_applier.chat_messages else "Applied"

# Example: Register "search" skill from successful flight booking, then reuse for hotel booking
skill_lib = SkillLibraryMAF()
skill_lib.register_skill("web_search", ["Fill search field", "Press Enter", "Wait for results"])
skill_lib.apply_skill("web_search", "Currently on hotel booking site")
```

---

## 🎯 Error Recovery

WebVoyager must handle failures gracefully:

```python
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient
# Error recovery and robustness using MAF
def handle_web_agent_errors():
    # Error detector identifies failure types
    error_detector = Agent(
        client=OpenAIChatClient(),
        name="ErrorDetector",
        instructions="Detect web navigation errors: missing elements, timeouts, page changes, CAPTCHAs, login requirements.",
    )
    
    # Recovery specialist handles different error types
    recovery_specialist = Agent(
        client=OpenAIChatClient(),
        name="RecoverySpecialist",
        instructions="Recovery strategies: scroll to find elements, wait for dynamic content, re-evaluate goals.",
    )
    
    return recovery_specialist

async def handle_web_agent_errors() -> str:
    """Handle web agent errors through specialized recovery agent."""
    recovery_specialist = create_recovery_agent()
    
    # When error occurs, ask recovery specialist for strategy
    recovery_strategy = await recovery_specialist.chat(
        "Error detected: 'element not found'. Page screenshot shows dynamic content that hasn't loaded. "
        "What recovery strategy should we use?"
    )
    
    return recovery_strategy

async def main() -> None:
    # Use error handling in web navigation
    result = await handle_web_agent_errors()
    print(f"Recovery strategy: {result}")

if __name__ == "__main__":
    asyncio.run(main())
```

---

## 🎯 Evaluation on Real Websites

WebVoyager is evaluated on real tasks on live websites (with permission). Success rates measure how often the agent completes tasks correctly and efficiently.

---

## 🎯 Key Takeaways

✅ **WebVoyager uses multimodal ReAct** for web navigation

✅ **Treats web browsing** as a reasoning problem, not script execution

✅ **Learns reusable skills** for common web patterns

✅ **Must handle errors** like missing elements, timeouts, and unexpected pages

✅ **Evaluated on real-world** web tasks

✅ **Combines vision-language understanding** with browser automation
- Combines vision-language understanding with browser automation
