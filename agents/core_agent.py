"""
Core Agent Implementation
Base classes and abstractions for agentic systems
"""

from abc import ABC, abstractmethod
from typing import Any, List, Dict, Optional, Union
from dataclasses import dataclass
from datetime import datetime
import json


@dataclass
class AgentObservation:
    """Represents agent perception of environment"""
    state: Dict[str, Any]
    timestamp: datetime
    metadata: Dict[str, Any] = None


@dataclass
class AgentAction:
    """Represents agent action in environment"""
    tool_name: str
    parameters: Dict[str, Any]
    reasoning: str = ""
    confidence: float = 1.0


@dataclass
class AgentReflection:
    """Represents agent learning/reflection"""
    action: AgentAction
    outcome: Any
    success: bool
    lesson: str = ""
    timestamp: datetime = None


class Tool(ABC):
    """Base class for agent tools/actions"""
    
    def __init__(self, name: str, description: str, schema: Dict = None):
        self.name = name
        self.description = description
        self.schema = schema or {}
    
    @abstractmethod
    def execute(self, **kwargs) -> Any:
        """Execute the tool with given parameters"""
        pass
    
    def to_dict(self) -> Dict:
        """Convert tool to dict for LLM context"""
        return {
            "name": self.name,
            "description": self.description,
            "parameters": self.schema
        }


class Memory(ABC):
    """Base class for agent memory systems"""
    
    def __init__(self):
        self.episodic: List[Dict] = []  # Past experiences
        self.semantic: Dict[str, Any] = {}  # Facts & knowledge
        self.working: Dict[str, Any] = {}  # Current context
    
    @abstractmethod
    def store(self, key: str, value: Any, memory_type: str = "working"):
        """Store information in memory"""
        pass
    
    @abstractmethod
    def retrieve(self, query: str, memory_type: str = "semantic") -> List[Any]:
        """Retrieve relevant information from memory"""
        pass
    
    @abstractmethod
    def update(self, key: str, value: Any, memory_type: str = "semantic"):
        """Update existing memory"""
        pass
    
    def remember_experience(self, reflection: AgentReflection):
        """Store experience for later learning"""
        self.episodic.append({
            "action": reflection.action.tool_name,
            "outcome": reflection.outcome,
            "success": reflection.success,
            "lesson": reflection.lesson,
            "timestamp": reflection.timestamp or datetime.now()
        })


class Environment(ABC):
    """Base class for agent environments"""
    
    def __init__(self, state_space: Dict, action_space: List[str]):
        self.state_space = state_space
        self.action_space = action_space
        self.current_state = None
        self.episode_history = []
    
    @abstractmethod
    def reset(self):
        """Reset environment to initial state"""
        pass
    
    @abstractmethod
    def step(self, action: AgentAction) -> tuple:
        """Execute action and return (observation, reward, done, info)"""
        pass
    
    @abstractmethod
    def observe(self) -> AgentObservation:
        """Get current observation"""
        pass


class Agent(ABC):
    """Base class for agents"""
    
    def __init__(self, 
                 name: str,
                 tools: List[Tool],
                 memory: Memory,
                 reasoning_model: Any = None):
        self.name = name
        self.tools = {tool.name: tool for tool in tools}
        self.memory = memory
        self.reasoning_model = reasoning_model
        self.action_history = []
        self.reflection_history = []
        self.goal = None
    
    def get_tool(self, tool_name: str) -> Optional[Tool]:
        """Get tool by name"""
        return self.tools.get(tool_name)
    
    @abstractmethod
    def observe(self, observation: AgentObservation):
        """Process sensory input"""
        pass
    
    @abstractmethod
    def reason(self, goal: str, context: Dict = None) -> AgentAction:
        """Generate action using reasoning model"""
        pass
    
    def act(self, action: AgentAction) -> Any:
        """Execute action"""
        tool = self.get_tool(action.tool_name)
        if not tool:
            raise ValueError(f"Tool '{action.tool_name}' not found")
        
        result = tool.execute(**action.parameters)
        self.action_history.append(action)
        return result
    
    @abstractmethod
    def reflect(self, outcome: Any) -> AgentReflection:
        """Learn from experience"""
        pass
    
    def set_goal(self, goal: str):
        """Set agent goal"""
        self.goal = goal
        self.memory.store("current_goal", goal, memory_type="working")
    
    def run_episode(self, goal: str, max_steps: int = 10) -> Dict[str, Any]:
        """Run a full episode with goal"""
        self.set_goal(goal)
        step = 0
        done = False
        episode_data = {
            "goal": goal,
            "actions": [],
            "reflections": [],
            "success": False
        }
        
        while not done and step < max_steps:
            # Reason about next action
            action = self.reason(goal, context={
                "step": step,
                "action_history": self.action_history
            })
            
            # Execute action
            outcome = self.act(action)
            episode_data["actions"].append({
                "step": step,
                "action": action.tool_name,
                "outcome": str(outcome)
            })
            
            # Reflect on outcome
            reflection = self.reflect(outcome)
            self.reflection_history.append(reflection)
            episode_data["reflections"].append({
                "step": step,
                "lesson": reflection.lesson,
                "success": reflection.success
            })
            
            if reflection.success:
                done = True
                episode_data["success"] = True
            
            step += 1
        
        return episode_data


