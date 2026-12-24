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

```python
from autogen import AssistantAgent, UserProxyAgent, GroupChat, GroupChatManager

# WebVoyager using MAF for autonomous web navigation
class WebVoyagerMAF:
    def __init__(self):
        # Vision agent understands screenshots
        self.vision_agent = AssistantAgent(
            name="VisionAnalyzer",
            llm_config={"model": "gpt-4-vision", "api_key": "YOUR_API_KEY"},
            system_message="Analyze screenshots and describe page state, elements, and possible actions."
        )
        
        # Reasoning agent decides actions
        self.reasoning_agent = AssistantAgent(
            name="ReasoningAgent",
            llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
            system_message="Given page state and goal, decide what action to take. Think through it step by step."
        )
        
        # Executor performs actions
        self.executor = UserProxyAgent(
            name="BrowserExecutor",
            human_input_mode="NEVER",
            code_execution_config={"work_dir": "tmp"}
        )
    
    def navigate_to_goal(self, goal: str, max_steps: int = 50):
        # Create GroupChat for coordinated web navigation
        groupchat = GroupChat(
            agents=[self.vision_agent, self.reasoning_agent, self.executor],
            messages=[],
            max_round=max_steps,
        )
        
        manager = GroupChatManager(groupchat=groupchat, llm_config={"model": "gpt-4"})
        
        # Start navigation - all agents' chat_messages track progress
        self.vision_agent.initiate_chat(
            manager,
            message=f"Goal: {goal}\nTake screenshot and describe current page state."
        )
        
        # Return full navigation history from chat_messages
        return {
            "vision_history": self.vision_agent.chat_messages,
            "reasoning_history": self.reasoning_agent.chat_messages,
            "result": self.vision_agent.chat_messages[-1]['content'] if self.vision_agent.chat_messages else None
        }

# Example: Navigate web to book flight
voyager = WebVoyagerMAF()
result = voyager.navigate_to_goal("Book a one-way flight from NYC to LA for tomorrow")
```

---

## 🎯 Skill Learning

WebVoyager can learn reusable skills for common web patterns:

**Skills** are sequences of actions that accomplish subtasks. Example: "search for a flight" is a skill consisting of filling a date field, selecting dates, and clicking search.

Once learned, skills can be reused. If the agent needs to "search for a hotel", it can apply its "search" skill rather than re-learning.

```python
from autogen import AssistantAgent, ConversableAgent, GroupChat, GroupChatManager

# Skill learning and reuse with MAF
class SkillLibraryMAF:
    def __init__(self):
        # Skill learner discovers reusable patterns
        self.skill_learner = AssistantAgent(
            name="SkillLearner",
            llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
            system_message="Learn reusable skills from successful action sequences. Register them for future use."
        )
        
        # Skill applier adapts skills to new contexts
        self.skill_applier = AssistantAgent(
            name="SkillApplier",
            llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
            system_message="Apply learned skills to new web navigation tasks. Adapt them to current page context."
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
from autogen import AssistantAgent, UserProxyAgent, GroupChat, GroupChatManager

# Error recovery and robustness using MAF
def handle_web_agent_errors():
    # Error detector identifies failure types
    error_detector = AssistantAgent(
        name="ErrorDetector",
        llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
        system_message="Detect web navigation errors: missing elements, timeouts, page changes, CAPTCHAs, login requirements."
    )
    
    # Recovery specialist handles different error types
    recovery_specialist = AssistantAgent(
        name="RecoverySpecialist",
        llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
        system_message="Recovery strategies: scroll to find elements, wait for dynamic content, re-evaluate goals, escalate blockers."
    )
    
    # Executor performs recovery actions
    executor = UserProxyAgent(name="executor", human_input_mode="NEVER")
    
    # Create error handling workflow
    groupchat = GroupChat(
        agents=[error_detector, recovery_specialist, executor],
        messages=[],
        max_round=4,
    )
    
    return GroupChatManager(groupchat=groupchat, llm_config={"model": "gpt-4"})

# Use error handling in web navigation
error_handler = handle_web_agent_errors()
error_detector = error_handler.agents[0]

# When error occurs, start error recovery via chat_messages
error_detector.initiate_chat(
    error_handler,
    message="Error detected: 'element not found'. Page screenshot shows dynamic content that hasn't loaded."
)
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
