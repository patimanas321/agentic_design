# Module 6.2: 🏢 Building with Google ADK

---

## 🎯 Google Agent Development Kit (ADK)

Google's ADK is a comprehensive toolkit for building agents that interact with web browsers. It provides components for browser automation, visual understanding, and agent coordination.

---

## 🏗️ Core Components

**Browser Automation**: Control Chrome/Chromium browsers programmatically. Navigate URLs, interact with elements, capture screenshots.

**Visual Understanding**: Built-in VLM integration for understanding page content.

**Agent Framework**: Coordinate multiple agents, manage state, handle errors.

**Skill Library**: Pre-built skills for common web interactions (login, search, navigate, extract).

---

```python
import asyncio
from typing import Dict, Any
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient

class ADKWebAgentMAF:
    """Google ADK-inspired web agent using MAF framework."""
    
    def __init__(self) -> None:
        # Vision analyzer agent
        self.analyzer = Agent(
            client=OpenAIChatClient(),
            name="VisualAnalyzer",
            instructions="Analyze screenshots and identify actions to take.",
        )
        
        # Decision agent
        self.decision_agent = Agent(
            client=OpenAIChatClient(),
            name="DecisionAgent",
            instructions="Decide what browser action to take based on analysis.",
        )
    
    async def run_task(self, goal: str) -> str:
        """Execute web task with vision and decision coordination."""
        # Vision analysis
        analysis = await self.analyzer.chat(
            f"Goal: {goal}\nTake screenshot and analyze the current web page."
        )
        
        # Decision making based on analysis
        decision = await self.decision_agent.chat(
            f"Page analysis: {analysis}\nGoal: {goal}\nWhat action should we take?"
        )
        
        return decision

async def main() -> None:
    # Example
    adk_agent = ADKWebAgentMAF()
    result = await adk_agent.run_task("Book a flight from NYC to LA")
    print(f"Result: {result}")

if __name__ == "__main__":
    asyncio.run(main())
```

---

## 🧩 Skill-Based Approach

ADK encourages building reusable skills:

```python
import asyncio
from typing import Optional
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient

class ADKSkillsLibraryMAF:
    """ADK Skills library for web automation."""
    
    def __init__(self) -> None:
        self.skills_agent = Agent(
            client=OpenAIChatClient(),
            name="SkillsExecutor",
            instructions="Execute reusable web skills: search, login, extract_table, etc.",
        )
    
    async def skill_search(self, query: str) -> str:
        """Execute search skill."""
        response = await self.skills_agent.chat(
            f"Execute search skill with query: {query}"
        )
        return response
    
    async def skill_login(self, username: str, password: str) -> str:
        """Execute login skill with credentials."""
        response = await self.skills_agent.chat(
            f"Execute login skill with credentials. Username: {username}"
        })
        return response['content'] if agent.chat_messages else "Logged in"
    
    @staticmethod
    def skill_extract_table(agent):
        # Execute table extraction skill
        agent.receive_message({
            "role": "user",
            "content": "Execute extract_table skill to get all data from current table"
        })
        return response['content'] if agent.chat_messages else "No data"

# Example
skills = ADKSkillsLibraryMAF()
result = skills.skill_search(skills.skills_agent, "flights to LA")
table_data = skills.skill_extract_table(skills.skills_agent)
```

---

## 🎯 Multi-Agent Coordination in ADK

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

---

## 🎯 Error Handling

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

---

## 🎯 Key Takeaways

✅ **Google ADK** provides comprehensive agent development toolkit

✅ **Components** include browser automation, vision analysis, agent coordination

✅ **Skill-based approach** enables code reuse

✅ **Multi-agent coordination** built in

✅ **Robust error handling** for common failure modes

✅ **Can be combined** with other tools and models
