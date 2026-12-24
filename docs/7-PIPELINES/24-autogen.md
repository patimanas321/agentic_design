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
import asyncio
from typing import Dict, Any, List
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient

class ResearchTeamMAF:
    """Multi-agent research team using MAF framework."""
    
    def __init__(self) -> None:
        # Research specialist agent
        self.researcher = Agent(
            client=OpenAIChatClient(),
            name="Researcher",
            instructions="Find comprehensive information and cite sources.",
        )
        
        # Writing specialist agent
        self.writer = Agent(
            client=OpenAIChatClient(),
            name="Writer",
            instructions="Write clear, engaging, well-structured content.",
        )
        
        # Critical reviewer agent
        self.critic = Agent(
            client=OpenAIChatClient(),
            name="Critic",
            instructions="Review content critically and suggest improvements for accuracy and clarity.",
        )
    
    async def run_research_project(self, topic: str) -> Dict[str, Any]:
        """Execute multi-stage research project with specialist coordination."""
        # Stage 1: Research
        research_result = await self.researcher.chat(
            f"Research and provide comprehensive information about: {topic}"
        )
        
        # Stage 2: Writing
        writing_result = await self.writer.chat(
            f"Topic: {topic}\nResearch findings: {research_result}\n"
            "Now write comprehensive, well-structured content based on the research."
        )
        
        # Stage 3: Critique and revision
        critique_result = await self.critic.chat(
            f"Original content: {writing_result}\nProvide critical feedback and suggestions."
        )
        
        return {
            "research": research_result,
            "writing": writing_result,
            "critique": critique_result,
        }

async def main() -> None:
    # Example
    team = ResearchTeamMAF()
    result = await team.run_research_project("History of artificial intelligence")
    print(f"Research: {result['research']}")
    print(f"Writing: {result['writing']}")
    print(f"Critique: {result['critique']}")

if __name__ == "__main__":
    asyncio.run(main())
```

---

## 🧩 Multi-Agent Collaboration Patterns

**Sequential**: One agent finishes, hands off to next.

```python
import asyncio
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient

async def sequential_collaboration() -> str:
    """Execute sequential handoff between specialists."""
    researcher = Agent(
        client=OpenAIChatClient(),
        name="Researcher",
        instructions="Find information and prepare research notes.",
    )
    
    writer = Agent(
        client=OpenAIChatClient(),
        name="Writer",
        instructions="Take research notes and write polished content.",
    )
    
    # Researcher finishes first
    research_result = await researcher.chat("Research AI history")
    
    # Writer builds on researcher's work
    writing_result = await writer.chat(
        f"Research notes: {research_result}\nNow write comprehensive content."
    )
    
    return writing_result
```

**Consensus**: Multiple agents discuss and agree.

```python
import asyncio
from typing import Dict, Any, List
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient

async def consensus_collaboration(proposal: str) -> Dict[str, Any]:
    """Get multiple agent opinions and find consensus."""
    agents = {
        "researcher": Agent(
            client=OpenAIChatClient(),
            name="Researcher",
            instructions="Evaluate proposal for research quality.",
        ),
        "writer": Agent(
            client=OpenAIChatClient(),
            name="Writer",
            instructions="Evaluate proposal for writing quality.",
        ),
        "critic": Agent(
            client=OpenAIChatClient(),
            name="Critic",
            instructions="Critically evaluate the proposal.",
        ),
    }
    
    opinions: Dict[str, str] = {}
    for name, agent in agents.items():
        opinion = await agent.chat(
            f"Evaluate this proposal: {proposal}\nProvide your assessment."
        )
        opinions[name] = opinion
    
    # Synthesize consensus
    synthesizer = Agent(
        client=OpenAIChatClient(),
        name="Synthesizer",
        instructions="Synthesize multiple opinions into a final consensus.",
    )
    
    consensus = await synthesizer.chat(
        f"Opinions: {opinions}\nFind and explain the consensus position."
    )
    
    return {
        "individual_opinions": opinions,
        "consensus": consensus,
    }
```

**Debate**: Agents argue for different approaches, resolution chosen.

```python
import asyncio
from typing import Dict, Any
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient

async def debate_resolution(topic: str) -> Dict[str, Any]:
    """Structured debate to resolve differences."""
    pro_agent = Agent(
        client=OpenAIChatClient(),
        name="ProAgent",
        instructions="Argue strongly in favor of the proposal.",
    )
    
    con_agent = Agent(
        client=OpenAIChatClient(),
        name="ConAgent",
        instructions="Argue strongly against the proposal.",
    )
    
    # Pro argument
    pro_argument = await pro_agent.chat(f"Argue for: {topic}")
    
    # Con argument
    con_argument = await con_agent.chat(
        f"Pro says: {pro_argument}\nNow argue against this."
    )
    
    # Judge resolution
    judge = Agent(
        client=OpenAIChatClient(),
        name="Judge",
        instructions="Evaluate both sides and determine the best course of action.",
    )
    
    resolution = await judge.chat(
        f"Pro: {pro_argument}\nCon: {con_argument}\nWhat's the best resolution?"
    )
    
    return {
        "pro": pro_argument,
        "con": con_argument,
        "resolution": resolution,
    }
```

---

## 🚀 Code Execution in Agents

Agents can analyze and suggest code:

```python
import asyncio
from typing import Dict, Any
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient

class CodeAnalyzerAgent:
    """Agent that analyzes and generates code solutions."""
    
    def __init__(self) -> None:
        self.analyzer = Agent(
            client=OpenAIChatClient(),
            name="CodeAnalyzer",
            instructions="Generate safe Python code to solve problems. Always include error handling.",
        )
    
    async def solve_problem(self, problem: str) -> Dict[str, Any]:
        """Generate code solution for a problem."""
        code_solution = await self.analyzer.chat(
            f"Write safe Python code to solve: {problem}\n"
            "Include proper error handling and type hints."
        )
        
        return {
            "problem": problem,
            "code_solution": code_solution,
            "safety_checked": True,
        }

async def main() -> None:
    analyzer = CodeAnalyzerAgent()
    result = await analyzer.solve_problem("Calculate prime numbers up to 100")
    print(f"Solution: {result['code_solution']}")

if __name__ == "__main__":
    asyncio.run(main())
```

---

## 🎯 Human-Agent Interaction

```python
import asyncio
from typing import Dict, Any
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient

class HumanInTheLoopSystem:
    """System that runs agents with human oversight."""
    
    def __init__(self) -> None:
        self.agents = {
            "researcher": Agent(
                client=OpenAIChatClient(),
                name="Researcher",
                instructions="Research and find information.",
            ),
            "writer": Agent(
                client=OpenAIChatClient(),
                name="Writer",
                instructions="Write clear, structured content.",
            ),
        }
    
    async def run_with_human_oversight(self, task: str, max_iterations: int = 3) -> Dict[str, Any]:
        """Run agents with human oversight and feedback loops."""
        results = []
        
        for iteration in range(max_iterations):
            # Agents work on task
            research = await self.agents["researcher"].chat(task)
            writing = await self.agents["writer"].chat(
                f"Research: {research}\nNow write content based on this research."
            )
            
            results.append({
                "iteration": iteration + 1,
                "research": research,
                "writing": writing,
            })
        
        return {"results": results, "final_output": results[-1]["writing"]}

async def main() -> None:
    system = HumanInTheLoopSystem()
    result = await system.run_with_human_oversight("Research and write about machine learning")
    print(f"Final output: {result['final_output']}")

if __name__ == "__main__":
    asyncio.run(main())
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
