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

Effective memory is crucial for agent performance:

| Memory Type | Purpose | Example |
|---|---|---|
| **Working Memory** | Current context window with user's goal, previous messages, gathered info. Typically conversation history. | Current conversation state |
| **Episodic Memory** | Record of past interactions. Provides continuity. | "Last week user asked about sales trends" |
| **Semantic Memory** | General domain knowledge. | For customer service: products, troubleshooting, policies |
| **Procedural Memory** | Patterns of how to accomplish tasks. Learned tool combinations. | Which tool sequence typically works |

> **Example**: AgentMemory class with working/episodic/semantic separation:

> **Example using Microsoft Agent Framework**:

```python
from autogen import ConversableAgent, AssistantAgent

# MAF automatically manages chat_messages as agent memory
class AgentMemory:
    def __init__(self):
        # In MAF, ConversableAgent maintains chat_messages automatically
        self.agent = ConversableAgent(
            name="MemoryAgent",
            llm_config={"model": "gpt-4"},
        )
    
    def summarize_for_llm(self):
        """Compress MAF's chat history for context window"""
        messages = self.agent.chat_messages
        if not messages:
            return {"current_goal": None, "recent_actions": []}
        
        return {
            "current_goal": messages[-1] if messages else None,
            "recent_actions": messages[-5:],  # Last 5 messages
            "total_interactions": len(messages)
        }
```

**How MAF Memory Works**:
- `ConversableAgent.chat_messages` = Automatic memory of all interactions
- Agents never lose conversation history
- Perfect for episodic memory (what happened before)

---

## 🛠️ Tool Design

Tools are how agents affect their world. Good tool design is essential:

| Property | Importance | Example |
|---|---|---|
| **Clarity** | Each tool needs clear name, description, expected inputs/outputs. Agent must understand what it does. | `search_api("query")` → `List[Document]` |
| **Reliability** | Tools fail gracefully with informative error messages. Silent failures confuse agents. | "API Error 404: Not found" vs empty response |
| **Composability** | Tools work together naturally. Can output from one tool pipe into another? | `get_weather()` → `recommend_clothing()` |
| **Safety** | Tool access is controlled. Not every agent needs access to every system. | Restrict delete operations to admins only |

> **Example**: Tool class with error handling and timeout:

> **Example using Microsoft Agent Framework**:

```python
from autogen import AssistantAgent, register_function_for_executor

class Tool:
    """Tool wrapper for MAF integration"""
    def __init__(self, name, description, execute_fn, params_schema):
        self.name = name
        self.description = description
        self.execute_fn = execute_fn
        self.params_schema = params_schema
    
    def call(self, **kwargs):
        """Execute tool with error handling"""
        try:
            # Validate parameters
            for param_name, param_type in self.params_schema.items():
                if param_name not in kwargs:
                    raise ValueError(f"Missing parameter: {param_name}")
            
            # Execute with timeout
            result = timeout_execute(self.execute_fn, kwargs, timeout_seconds=30)
            return {"success": True, "result": result}
        except Exception as e:
            return {"success": False, "error": str(e)}

# Create agent and register tools
agent = AssistantAgent(
    name="ToolAgent",
    llm_config={"model": "gpt-4"},
    system_message="You are an agent with access to tools. Use them wisely."
)

# Register tools with MAF
tool = Tool("search", "Search for information", search_fn, {"query": str})
register_function_for_executor(tool.call, agent)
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
from autogen import AssistantAgent, UserProxyAgent

def build_agent_prompt(goal, available_tools, constraints):
    tool_descriptions = "\n".join([
        f"- {tool.name}: {tool.description}"
        for tool in available_tools
    ])
    
    return f"""You are a helpful AI agent. Your goal is: {goal}

Available tools:
{tool_descriptions}

Constraints:
- Think step by step
- Use tools when you need information
- {constraints}

For each step, provide:
1. Your thought about what to do next
2. The tool to use (or "FINAL_ANSWER" if done)
3. The parameters for that tool

Then wait for the observation before proceeding."""

# Create agent with well-engineered prompt
agent = AssistantAgent(
    name="PromptedAgent",
    llm_config={"model": "gpt-4"},
    system_message=build_agent_prompt(
        goal="Provide a comprehensive analysis",
        available_tools=[],  # Your tools here
        constraints="Max 5 API calls, focus on accuracy"
    )
)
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
from autogen import AssistantAgent, UserProxyAgent

class RobustAgent:
    """Production-ready agent using MAF"""
    def __init__(self, tools, llm_config, config):
        self.tools = {t.name: t for t in tools}
        self.config = config
        self.logger = setup_logging()
        
        # Create the agent
        self.agent = AssistantAgent(
            name="RobustAgent",
            llm_config=llm_config,
            system_message="Handle errors gracefully and report them clearly."
        )
        
        # Create user proxy for orchestration
        self.user = UserProxyAgent(
            name="user",
            human_input_mode="NEVER",
            code_execution_config={"work_dir": "tmp"}
        )
    
    def run(self, goal):
        """Execute goal with error handling"""
        self.logger.info(f"Starting goal: {goal}")
        
        try:
            # MAF handles the loop automatically
            self.user.initiate_chat(self.agent, message=goal)
            
            # Access MAF's automatic memory
            if self.agent.chat_messages:
                return self.format_result(self.agent.chat_messages)
            else:
                return "No progress made"
                
        except Exception as e:
            self.logger.error(f"Error: {e}")
            raise
```

**How MAF Makes Agents Robust**:
- `initiate_chat()` handles iteration loop automatically
- `chat_messages` preserves full history for debugging
- Built-in error handling in message exchange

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
