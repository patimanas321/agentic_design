"""
Base Agent Implementation - Foundation for all MAF-based agents.

Implements MAF ChatAgent with support for:
- Dynamic prompt loading
- Tool registration and execution
- Child agent delegation
- State management
- Telemetry

Follows ForgeLens architecture pattern.
"""

import os
import logging
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Optional, Dict, List
from dataclasses import dataclass
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class AgentConfig:
    """Configuration for a MAF agent."""
    
    agent_id: str
    display_name: str
    description: str
    prompt_file: Optional[str] = None
    tools: List[Dict[str, Any]] = None
    child_agents: List[str] = None
    timeout: int = 300
    max_iterations: int = 10
    enable_telemetry: bool = True


class BaseAgent(ABC):
    """
    Base class for all MAF-based agents.
    
    Provides:
    - Prompt loading from markdown files
    - Tool registration and execution
    - Child agent delegation
    - State management
    - Telemetry hooks
    
    Subclasses should:
    1. Call super().__init__() with config
    2. Implement get_tools() to register tools
    3. Implement process_request() for main logic
    4. Optionally implement get_child_agents()
    """
    
    def __init__(self, config: AgentConfig):
        """Initialize base agent with configuration."""
        self.config = config
        self.agent_id = config.agent_id
        self.display_name = config.display_name
        self.description = config.description
        
        # State management
        self.state: Dict[str, Any] = {
            "created_at": datetime.now().isoformat(),
            "request_count": 0,
            "error_count": 0,
            "total_tokens": 0,
        }
        
        # Tools and child agents
        self.tools: Dict[str, Any] = {}
        self.child_agents: Dict[str, 'BaseAgent'] = {}
        
        # Load prompt if available
        self.system_prompt = self._load_prompt(config.prompt_file)
        
        logger.info(f"✓ Initialized {self.display_name} ({self.agent_id})")
    
    def _load_prompt(self, prompt_file: Optional[str] = None) -> str:
        """Load system prompt from markdown file or return default."""
        if not prompt_file:
            # Try to load from agent directory
            agent_name = self.agent_id.replace("agent-", "").replace("-", "_")
            agent_dir = Path(__file__).parent / "agents" / agent_name
            prompt_file = agent_dir / "prompt.md"
        else:
            prompt_file = Path(prompt_file)
        
        if prompt_file and prompt_file.exists():
            try:
                with open(prompt_file, "r") as f:
                    content = f.read().strip()
                logger.info(f"✓ Loaded prompt from {prompt_file}")
                return content
            except Exception as e:
                logger.warning(f"Failed to load prompt from {prompt_file}: {e}")
        
        # Return default system prompt
        return self._get_default_prompt()
    
    def _get_default_prompt(self) -> str:
        """Get default system prompt if file not found."""
        return f"""You are {self.display_name}.

{self.description}

You are helpful, respectful, and knowledgeable. You have access to various tools and can delegate to other agents when needed.

Always:
1. Be clear and educational in your explanations
2. Use specific examples from the course material
3. Provide code examples when relevant
4. Suggest next steps for learning
5. Delegate to other agents when appropriate
"""
    
    @abstractmethod
    def get_tools(self) -> Dict[str, Any]:
        """
        Register and return tools available to this agent.
        
        Returns:
            Dictionary mapping tool names to tool definitions.
            Each tool definition should include:
            - name: str
            - description: str
            - callable: Callable[..., Any]
            - schema: Dict (JSON schema for parameters)
        """
        return {}
    
    @abstractmethod
    def process_request(self, request: str, context: Dict[str, Any] = None) -> str:
        """
        Process a user request and generate a response.
        
        Args:
            request: User's request or question
            context: Optional context dictionary
            
        Returns:
            Agent's response as a string
        """
        pass
    
    def get_child_agents(self) -> Dict[str, 'BaseAgent']:
        """
        Get child agents that this agent can delegate to.
        
        Override in subclass to define child agents.
        
        Returns:
            Dictionary mapping agent names to agent instances
        """
        return {}
    
    def register_tool(self, name: str, tool_def: Dict[str, Any]):
        """Register a tool for this agent."""
        self.tools[name] = tool_def
        logger.debug(f"Registered tool: {name}")
    
    def register_child_agent(self, name: str, agent: 'BaseAgent'):
        """Register a child agent for delegation."""
        self.child_agents[name] = agent
        logger.debug(f"Registered child agent: {name}")
    
    async def execute_tool(self, tool_name: str, **kwargs) -> Any:
        """
        Execute a registered tool.
        
        Args:
            tool_name: Name of the tool to execute
            **kwargs: Arguments to pass to the tool
            
        Returns:
            Tool execution result
            
        Raises:
            ValueError: If tool not found
        """
        if tool_name not in self.tools:
            raise ValueError(f"Tool '{tool_name}' not found")
        
        tool_def = self.tools[tool_name]
        try:
            result = tool_def["callable"](**kwargs)
            logger.debug(f"✓ Tool executed: {tool_name}")
            return result
        except Exception as e:
            logger.error(f"✗ Tool execution failed: {tool_name}: {e}")
            self.state["error_count"] += 1
            raise
    
    async def delegate_to_child(self, agent_name: str, request: str) -> str:
        """
        Delegate a request to a child agent.
        
        Args:
            agent_name: Name of the child agent
            request: Request to delegate
            
        Returns:
            Response from child agent
            
        Raises:
            ValueError: If child agent not found
        """
        if agent_name not in self.child_agents:
            raise ValueError(f"Child agent '{agent_name}' not found")
        
        child = self.child_agents[agent_name]
        logger.info(f"→ Delegating to child agent: {agent_name}")
        
        result = child.process_request(request)
        logger.info(f"← Received response from: {agent_name}")
        return result
    
    def add_to_state(self, key: str, value: Any):
        """Add or update state information."""
        self.state[key] = value
    
    def get_state(self) -> Dict[str, Any]:
        """Get current agent state."""
        return self.state.copy()
    
    def as_tool(self) -> Dict[str, Any]:
        """
        Convert this agent to a tool definition for use by other agents.
        
        Returns:
            Tool definition that wraps this agent
        """
        return {
            "name": self.agent_id,
            "description": self.description,
            "callable": lambda request: self.process_request(request),
            "schema": {
                "type": "object",
                "properties": {
                    "request": {
                        "type": "string",
                        "description": f"Request for {self.display_name}",
                    }
                },
                "required": ["request"],
            },
        }
    
    def handle_request(self, request: str, context: Dict[str, Any] = None) -> str:
        """
        Main entry point for handling requests.
        
        Args:
            request: User request
            context: Optional context
            
        Returns:
            Agent response
        """
        try:
            self.state["request_count"] += 1
            response = self.process_request(request, context)
            return response
        except Exception as e:
            logger.error(f"Error handling request: {e}", exc_info=True)
            self.state["error_count"] += 1
            return f"I encountered an error: {str(e)}"
    
    def __str__(self) -> str:
        """String representation."""
        return f"{self.display_name} ({self.agent_id})"
    
    def __repr__(self) -> str:
        """Representation."""
        return f"<{self.__class__.__name__}({self.agent_id})>"


