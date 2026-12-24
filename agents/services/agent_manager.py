"""
Agent Manager Service - Manage agent lifecycle and orchestration.

Follows ForgeLens pattern for:
- Dynamic agent creation
- Agent registry management
- Multi-agent coordination
- Workflow orchestration
"""

import logging
from typing import Dict, Optional, List
from datetime import datetime

from agent_registry import AGENT_REGISTRY, AgentID, AgentEntry
from agents import (
    FundamentalsAgent,
    TrustworthinessAgent,
    MACRSAgent,
    EurekaAgent,
    WebAgentsExpert,
    MultimodalAgent,
    PipelinesAgent,
    ApplicationsAgent,
)
from base_agent import BaseAgent

logger = logging.getLogger(__name__)


class AgentManager:
    """
    Manages agent lifecycle and orchestration.
    
    Responsibilities:
    - Create and initialize agents
    - Maintain agent registry
    - Route requests to appropriate agents
    - Coordinate multi-agent workflows
    - Track agent state and telemetry
    """
    
    def __init__(self):
        """Initialize the agent manager."""
        self.agents: Dict[AgentID, BaseAgent] = {}
        self.agent_history: List[Dict] = []
        self.created_at = datetime.now()
        
        logger.info("🚀 Initializing Agent Manager")
        self._initialize_all_agents()
    
    def _initialize_all_agents(self):
        """Initialize all 8 module agents + orchestrator."""
        logger.info("\n" + "="*60)
        logger.info("INITIALIZING AGENTS")
        logger.info("="*60 + "\n")
        
        # Create all agents
        agents_to_create = [
            (AgentID.FUNDAMENTALS, FundamentalsAgent()),
            (AgentID.TRUSTWORTHINESS, TrustworthinessAgent()),
            (AgentID.MACRS, MACRSAgent()),
            (AgentID.EUREKA, EurekaAgent()),
            (AgentID.WEB_AGENTS, WebAgentsExpert()),
            (AgentID.MULTIMODAL, MultimodalAgent()),
            (AgentID.PIPELINES, PipelinesAgent()),
            (AgentID.APPLICATIONS, ApplicationsAgent()),
        ]
        
        for agent_id, agent in agents_to_create:
            self.agents[agent_id] = agent
            logger.info(f"✓ Created {agent.display_name}")
        
        logger.info(f"\n✓ Initialized {len(self.agents)} agents")
    
    def get_agent(self, agent_id: AgentID) -> Optional[BaseAgent]:
        """
        Get an agent by ID.
        
        Args:
            agent_id: The agent ID to retrieve
            
        Returns:
            The agent instance or None if not found
        """
        return self.agents.get(agent_id)
    
    def get_agent_by_name(self, name: str) -> Optional[BaseAgent]:
        """
        Get an agent by display name or name.
        
        Args:
            name: Agent name or display name
            
        Returns:
            The agent instance or None if not found
        """
        for agent in self.agents.values():
            if agent.display_name.lower() == name.lower() or agent.agent_id.lower() == name.lower():
                return agent
        return None
    
    def list_agents(self) -> List[AgentEntry]:
        """List all registered agents."""
        return list(AGENT_REGISTRY.values())
    
    def list_module_agents(self) -> List[BaseAgent]:
        """List only module agents (1-8)."""
        return [
            self.agents[AgentID.FUNDAMENTALS],
            self.agents[AgentID.TRUSTWORTHINESS],
            self.agents[AgentID.MACRS],
            self.agents[AgentID.EUREKA],
            self.agents[AgentID.WEB_AGENTS],
            self.agents[AgentID.MULTIMODAL],
            self.agents[AgentID.PIPELINES],
            self.agents[AgentID.APPLICATIONS],
        ]
    
    def route_request(self, agent_id: AgentID, request: str, context: Dict = None) -> str:
        """
        Route a request to the specified agent.
        
        Args:
            agent_id: Target agent ID
            request: User request
            context: Optional context dictionary
            
        Returns:
            Agent response
        """
        agent = self.get_agent(agent_id)
        if not agent:
            return f"Agent {agent_id} not found"
        
        # Log request
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "agent_id": agent_id.value,
            "agent_name": agent.display_name,
            "request": request[:100],  # Truncate for logging
        }
        self.agent_history.append(log_entry)
        
        # Route to agent
        try:
            response = agent.handle_request(request, context)
            log_entry["success"] = True
            log_entry["response_length"] = len(response)
            return response
        except Exception as e:
            log_entry["success"] = False
            log_entry["error"] = str(e)
            logger.error(f"Error routing request to {agent_id}: {e}", exc_info=True)
            return f"Error: {str(e)}"
    
    def get_status(self) -> Dict:
        """Get current manager status."""
        return {
            "created_at": self.created_at.isoformat(),
            "total_agents": len(self.agents),
            "total_requests": len(self.agent_history),
            "agents": {
                agent.agent_id: {
                    "name": agent.display_name,
                    "request_count": agent.state.get("request_count", 0),
                    "error_count": agent.state.get("error_count", 0),
                }
                for agent in self.agents.values()
            }
        }
    
    def get_agent_stats(self, agent_id: AgentID) -> Dict:
        """Get statistics for a specific agent."""
        agent = self.get_agent(agent_id)
        if not agent:
            return {}
        
        return {
            "agent_id": agent.agent_id,
            "display_name": agent.display_name,
            "state": agent.get_state(),
            "tools": list(agent.tools.keys()),
            "request_history": [
                log for log in self.agent_history
                if log.get("agent_id") == agent_id.value
            ]
        }


# Global agent manager instance
_manager: Optional[AgentManager] = None


def get_agent_manager() -> AgentManager:
    """Get the global agent manager instance."""
    global _manager
    if _manager is None:
        _manager = AgentManager()
    return _manager


def create_agent_manager() -> AgentManager:
    """Create a new agent manager instance."""
    return AgentManager()
