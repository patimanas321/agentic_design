"""
Agent implementations - Specialized agents for each course module.

Each agent is a MAF ChatAgent with:
- Deep knowledge of its module
- Specific tools and capabilities
- Support for multi-agent workflows
- Integration with course content

Module 1: Fundamentals - AI Agent Foundations
Module 2: Trustworthiness - AI Safety and Guardrails
Module 3: MACRS - Multi-Agent Conversational Systems
Module 4: EUREKA - Reward Learning and Optimization
Module 5: Web Agents - Multimodal Web Navigation
Module 6: Multimodal - Vision-Language Models
Module 7: Pipelines - Complex Orchestration
Module 8: Applications - Real-World Systems
"""

from .fundamentals import FundamentalsAgent
from .trustworthiness import TrustworthinessAgent
from .macrs import MACRSAgent
from .eureka import EurekaAgent
from .web_agents import WebAgentsExpert
from .multimodal import MultimodalAgent
from .pipelines import PipelinesAgent
from .applications import ApplicationsAgent

__all__ = [
    "FundamentalsAgent",
    "TrustworthinessAgent",
    "MACRSAgent",
    "EurekaAgent",
    "WebAgentsExpert",
    "MultimodalAgent",
    "PipelinesAgent",
    "ApplicationsAgent",
]
