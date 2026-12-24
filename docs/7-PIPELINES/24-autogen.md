# Module 7.3: 🤝 AutoGen

---

## 🎯 Multi-Agent Research Assistants

AutoGen is a framework for building multi-agent AI systems where agents have distinct roles and collaborate to solve problems. Unlike orchestration patterns we saw earlier, AutoGen emphasizes natural conversation between agents as the coordination mechanism.

---

## 🎯 Key Concepts

**Agents with Roles**: Each agent has a specific expertise or responsibility. The "researcher" agent finds information, the "writer" agent drafts content, the "critic" agent reviews, etc.

**Conversation-Based Coordination**: Agents communicate through natural language, not through explicit message passing. This creates more flexible, human-like collaboration.

**Human-Agent Teaming**: Humans can join the agent conversation, provide feedback, make decisions.

---

## 🏗️ AutoGen Architecture

```python
from autogen import AssistantAgent, UserProxyAgent, GroupChat, GroupChatManager

# AutoGen research team using MAF
class ResearchTeamMAF:
    def __init__(self):
        # Research specialist agent
        self.researcher = AssistantAgent(
            name="Researcher",
            llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
            system_message="You are a thorough researcher. Find comprehensive information and cite sources."
        )
        
        # Writing specialist agent
        self.writer = AssistantAgent(
            name="Writer",
            llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
            system_message="You are a skilled writer. Write clear, engaging, well-structured content."
        )
        
        # Critical reviewer agent
        self.critic = AssistantAgent(
            name="Critic",
            llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
            system_message="You review content critically. Suggest improvements for accuracy and clarity."
        )
        
        # User proxy for final approval
        self.user = UserProxyAgent(
            name="user",
            human_input_mode="NEVER",
            code_execution_config={"work_dir": "tmp"}
        )
    
    def run_research_project(self, topic: str):
        # Create multi-agent group chat
        groupchat = GroupChat(
            agents=[self.researcher, self.writer, self.critic, self.user],
            messages=[],
            max_round=10
        )
        
        # Create group chat manager
        manager = GroupChatManager(groupchat=groupchat, llm_config={"model": "gpt-4"})
        
        # Start research conversation - all agents' chat_messages track progress
        self.researcher.initiate_chat(
            manager,
            message=f"Research and write comprehensive content about: {topic}"
        )
        
        return {
            "research_history": self.researcher.chat_messages,
            "writing_history": self.writer.chat_messages,
            "critique_history": self.critic.chat_messages,
            "final_output": self.writer.chat_messages[-1]['content'] if self.writer.chat_messages else None
        }

# Example
team = ResearchTeamMAF()
result = team.run_research_project("History of artificial intelligence")
```

---

## 🧩 Multi-Agent Collaboration Patterns

**Sequential**: One agent finishes, hands off to next.

```python
# Researcher hands off to Writer
researcher.send_message("Here's my research...", recipient=writer)
```

**Consensus**: Multiple agents discuss and agree.

```python
# All agents discuss and vote on approach
opinions = []
for agent in [researcher, writer, critic]:
    opinion = agent.evaluate(proposal)
    opinions.append(opinion)

consensus = determine_consensus(opinions)
```

**Debate**: Agents argue for different approaches, resolution chosen.

```python
pro_agent.argue_for(approach_a)
con_agent.argue_against(approach_a)

resolution = human_or_llm_judge(pro_agent, con_agent)
```

---

## 🚀 Code Execution in Agents

Agents can write and execute code:

```python
class CodeExecutorAgent:
    def __init__(self):
        self.executor = PythonExecutor()
    
    def solve_problem(self, problem):
        """Write and run code to solve problem"""
        
        code_plan = self.llm.generate(f"Write Python code to: {problem}")
        
        # Safety check
        if self.is_safe_code(code_plan):
            result = self.executor.run(code_plan)
            return result
        else:
            raise SecurityError("Code is not safe to execute")
```

---

## 🎯 Human-Agent Interaction

```python
class HumanInTheLoop:
    def run_with_human_oversight(self, agents, task):
        """Run agents with human in the loop"""
        
        for iteration in range(max_iterations):
            # Agents work on task
            result = agents.collaborate(task)
            
            # Present to human
            print(f"Agent proposal:\n{result}")
            feedback = input("Approve? (yes/no/modify) > ")
            
            if feedback == "yes":
                return result
            elif feedback == "no":
                # Restart with new approach
                agents.start_fresh()
            else:
                # Modify proposal
                task = f"{task}\nHuman feedback: {feedback}"
```

---

## 🎯 Applications

**Research**: Researcher finds sources, Writer synthesizes, Critic improves.

**Software Development**: Designer proposes architecture, Developer implements, Tester reviews.

**Analysis**: Analyst gathers data, Modeler builds models, Interpreter explains results.

---

## 🎯 Key Takeaways

✅ **AutoGen enables** multi-agent systems through conversation

✅ **Each agent** has defined role and expertise

✅ **Agents coordinate** through natural language

✅ **Supports human** participation in agent conversations

✅ **Agents can write** and execute code

✅ **Flexible collaboration patterns**: sequential, consensus, debate