class ChildAgent(BaseAgent, ABC):
    """
    Base class for agents that are always children of other agents.
    
    These agents are specialized helpers that cannot function independently.
    """
    
    def __init__(self, config: AgentConfig):
        """Initialize child agent."""
        config.can_be_child = True
        super().__init__(config)
    
    def as_tool(self) -> Dict[str, Any]:
        """
        Child agents are always tools in parent's context.
        
        Returns:
            Tool definition
        """
        return super().as_tool()


class SpecializedAgent(BaseAgent, ABC):
    """
    Base class for specialized agents for specific modules.
    
    These agents have deep knowledge of one specific area.
    """
    
    def __init__(self, config: AgentConfig, module_number: int, module_name: str):
        """Initialize specialized agent."""
        self.module_number = module_number
        self.module_name = module_name
        super().__init__(config)
    
    def get_module_content_path(self) -> Path:
        """Get path to course module content."""
        content_dir = Path(__file__).parent.parent / "course_content"
        module_dir = content_dir / f"MODULE_{self.module_number}_{self.module_name.upper()}"
        return module_dir
    
    def load_course_content(self) -> str:
        """Load course content for this module."""
        try:
            module_path = self.get_module_content_path()
            if not module_path.exists():
                logger.warning(f"Module content not found at {module_path}")
                return ""
            
            # Load all markdown files in the module
            content_parts = []
            for md_file in sorted(module_path.glob("*.md")):
                try:
                    with open(md_file, "r") as f:
                        content_parts.append(f.read())
                except Exception as e:
                    logger.warning(f"Failed to load {md_file}: {e}")
            
            return "\n\n".join(content_parts)
        except Exception as e:
            logger.error(f"Error loading course content: {e}")
            return ""


# Tool utilities

def create_tool(
    name: str,
    description: str,
    callable_func,
    schema: Dict[str, Any] = None,
) -> Dict[str, Any]:
    """
    Create a tool definition.
    
    Args:
        name: Tool name
        description: Tool description
        callable_func: Callable that implements the tool
        schema: JSON schema for parameters (optional)
        
    Returns:
        Tool definition dictionary
    """
    return {
        "name": name,
        "description": description,
        "callable": callable_func,
        "schema": schema or {
            "type": "object",
            "properties": {},
            "required": [],
        },
    }
