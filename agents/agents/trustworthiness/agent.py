"""
Module 2: Trustworthiness Agent - AI Safety and Guardrails

Expert in AI safety, trustworthiness, and responsible AI design.
"""

from typing import Dict, Any

from base_agent import SpecializedAgent, AgentConfig, create_tool


class TrustworthinessAgent(SpecializedAgent):
    """Expert in AI safety, trustworthiness, and responsible AI design."""
    
    def __init__(self):
        """Initialize the Trustworthiness Agent."""
        config = AgentConfig(
            agent_id="agent-trustworthiness",
            display_name="Trustworthiness Expert",
            description="Expert in AI safety, guardrails, human oversight, and responsible AI",
        )
        
        super().__init__(config, module_number=2, module_name="TRUSTWORTHINESS")
        self.tools = self._register_tools()
    
    def _register_tools(self) -> Dict[str, Any]:
        """Register tools for safety and trustworthiness."""
        tools = {}
        
        tools["design_guardrails"] = create_tool(
            name="design_guardrails",
            description="Design safety guardrails for an agent",
            callable_func=lambda agent_type, risks: f"Safety guardrails for {agent_type}: {risks}",
            schema={
                "type": "object",
                "properties": {
                    "agent_type": {"type": "string"},
                    "risks": {"type": "array", "items": {"type": "string"}},
                },
                "required": ["agent_type"],
            },
        )
        
        tools["audit_behavior"] = create_tool(
            name="audit_behavior",
            description="Audit agent behavior for safety concerns",
            callable_func=lambda trace: f"Audit results for behavior trace",
            schema={
                "type": "object",
                "properties": {
                    "trace": {"type": "array", "items": {"type": "object"}},
                },
                "required": ["trace"],
            },
        )
        
        return tools
    
    def get_tools(self) -> Dict[str, Any]:
        """Return available tools."""
        return self.tools
    
    def process_request(self, request: str, context: Dict[str, Any] = None) -> str:
        """Process safety and trustworthiness questions."""
        course_content = self.load_course_content()
        
        return f"""I'm here to help you build trustworthy AI agents!

Your Question: {request}

## Key Topics
- **Safety Frameworks**: Guardrails and monitoring
- **Human Oversight**: Supervision and intervention
- **Risk Assessment**: Identifying failure modes
- **Trust Metrics**: Measuring trustworthiness
- **Compliance**: Security and privacy

## My Tools
- 🛡️ Design safety guardrails
- 🔍 Audit agent behavior
- 📋 Create safety requirements
- ⚠️ Identify risks and mitigations

Safety is not a limitation—it's the foundation for deploying trustworthy AI systems.

What aspect of agent trustworthiness would you like to explore?
"""


def create_trustworthiness_agent() -> TrustworthinessAgent:
    """Create and return a Trustworthiness Agent instance."""
    return TrustworthinessAgent()
