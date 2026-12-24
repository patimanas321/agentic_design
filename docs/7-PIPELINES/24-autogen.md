# Module 7.3: AutoGen

## Multi-Agent Research Assistants

AutoGen is a framework for building multi-agent AI systems where agents have distinct roles and collaborate to solve problems. Unlike orchestration patterns we saw earlier, AutoGen emphasizes natural conversation between agents as the coordination mechanism.

## Key Concepts

**Agents with Roles**: Each agent has a specific expertise or responsibility. The "researcher" agent finds information, the "writer" agent drafts content, the "critic" agent reviews, etc.

**Conversation-Based Coordination**: Agents communicate through natural language, not through explicit message passing. This creates more flexible, human-like collaboration.

**Human-Agent Teaming**: Humans can join the agent conversation, provide feedback, make decisions.

## AutoGen Architecture

```python
from autogen import ConversableAgent, GroupChat

class ResearchTeam:
    def __init__(self):
        # Define agents with roles
        self.researcher = ConversableAgent(
            name="Researcher",
            system_message="You are a thorough researcher. Find comprehensive information.",
            llm_config={"model": "gpt-4"}
        )
        
        self.writer = ConversableAgent(
            name="Writer",
            system_message="You are a skilled writer. Write clear, engaging content.",
            llm_config={"model": "gpt-4"}
        )
        
        self.critic = ConversableAgent(
            name="Critic",
            system_message="You review content and suggest improvements.",
            llm_config={"model": "gpt-4"}
        )
        
        self.human = ConversableAgent(
            name="Human",
            human_input_mode="ALWAYS"
        )
    
    def run_research_project(self, topic):
        """Coordinate agents for research project"""
        
        # Create group chat
        group_chat = GroupChat(
            agents=[self.researcher, self.writer, self.critic, self.human],
            messages=[],
            max_round=10
        )
        
        # Manager orchestrates the conversation
        manager = GroupChatManager(group_chat)
        
        # Start conversation
        manager.chat(f"Research and write about {topic}")
        
        return group_chat.messages
```

## Multi-Agent Collaboration Patterns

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

## Code Execution in Agents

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

## Human-Agent Interaction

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

## Applications

**Research**: Researcher finds sources, Writer synthesizes, Critic improves.

**Software Development**: Designer proposes architecture, Developer implements, Tester reviews.

**Analysis**: Analyst gathers data, Modeler builds models, Interpreter explains results.

## Key Takeaways

- AutoGen enables multi-agent systems through conversation
- Each agent has defined role and expertise
- Agents coordinate through natural language
- Supports human participation in agent conversations
- Agents can write and execute code
- Flexible collaboration patterns (sequential, consensus, debate)

## See Also

- Module 1.4: Orchestration Patterns - Coordination concepts
- Module 3.2: Multi-Agent Systems - System design patterns
- Module 7.2: Pipeline Orchestration - Workflow management
