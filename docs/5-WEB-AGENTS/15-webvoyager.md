# Module 5.2: WebVoyager Architecture

## What is WebVoyager?

WebVoyager is a web agent framework that uses a multimodal ReAct loop to navigate websites. It combines vision understanding, language reasoning, and tool use to complete complex web tasks.

The key innovation of WebVoyager is treating web navigation as a reasoning problem: rather than hand-coding sequences of clicks, the agent reasons about what needs to happen and how to accomplish it using available tools (browser interactions).

## The WebVoyager Loop

Similar to the ReAct pattern, WebVoyager cycles through:

**Observation**: Take a screenshot and extract page structure. What's on the page?

**Thought**: Reason about what needs to happen next. "To book a flight, I need to enter dates and search."

**Action**: Execute a browser interaction—click, type, scroll. The action is based on reasoning about the current state and goal.

**Observation**: See what changed. Did my click work?

```python
class WebVoyager:
    def __init__(self, browser, vLM):
        self.browser = browser
        self.vLM = vLM  # Vision-language model
        self.action_history = []
    
    def navigate_to_goal(self, goal, max_steps=50):
        for step in range(max_steps):
            # Observation
            screenshot = self.browser.take_screenshot()
            page_elements = self.browser.get_elements()
            
            # Thought
            reasoning = self.vLM.reason(
                f"Goal: {goal}\n"
                f"Current page:\n{self.describe_page(screenshot, page_elements)}\n"
                f"Actions taken so far: {len(self.action_history)}\n"
                f"What should I do next?"
            )
            
            # Action
            if reasoning.action_type == "click":
                self.browser.click_element(reasoning.target_element)
            elif reasoning.action_type == "type":
                self.browser.type_in_element(reasoning.target_element, reasoning.text)
            elif reasoning.action_type == "scroll":
                self.browser.scroll(reasoning.direction)
            elif reasoning.action_type == "submit":
                return reasoning.result
            
            self.action_history.append({
                "thought": reasoning.thought,
                "action": reasoning.action_type,
                "step": step
            })
            
            # Check if goal is reached
            if self.check_goal_reached(goal, screenshot):
                return self.extract_result()
        
        return "Max steps reached"
    
    def describe_page(self, screenshot, elements):
        """Create a description of the current page"""
        description = self.vLM.caption_image(screenshot)
        
        elements_desc = "Clickable elements:\n"
        for elem in elements:
            elements_desc += f"- {elem['type']}: {elem['text']}\n"
        
        return description + "\n" + elements_desc
```

## Skill Learning

WebVoyager can learn reusable skills for common web patterns:

**Skills** are sequences of actions that accomplish subtasks. Example: "search for a flight" is a skill consisting of filling a date field, selecting dates, and clicking search.

Once learned, skills can be reused. If the agent needs to "search for a hotel", it can apply its "search" skill rather than re-learning.

```python
class SkillLibrary:
    def __init__(self):
        self.skills = {}
    
    def register_skill(self, name, steps):
        """Register a learned skill"""
        self.skills[name] = {
            'steps': steps,
            'success_count': 0,
            'failure_count': 0
        }
    
    def apply_skill(self, name, context):
        """Execute a learned skill in new context"""
        skill = self.skills[name]
        
        for step in skill['steps']:
            # Adapt step to current context
            adapted_step = self.adapt_step(step, context)
            self.execute(adapted_step)
    
    def adapt_step(self, step, context):
        """Modify skill step to work in new context"""
        # Example: skill says "click first search button"
        # Adapt to: find search button in current page
        
        return adapted_step
```

## Error Recovery

WebVoyager must handle failures gracefully:

```python
def handle_web_agent_error(agent, error_type):
    if error_type == "element_not_found":
        # Try alternative navigation
        agent.scroll_to_find_element()
    
    elif error_type == "timeout":
        # Wait longer for dynamic content
        agent.wait(5)
    
    elif error_type == "unexpected_page":
        # Page changed unexpectedly, recalibrate
        agent.re_evaluate_goal()
    
    elif error_type == "captcha":
        # Can't proceed, escalate
        return "CAPTCHA_REQUIRED"
    
    elif error_type == "login_required":
        # Needs authentication
        return "LOGIN_REQUIRED"
```

## Evaluation on Real Websites

WebVoyager is evaluated on real tasks on live websites (with permission). Success rates measure how often the agent completes tasks correctly and efficiently.

## Key Takeaways

- WebVoyager uses multimodal ReAct for web navigation
- Treats web browsing as a reasoning problem, not script execution
- Learns reusable skills for common web patterns
- Must handle errors like missing elements, timeouts, and unexpected pages
- Evaluated on real-world web tasks
- Combines vision-language understanding with browser automation

## See Also

- Module 5.1: Web Agents - Overview of web agent concepts
- Module 5.3: Browser State - Managing browser interaction history
- Module 5.4: Multimodal Web - Vision and language integration
