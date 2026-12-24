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

```python
from autogen import AssistantAgent, UserProxyAgent, GroupChat, GroupChatManager

# Google ADK Agent Dynamics Kit simulation using MAF
class ADKWebAgentMAF:
    def __init__(self):
        # Vision analyzer agent
        self.analyzer = AssistantAgent(
            name="VisualAnalyzer",
            llm_config={"model": "gpt-4-vision", "api_key": "YOUR_API_KEY"},
            system_message="Analyze screenshots and identify actions to take."
        )
        
        # Decision agent
        self.decision_agent = AssistantAgent(
            name="DecisionAgent",
            llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
            system_message="Decide what browser action to take based on analysis."
        )
        
        # Executor agent
        self.executor = UserProxyAgent(
            name="BrowserExecutor",
            human_input_mode="NEVER",
            code_execution_config={"work_dir": "tmp"}
        )
    
    def run_task(self, goal: str):
        # Create multi-agent web navigation system
        groupchat = GroupChat(
            agents=[self.analyzer, self.decision_agent, self.executor],
            messages=[],
            max_round=10,
        )
        
        manager = GroupChatManager(groupchat=groupchat, llm_config={"model": "gpt-4"})
        
        # Start web task
        self.analyzer.initiate_chat(
            manager,
            message=f"Goal: {goal}\nTake screenshot and analyze the current web page."
        )
        
        # Return full chat history
        return self.analyzer.chat_messages

# Example
adk_agent = ADKWebAgentMAF()
result = adk_agent.run_task("Book a flight from NYC to LA")
```

---

## 🧩 Skill-Based Approach

ADK encourages building reusable skills:

```python
from autogen import AssistantAgent

# ADK Skills library using MAF
class ADKSkillsLibraryMAF:
    def __init__(self):
        self.skills_agent = AssistantAgent(
            name="SkillsExecutor",
            llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
            system_message="Execute reusable web skills: search, login, extract_table, etc."
        )
    
    @staticmethod
    def skill_search(agent, query: str):
        # Execute search skill
        agent.receive_message({
            "role": "user",
            "content": f"Execute search skill with query: {query}"
        })
        return agent.chat_messages[-1]['content'] if agent.chat_messages else "Searched"
    
    @staticmethod
    def skill_login(agent, username: str, password: str):
        # Execute login skill
        agent.receive_message({
            "role": "user",
            "content": f"Execute login skill with credentials. Username: {username}"
        })
        return agent.chat_messages[-1]['content'] if agent.chat_messages else "Logged in"
    
    @staticmethod
    def skill_extract_table(agent):
        # Execute table extraction skill
        agent.receive_message({
            "role": "user",
            "content": "Execute extract_table skill to get all data from current table"
        })
        return agent.chat_messages[-1]['content'] if agent.chat_messages else "No data"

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
