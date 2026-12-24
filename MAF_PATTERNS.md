"""
MAF (Microsoft Agent Framework) Code Examples
This file shows the standard patterns used throughout the documentation.
"""

# ============================================================================
# PATTERN 1: Simple MAF Chat Agent
# ============================================================================

from autogen import AssistantAgent, UserProxyAgent

# Create a simple agent using Microsoft Agent Framework
agent = AssistantAgent(
    name="CodeReviewer",
    llm_config={
        "model": "gpt-4",
        "api_key": "YOUR_API_KEY",
        "base_url": "https://your-deployment.openai.azure.com/",
    },
    system_message="You are a code review expert.",
)

user_proxy = UserProxyAgent(
    name="user",
    human_input_mode="NEVER",
    code_execution_config={"work_dir": "tmp"},
)

# Start conversation
user_proxy.initiate_chat(agent, message="Review this Python code for bugs")


# ============================================================================
# PATTERN 2: Agent with Tools
# ============================================================================

from autogen import register_function_for_executor

# Define a tool
def search_documentation(query: str) -> str:
    """Search the documentation for information."""
    return f"Found documentation about: {query}"

# Register the tool
register_function_for_executor(search_documentation, agent)

# Now the agent can use the tool in its reasoning


# ============================================================================
# PATTERN 3: Multi-Agent System with MAF
# ============================================================================

from autogen import GroupChat, GroupChatManager

# Create multiple agents
researcher = AssistantAgent(
    name="Researcher",
    llm_config={"model": "gpt-4"},
    system_message="You research topics and find information.",
)

writer = AssistantAgent(
    name="Writer",
    llm_config={"model": "gpt-4"},
    system_message="You write clear, concise explanations.",
)

reviewer = AssistantAgent(
    name="Reviewer",
    llm_config={"model": "gpt-4"},
    system_message="You review and improve content.",
)

# Create a group chat
groupchat = GroupChat(
    agents=[researcher, writer, reviewer],
    messages=[],
    max_round=10,
)

# Create the group chat manager
manager = GroupChatManager(groupchat=groupchat, llm_config={"model": "gpt-4"})

# Start the conversation
researcher.initiate_chat(manager, message="Research and write about AI agents")


# ============================================================================
# PATTERN 4: State Management with MAF
# ============================================================================

from autogen import ConversableAgent

# Create an agent with state
memory_agent = ConversableAgent(
    name="MemoryAgent",
    llm_config={"model": "gpt-4"},
    system_message="Remember everything the user tells you.",
)

# Agents in MAF maintain conversation history automatically
# Access chat history:
# memory_agent.chat_messages  # Contains all past messages


# ============================================================================
# PATTERN 5: Async Agents (Production Pattern)
# ============================================================================

import asyncio
from autogen import ConversableAgent

async def run_agents_async():
    """Run multiple agents concurrently for performance."""
    
    agent1 = AssistantAgent(
        name="Agent1",
        llm_config={"model": "gpt-4"},
    )
    
    agent2 = AssistantAgent(
        name="Agent2",
        llm_config={"model": "gpt-4"},
    )
    
    # Run tasks concurrently
    # (Exact syntax depends on MAF version)
    await agent1.a_initiate_chat(
        agent2,
        message="Let's collaborate on this problem"
    )

# Run with asyncio
# asyncio.run(run_agents_async())


# ============================================================================
# KEY MAF CONCEPTS
# ============================================================================

"""
1. AssistantAgent
   - LLM-powered agent
   - Makes decisions autonomously
   - Can use tools and execute code

2. UserProxyAgent
   - Represents the human user
   - Can provide input interactively
   - Executes code in controlled environment

3. ConversableAgent
   - Base class for all agents
   - Maintains conversation history
   - Handles tool registration

4. GroupChat
   - Multiple agents communicating
   - Manages turn-taking
   - Coordinates complex workflows

5. Tool Registration
   - Functions can be registered as tools
   - Agents call tools as needed
   - Results fed back into reasoning loop

6. LLM Config
   - Specifies model and API details
   - Azure OpenAI, OpenAI, etc.
   - API keys and endpoints

7. Chat Loop
   - initiate_chat() starts conversation
   - Messages exchanged between agents
   - Loop continues until goal reached
"""
