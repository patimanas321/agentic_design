"""
Module 8: Applications Agent - Real-World Agent Systems and Deployment

Expert in production applications and real-world AI deployments.
"""

from typing import Dict, Any

from base_agent import SpecializedAgent, AgentConfig, create_tool


class ApplicationsAgent(SpecializedAgent):
    """Expert in real-world AI applications and production deployment."""
    
    def __init__(self):
        """Initialize the Applications Agent."""
        config = AgentConfig(
            agent_id="agent-applications",
            display_name="Applications Expert",
            description="Expert in real-world AI applications, autonomous systems, and production deployment",
        )
        
        super().__init__(config, module_number=8, module_name="APPLICATIONS")
        self.tools = self._register_tools()
    
    def _register_tools(self) -> Dict[str, Any]:
        """Register tools for applications."""
        tools = {}
        
        tools["design_application"] = create_tool(
            name="design_application",
            description="Design a real-world application agent",
            callable_func=lambda use_case: f"Application design for {use_case}",
        )
        
        tools["plan_deployment"] = create_tool(
            name="plan_deployment",
            description="Plan production deployment of an agent",
            callable_func=lambda system: "Deployment plan",
        )
        
        return tools
    
    def get_tools(self) -> Dict[str, Any]:
        """Return available tools."""
        return self.tools
    
    def process_request(self, request: str, context: Dict[str, Any] = None) -> str:
        """Process application and deployment questions."""
        course_content = self.load_course_content()
        
        return f"""I'm here to help you build Real-World AI Applications!

Your Question: {request}

## Key Topics
- **Application Design**: Building production-ready systems
- **Smart Systems**: Autonomous parking, robotics, IoT
- **Deployment**: Getting agents to production
- **Monitoring**: Observability and telemetry
- **User Experience**: Designing for trust and understanding
- **Business Value**: Creating real-world impact

## Capabilities
- 🏢 Design real-world applications
- 🤖 Build autonomous systems
- 📦 Plan production deployments
- 📊 Create monitoring systems
- 👥 Optimize user experience
- 💰 Measure business value

The ultimate test of AI agents is whether they create real value in the real world.

What application would you like to build?
"""


def create_applications_agent() -> ApplicationsAgent:
    """Create and return an Applications Agent instance."""
    return ApplicationsAgent()
