# Module 1.3: Agent Architecture

## 🏗️ Understanding Agent Components

An agent's architecture defines how its various parts interact. While the ReAct loop provides the high-level flow, the architecture specifies what tools are available, how memory works, how decisions are made, and how results are delivered.

---

## 🔧 The Core Architecture

A production-ready agent typically consists of these major components:

| Component | Purpose |
|---|---|
| **Input Interface** | Where agent receives tasks or queries (REST API, chat, scheduled job, integrations). Standardizes how information enters. |
| **Perception Module** | Raw input preprocessed here. Text cleaned, images processed, documents parsed. Enriches signal for reasoning. |
| **Memory Systems** | Multiple memory types: working (current context), episodic (what happened), semantic (domain knowledge), long-term (past patterns). |
| **Reasoning Engine** | LLM processes context, memory, and goals to decide next action. **Prompt engineering is critical.** |
| **Tool Registry** | Manages which tools agent can access. Includes interface, capabilities, failure modes, constraints. |
| **Execution Layer** | Handles authentication, error handling, timeouts, result formatting when tools are used. |
| **Output Interface** | Delivers agent's decisions or answers to users or downstream systems. |

---

## 💾 Memory Management

**Overview**: Azure AI Foundry provides **three automated memory types** that agents use to personalize interactions and maintain continuity:

| Memory Type | Purpose | Automatic? |
|---|---|---|
| **Chat Summary** | Condensed conversation history for context | ✅ Yes |
| **User Profile** | Extracted preferences, attributes, interaction patterns | ✅ Yes |
| **Procedural Memory** | Learned patterns from successful interactions | ✅ Yes |

MAF uses **Azure AI Foundry Memory Stores** to handle persistent, multi-user memory with automatic consolidation, semantic search, and TTL-based expiration.

> **Quick Example**: Agent with memory automatically recalls user preferences:
> ```python
> # Create agent with memory search tool
> agent = Agent(
>     client=client,
>     tools=[MemorySearchTool(memory_store="customer_memory")],
>     instructions="Use memory tool to personalize responses"
> )
> # Agent automatically recalls: "User is beginner, prefers Python"
> ```

**📚 For detailed implementation**, including:
- How Foundry creates and manages each memory type
- Creating memory stores with Foundry APIs
- Setting up automatic consolidation
- Multi-user isolation with {{$userId}}
- TTL and retention policies
- CRUD operations on memories
- Production best practices

👉 **See [Module 1.6: Memory Management](./06-memory-management.md)**

---

## 🛠️ Tool Design

Tools are how agents affect their world. Good tool design is essential:

| Property | Importance | Example |
|---|---|---|
| **Clarity** | Each tool needs clear name, description, expected inputs/outputs. Agent must understand what it does. | `search_api("query")` → `List[Document]` |
| **Reliability** | Tools fail gracefully with informative error messages. Silent failures confuse agents. | "API Error 404: Not found" vs empty response |
| **Composability** | Tools work together naturally. Can output from one tool pipe into another? | `get_weather()` → `recommend_clothing()` |
| **Safety** | Tool access is controlled. Not every agent needs access to every system. | Restrict delete operations to admins only |

**📚 For comprehensive tools guide**, including:
- Local tools (Python functions)
- MCP servers (Stdio, HTTP protocols)
- FAST MCP (high-performance)
- Tool types (Retrieval, Action, Validation, Integration)
- Complete multi-tool architecture examples
- Security and best practices
- Decision table: When to use each tool type

👉 **See [Module 1.7: Tools](./07-TOOLS.md)**

> **Example**: Tool class with error handling and timeout:

> **Example using Microsoft Agent Framework**:

```python
from typing import Annotated
from pydantic import Field
from agent_framework import Agent, tool
from agent_framework.openai import OpenAIChatClient

# Define a tool using the @tool decorator
# MAF automatically handles error handling and parameter validation
@tool(description="Search for information")
def search_tool(
    query: Annotated[str, Field(description="The search query")]
) -> dict:
    """Execute search with error handling"""
    try:
        # Simulate search with timeout
        if not query:
            raise ValueError("Search query cannot be empty")
        
        # This would call a real search API
        result = {"success": True, "results": f"Results for '{query}'"}
        return result
    except Exception as e:
        return {"success": False, "error": str(e)}

async def main() -> None:
    # Create agent with the tool
    agent = Agent(
        client=OpenAIChatClient(),
        name="ToolAgent",
        tools=[search_tool],  # Pass tools as list
        instructions="You are an agent with access to tools. Use them wisely."
    )
    
    # Run agent - MAF handles tool calling automatically
    response = await agent.run("Search for information about Python")
    print(response)

if __name__ == "__main__":
    asyncio.run(main())
```

**How MAF Tool Integration Works**:
- `register_function_for_executor()` makes functions available as tools
- Agent automatically learns when and how to use registered functions
- Results flow back into the agent's reasoning loop

---

## 📝 Prompt Engineering for Agents

The prompt you give an agent shapes its behavior. Key elements:

