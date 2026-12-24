"""
Agent Registry - Central identities and metadata for all agents.

Follows ForgeLens pattern for agent management and registration.
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Optional


class AgentID(str, Enum):
    """Unique identifiers for all agents in the system."""
    
    # Core module agents (8 course modules)
    FUNDAMENTALS = "agent-fundamentals"
    TRUSTWORTHINESS = "agent-trustworthiness"
    MACRS = "agent-macrs"
    EUREKA = "agent-eureka"
    WEB_AGENTS = "agent-web-agents"
    MULTIMODAL = "agent-multimodal"
    PIPELINES = "agent-pipelines"
    APPLICATIONS = "agent-applications"
    
    # Orchestration
    ORCHESTRATOR = "agent-orchestrator"
    
    # Utilities
    INTERVIEW_COACH = "agent-interview-coach"


@dataclass(frozen=True)
class AgentEntry:
    """Metadata for a registered agent."""
    
    agent_id: AgentID
    name: str
    display_name: str
    description: str
    module_number: Optional[int] = None
    capabilities: list[str] = field(default_factory=list)
    can_be_child: bool = True
    tool_name: str = ""
    arg_name: str = "request"
    arg_description: str = ""
    
    @property
    def module_path(self) -> str:
        """Get the module path for this agent."""
        if self.module_number:
            return f"{self.module_number:02d}_{self.name.replace('-', '_').upper()}"
        return self.name.replace("-", "_").upper()


# Central Agent Registry
AGENT_REGISTRY: dict[AgentID, AgentEntry] = {
    AgentID.FUNDAMENTALS: AgentEntry(
        agent_id=AgentID.FUNDAMENTALS,
        name="fundamentals",
        display_name="Fundamentals Agent",
        description="Expert in AI agent fundamentals, reasoning frameworks, and decision-making architectures",
        module_number=1,
        capabilities=[
            "Explain agent foundations",
            "Teach ReAct framework",
            "Design simple agents",
            "Generate tutorial content",
            "Create interview questions",
        ],
    ),
    
    AgentID.TRUSTWORTHINESS: AgentEntry(
        agent_id=AgentID.TRUSTWORTHINESS,
        name="trustworthiness",
        display_name="Trustworthiness Agent",
        description="Specializes in AI safety, guardrails, human oversight, and trustworthy agent design",
        module_number=2,
        capabilities=[
            "Explain safety frameworks",
            "Design guardrails",
            "Implement human oversight",
            "Analyze trust metrics",
            "Audit agent behavior",
        ],
    ),
    
    AgentID.MACRS: AgentEntry(
        agent_id=AgentID.MACRS,
        name="macrs",
        display_name="MACRS Agent",
        description="Expert in Multi-Agent Conversational Recommender Systems with feedback and reflection",
        module_number=3,
        capabilities=[
            "Design multi-agent systems",
            "Implement conversational flows",
            "Handle user feedback",
            "Build recommender logic",
            "Coordinate agent communication",
        ],
    ),
    
    AgentID.EUREKA: AgentEntry(
        agent_id=AgentID.EUREKA,
        name="eureka",
        display_name="EUREKA Agent",
        description="Specializes in reward function learning, reinforcement learning design, and optimization",
        module_number=4,
        capabilities=[
            "Design reward functions",
            "Explain RL concepts",
            "Generate training scenarios",
            "Optimize agent behavior",
            "Analyze learning curves",
        ],
    ),
    
    AgentID.WEB_AGENTS: AgentEntry(
        agent_id=AgentID.WEB_AGENTS,
        name="web-agents",
        display_name="Web Agents Expert",
        description="Expert in WebVoyager, multimodal web navigation, and real-world web task automation",
        module_number=5,
        capabilities=[
            "Design web agents",
            "Explain browser automation",
            "Build navigation strategies",
            "Handle multimodal input",
            "Debug web interactions",
        ],
    ),
    
    AgentID.MULTIMODAL: AgentEntry(
        agent_id=AgentID.MULTIMODAL,
        name="multimodal",
        display_name="Multimodal Agent",
        description="Specializes in multimodal AI, vision-language models, and complex content generation",
        module_number=6,
        capabilities=[
            "Process multimodal inputs",
            "Design vision-language pipelines",
            "Build content generation systems",
            "Handle image/text coordination",
            "Optimize multimodal workflows",
        ],
    ),
    
    AgentID.PIPELINES: AgentEntry(
        agent_id=AgentID.PIPELINES,
        name="pipelines",
        display_name="Pipelines Agent",
        description="Expert in complex agent pipelines, orchestration, composition, and system design",
        module_number=7,
        capabilities=[
            "Design agent pipelines",
            "Optimize orchestration",
            "Build system architectures",
            "Handle async workflows",
            "Manage resource constraints",
        ],
    ),
    
    AgentID.APPLICATIONS: AgentEntry(
        agent_id=AgentID.APPLICATIONS,
        name="applications",
        display_name="Applications Agent",
        description="Specializes in real-world applications, smart systems, and production deployment",
        module_number=8,
        capabilities=[
            "Design application agents",
            "Build real-world systems",
            "Handle production concerns",
            "Optimize user experience",
            "Deploy autonomous systems",
        ],
    ),
    
    # Orchestrator
    AgentID.ORCHESTRATOR: AgentEntry(
        agent_id=AgentID.ORCHESTRATOR,
        name="orchestrator",
        display_name="System Orchestrator",
        description="Coordinates all agents, routes requests, and manages multi-agent workflows",
        capabilities=[
            "Route requests",
            "Coordinate agents",
            "Manage workflows",
            "Track state",
            "Handle escalation",
        ],
        can_be_child=False,
    ),
    
    # Interview coach
    AgentID.INTERVIEW_COACH: AgentEntry(
        agent_id=AgentID.INTERVIEW_COACH,
        name="interview-coach",
        display_name="Interview Coach",
        description="Helps prepare for interviews on agentic AI design with practice questions and feedback",
        capabilities=[
            "Generate interview questions",
            "Provide feedback",
            "Explain concepts",
            "Suggest improvements",
            "Track progress",
        ],
    ),
}


def get_agent_entry(agent_id: AgentID) -> Optional[AgentEntry]:
    """Get agent entry from registry."""
    return AGENT_REGISTRY.get(agent_id)


def get_agent_by_name(name: str) -> Optional[AgentEntry]:
    """Get agent entry by name."""
    for entry in AGENT_REGISTRY.values():
        if entry.name == name or entry.display_name == name:
            return entry
    return None


def list_all_agents() -> list[AgentEntry]:
    """List all registered agents."""
    return list(AGENT_REGISTRY.values())


def list_module_agents() -> list[AgentEntry]:
    """List agents for course modules (1-8)."""
    return sorted(
        [entry for entry in AGENT_REGISTRY.values() if entry.module_number],
        key=lambda x: x.module_number or 0
    )
