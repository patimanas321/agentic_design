"""
Module 4: EUREKA Agent - Reward Learning and Optimization

Expert in reward function design and reinforcement learning.
"""

from typing import Dict, Any

from base_agent import SpecializedAgent, AgentConfig, create_tool


class EurekaAgent(SpecializedAgent):
    """Expert in EUREKA reward learning and optimization."""
    
    def __init__(self):
        """Initialize the EUREKA Agent."""
        config = AgentConfig(
            agent_id="agent-eureka",
            display_name="EUREKA Expert",
            description="Expert in EUREKA reward learning and reinforcement learning optimization",
        )
        
        super().__init__(config, module_number=4, module_name="EUREKA")
        self.tools = self._register_tools()
    
    def _register_tools(self) -> Dict[str, Any]:
        """Register tools for reward learning."""
        tools = {}
        
        tools["design_reward_function"] = create_tool(
            name="design_reward_function",
            description="Design a reward function for a task",
            callable_func=lambda task: f"Reward function for {task}",
        )
        
        tools["analyze_learning_curve"] = create_tool(
            name="analyze_learning_curve",
            description="Analyze RL training progress",
            callable_func=lambda metrics: "Learning curve analysis",
        )
        
        return tools
    
    def get_tools(self) -> Dict[str, Any]:
        """Return available tools."""
        return self.tools
    
    def process_request(self, request: str, context: Dict[str, Any] = None) -> str:
        """Process reward learning questions."""
        course_content = self.load_course_content()
        
        return f"""I'm here to help you master reward learning and optimization!

Your Question: {request}

## Key Topics
- **Reward Design**: Creating effective reward signals
- **Reinforcement Learning**: RL principles and algorithms
- **Optimization**: Training and convergence strategies
- **Evaluation**: Assessing learning progress
- **Real-World RL**: Handling constraints and trade-offs

## Tools
- 🎯 Design reward functions
- 📈 Analyze learning curves
- ⚖️ Balance reward trade-offs
- 🔧 Optimize RL algorithms
- 📊 Generate training scenarios

Reward functions are the bridge between agent behavior and human intent.

What would you like to optimize?
"""


def create_eureka_agent() -> EurekaAgent:
    """Create and return a EUREKA Agent instance."""
    return EurekaAgent()