| Element | Purpose | Example |
|---|---|---|
| **Goal Definition** | Clearly state what success looks like | "Find three alternatives for..." vs "Look for things about..." |
| **Tool Instructions** | Explain when and how to use each tool | "Use search_api to find current information" |
| **Constraints** | Set limitations and boundaries | "Up to 5 API calls" or "Do not access personal data" |
| **Output Format** | Specify exactly how results should be presented | Structured JSON output easier to process |

> **Example**: Building a well-structured agent prompt:

> **Example using Microsoft Agent Framework**:

```python
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient

def build_agent_instructions(goal: str, available_tools: list, constraints: str) -> str:
    """Build well-structured agent instructions"""
    
    tool_descriptions = "\n".join([
        f"- {tool_name}: Use for specific tasks"
        for tool_name in available_tools
    ]) if available_tools else "- No external tools available"
    
    return f"""You are a helpful AI agent with a specific goal.

🎯 Goal: {goal}

Available Tools:
{tool_descriptions}

📋 Constraints:
- Think step by step before each action
- Use tools when you need information or capabilities
- {constraints}

🔄 Process:
1. Analyze what you're asked to do
2. Break down the problem into steps
3. Use tools only when necessary
4. Provide clear reasoning for your choices
5. Report progress and results

Remember: Focus on accuracy and efficiency."""

async def main() -> None:
    # Create agent with well-engineered instructions
    agent = Agent(
        client=OpenAIChatClient(),
        name="PromptedAgent",
        instructions=build_agent_instructions(
            goal="Provide a comprehensive analysis",
            available_tools=["search_tool", "analysis_tool"],
            constraints="Max 5 API calls, focus on accuracy"
        )
    )
    
    # Run the agent
    response = await agent.run("Analyze this data for me")
    print(response)

if __name__ == "__main__":
    asyncio.run(main())
```

---

## 🔄 Error Handling and Recovery

Robust agents recover from failures gracefully:

| Issue | Description | Solution |
|---|---|---|
| **Tool Failures** | Tool call fails | Try alternative approach or use different tool |
| **Hallucinations** | Agent insists something is true despite evidence | Force reconsideration by showing conflicting info |
| **Stuck Loops** | Agent keeps taking same action | Detect and either suggest alternatives or escalate |
| **Resource Limits** | Hitting timeouts, rate limits, memory bounds | Respect computational constraints |

---

## 📈 Scaling Agent Architecture

For enterprise use, consider:

| Concern | Solution |
|---|---|
| **Load Balancing** | Distribute agent instances across multiple servers |
| **Caching** | Store results of common queries to avoid repeated computation |
| **Monitoring** | Track agent performance, failure rates, resource usage |
| **Logging** | Record all decisions for auditing and debugging |

> **Production RobustAgent example**:

> **Example using Microsoft Agent Framework**:

```python
import logging
from agent_framework import Agent, AgentSession
from agent_framework.openai import OpenAIChatClient

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RobustAgent:
    """Production-ready agent using MAF"""
    def __init__(self, tools=None, instructions="You are a helpful assistant."):
        self.client = OpenAIChatClient()
        self.agent = Agent(
            client=self.client,
            name="RobustAgent",
            tools=tools or [],
            instructions=instructions
        )
        self.session = None
    
    async def run(self, goal: str) -> str:
        """Execute goal with error handling and logging"""
        logger.info(f"Starting goal: {goal}")
        
        try:
            # Create session for persistent memory
            if not self.session:
                self.session = self.agent.create_session()
            
            # MAF handles errors and retries automatically
            response = await self.agent.run(goal, session=self.session)
            
            logger.info(f"Completed successfully")
            return response
                
        except Exception as e:
            logger.error(f"Error executing goal: {e}", exc_info=True)
            raise

async def main() -> None:
    # Create a robust agent
    agent = RobustAgent(
        tools=[],  # Add your tools here
        instructions="Handle errors gracefully and report them clearly."
    )
    
    # Run with error handling
    try:
        result = await agent.run("Your task here")
        print(f"Result: {result}")
    except Exception as e:
        print(f"Failed: {e}")

if __name__ == "__main__":
    asyncio.run(main())
```

**How MAF Makes Agents Robust**:
- `await agent.run()` handles execution and retries automatically
- `AgentSession` preserves full conversation history for debugging
- Built-in error handling and logging throughout the framework

---

## 🎯 Key Takeaways

✅ **Architecture separates concerns** – Perception, Memory, Reasoning, Tools, Execution are distinct

✅ **Multiple memory types are essential** – Working, episodic, semantic, and procedural each serve specific purposes

✅ **Tool design is critical** – Clear, reliable, composable, and safe tool design enables robust agents

✅ **Prompts shape behavior** – Well-engineered prompts guide agent thinking and decision-making

✅ **Error handling prevents cascades** – Graceful recovery from failures keeps agents on track

✅ **Production systems scale intelligently** – Load balancing, caching, monitoring, and logging are non-negotiable

---

**Next**: Learn about [Orchestration Patterns](./04-orchestration-patterns.md) — how to coordinate multiple agents and complex workflows.
