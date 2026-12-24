"""
Agentic Design - Microsoft Agent Framework Implementation

A complete MAF-based multi-agent system for the Agentic Design course.

Modules:
- Module 1: Fundamentals - Agent architecture and reasoning
- Module 2: Trustworthiness - AI safety and guardrails
- Module 3: MACRS - Multi-agent conversational systems
- Module 4: EUREKA - Reward learning and optimization
- Module 5: Web Agents - Multimodal web navigation
- Module 6: Multimodal - Vision-language models
- Module 7: Pipelines - Complex agent orchestration
- Module 8: Applications - Real-world deployments

Quick Start:
    from services import get_agent_manager
    from agent_registry import AgentID
    
    manager = get_agent_manager()
    response = manager.route_request(
        AgentID.FUNDAMENTALS,
        "What is the ReAct framework?"
    )
"""

from .agent_registry import AGENT_REGISTRY, AgentID, list_module_agents, get_agent_entry
from .base_agent import BaseAgent, SpecializedAgent, AgentConfig
from .agents import (
    FundamentalsAgent,
    TrustworthinessAgent,
    MACRSAgent,
    EurekaAgent,
    WebAgentsExpert,
    MultimodalAgent,
    PipelinesAgent,
    ApplicationsAgent,
)
from .services import get_agent_manager, get_course_tools
from .config import settings

__version__ = "1.0.0"
__all__ = [
    # Core
    "BaseAgent",
    "SpecializedAgent",
    "AgentConfig",
    # Registry
    "AGENT_REGISTRY",
    "AgentID",
    "get_agent_entry",
    "list_module_agents",
    # Agents
    "FundamentalsAgent",
    "TrustworthinessAgent",
    "MACRSAgent",
    "EurekaAgent",
    "WebAgentsExpert",
    "MultimodalAgent",
    "PipelinesAgent",
    "ApplicationsAgent",
    # Services
    "get_agent_manager",
    "get_course_tools",
    # Configuration
    "settings",
]