class MultiAgentSystem(ABC):
    """Base class for multi-agent systems"""
    
    def __init__(self, agents: List[Agent], coordinator: 'Agent' = None):
        self.agents = {agent.name: agent for agent in agents}
        self.coordinator = coordinator
        self.interaction_history = []
        self.shared_memory: Dict[str, Any] = {}
    
    def add_agent(self, agent: Agent):
        """Add agent to system"""
        self.agents[agent.name] = agent
    
    def get_agent(self, name: str) -> Optional[Agent]:
        """Get agent by name"""
        return self.agents.get(name)
    
    @abstractmethod
    def coordinate(self, goal: str) -> Dict[str, Any]:
        """Coordinate agents to achieve goal"""
        pass
    
    def message_passing(self, source_agent: str, target_agent: str, message: str):
        """Send message between agents"""
        self.interaction_history.append({
            "from": source_agent,
            "to": target_agent,
            "message": message,
            "timestamp": datetime.now()
        })
    
    def update_shared_knowledge(self, key: str, value: Any):
        """Update shared knowledge"""
        self.shared_memory[key] = value


# Concrete implementations for common patterns

class SimpleReactiveAgent(Agent):
    """Simple reactive agent - directly maps inputs to outputs"""
    
    def __init__(self, name: str, tools: List[Tool], decision_rules: Dict = None):
        super().__init__(name, tools, Memory())
        self.decision_rules = decision_rules or {}
    
    def observe(self, observation: AgentObservation):
        """Store observation in working memory"""
        self.memory.working["last_observation"] = observation
    
    def reason(self, goal: str, context: Dict = None) -> AgentAction:
        """Use decision rules to select action"""
        # Simple rule-based reasoning
        for condition, action in self.decision_rules.items():
            if self._check_condition(condition, context):
                return AgentAction(
                    tool_name=action["tool"],
                    parameters=action.get("params", {}),
                    reasoning=f"Rule matched: {condition}"
                )
        
        # Default action
        return AgentAction(
            tool_name=list(self.tools.keys())[0] if self.tools else "noop",
            parameters={},
            reasoning="No rules matched, using default"
        )
    
    def reflect(self, outcome: Any) -> AgentReflection:
        """Simple reflection - check if goal achieved"""
        last_action = self.action_history[-1] if self.action_history else None
        success = outcome is not None and outcome != False
        
        reflection = AgentReflection(
            action=last_action,
            outcome=outcome,
            success=success,
            lesson=f"Action {last_action.tool_name if last_action else 'none'} {'succeeded' if success else 'failed'}"
        )
        return reflection
    
    def _check_condition(self, condition: str, context: Dict) -> bool:
        """Check if condition is met"""
        # Simple condition checker
        return True  # Override in subclass for real logic


class SimpleMemoryAgent(Agent):
    """Agent with memory for state-dependent problems"""
    
    def __init__(self, name: str, tools: List[Tool], reasoning_model=None):
        from core_agent import SimpleMemory
        super().__init__(name, tools, SimpleMemory(), reasoning_model)
    
    def observe(self, observation: AgentObservation):
        """Process observation and update memory"""
        self.memory.store(f"obs_{len(self.action_history)}", observation, "episodic")
        self.memory.working["current_state"] = observation.state
    
    def reason(self, goal: str, context: Dict = None) -> AgentAction:
        """Use memory to reason about action"""
        # Retrieve relevant past experiences
        past_experiences = self.memory.retrieve(goal, "episodic")
        
        # Simple reasoning: use first successful tool if available
        for exp in past_experiences:
            if exp.get("success"):
                return AgentAction(
                    tool_name=exp.get("action"),
                    parameters={},
                    reasoning=f"Learned from past experience: {exp.get('lesson')}"
                )
        
        # Default: try first available tool
        tool_name = list(self.tools.keys())[0] if self.tools else "noop"
        return AgentAction(
            tool_name=tool_name,
            parameters={},
            reasoning="No prior success, trying default action"
        )
    
    def reflect(self, outcome: Any) -> AgentReflection:
        """Learn from outcome and update memory"""
        last_action = self.action_history[-1] if self.action_history else None
        success = outcome is not None
        
        lesson = f"Tool {last_action.tool_name if last_action else 'unknown'} produced: {outcome}"
        
        reflection = AgentReflection(
            action=last_action,
            outcome=outcome,
            success=success,
            lesson=lesson
        )
        
        # Remember this experience
        self.memory.remember_experience(reflection)
        
        return reflection


class SimpleMemory(Memory):
    """Simple in-memory implementation"""
    
    def store(self, key: str, value: Any, memory_type: str = "working"):
        """Store in appropriate memory"""
        if memory_type == "episodic":
            self.episodic.append({"key": key, "value": value})
        elif memory_type == "semantic":
            self.semantic[key] = value
        else:
            self.working[key] = value
    
    def retrieve(self, query: str, memory_type: str = "semantic") -> List[Any]:
        """Retrieve from memory"""
        if memory_type == "episodic":
            return [exp for exp in self.episodic if query.lower() in str(exp).lower()]
        elif memory_type == "semantic":
            return [self.semantic.get(query, [])]
        else:
            return [self.working.get(query, [])]
    
    def update(self, key: str, value: Any, memory_type: str = "semantic"):
        """Update memory"""
        if memory_type == "semantic":
            self.semantic[key] = value
        elif memory_type == "working":
            self.working[key] = value
