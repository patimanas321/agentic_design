# Module 6.2: Building with Google ADK

## Google Agent Development Kit (ADK)

Google's ADK is a comprehensive toolkit for building agents that interact with web browsers. It provides components for browser automation, visual understanding, and agent coordination.

## Core Components

**Browser Automation**: Control Chrome/Chromium browsers programmatically. Navigate URLs, interact with elements, capture screenshots.

**Visual Understanding**: Built-in VLM integration for understanding page content.

**Agent Framework**: Coordinate multiple agents, manage state, handle errors.

**Skill Library**: Pre-built skills for common web interactions (login, search, navigate, extract).

```python
from google.agents.adk import Agent, BrowserTool, VisualAnalyzer

class ADKWebAgent:
    def __init__(self):
        self.browser = BrowserTool()
        self.analyzer = VisualAnalyzer()
        self.agent = Agent()
    
    def run_task(self, goal):
        """Execute a web task using ADK"""
        
        # Navigate to starting point
        self.browser.navigate("https://example.com")
        
        # Main loop
        for step in range(50):
            # Capture and analyze
            screenshot = self.browser.take_screenshot()
            analysis = self.analyzer.analyze(screenshot, goal)
            
            # Decide action
            action = self.agent.decide_action(analysis)
            
            # Execute
            if action.type == "click":
                self.browser.click(action.element)
            elif action.type == "type":
                self.browser.type_text(action.text)
            elif action.type == "complete":
                return action.result
            
            # Safety limit
            if step > 50:
                break
        
        return "Task incomplete"
```

## Skill-Based Approach

ADK encourages building reusable skills:

```python
class ADKSkills:
    @staticmethod
    def skill_search(browser, query):
        """Skill: Search for something"""
        browser.click_element("search_box")
        browser.type_text(query)
        browser.press_key("Enter")
        browser.wait_for_results()
    
    @staticmethod
    def skill_login(browser, username, password):
        """Skill: Log into a site"""
        browser.click_element("login_button")
        browser.click_element("username_field")
        browser.type_text(username)
        browser.click_element("password_field")
        browser.type_text(password)
        browser.press_key("Enter")
    
    @staticmethod
    def skill_extract_table(browser):
        """Skill: Extract data from table"""
        rows = browser.find_all("table row")
        data = []
        for row in rows:
            cells = row.find_all("td")
            data.append([cell.text for cell in cells])
        return data
```

## Multi-Agent Coordination in ADK

ADK supports multiple agents working together:

```python
class ADKMultiAgentSystem:
    def __init__(self):
        self.agents = []
    
    def add_agent(self, name, role):
        """Add agent to system"""
        agent = Agent(name=name, role=role)
        self.agents.append(agent)
    
    def coordinate_task(self, goal):
        """Coordinate multiple agents on shared task"""
        
        # Decompose goal
        subgoals = decompose_goal(goal)
        
        # Assign to agents
        for subgoal, agent in zip(subgoals, self.agents):
            result = agent.execute(subgoal)
            
            # Share results with other agents
            for other_agent in self.agents:
                if other_agent != agent:
                    other_agent.receive_information(result)
        
        # Synthesize final result
        return synthesize_results([a.get_result() for a in self.agents])
```

## Error Handling

ADK provides built-in error handling:

```python
def handle_adkErrors():
    browser = BrowserTool()
    
    try:
        browser.navigate("https://example.com")
        browser.click_element("button")
    
    except ElementNotFound:
        # Element disappeared, try to find alternative
        logger.warning("Element not found, searching for alternative")
        browser.scroll_to_find("similar_element")
    
    except TimeoutError:
        # Page didn't load in time
        logger.error("Timeout loading page")
        browser.refresh()
    
    except StaleElementReference:
        # Page changed, need to re-capture state
        logger.warning("Page state changed, re-capturing")
        screenshot = browser.take_screenshot()
        # Reparse with fresh state
```

## Key Takeaways

- Google ADK provides comprehensive agent development toolkit
- Components include browser automation, vision analysis, agent coordination
- Skill-based approach enables code reuse
- Multi-agent coordination built in
- Robust error handling for common failure modes
- Can be combined with other tools and models

## See Also

- Module 6.1: Multimodal Basics - Understanding VLMs
- Module 5.2: WebVoyager - Architecture patterns
- Module 1.4: Orchestration Patterns - Agent coordination
