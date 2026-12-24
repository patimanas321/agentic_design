#!/usr/bin/env python3
"""
Simplified Agent Runner - Compatible with Python 3.9

Since agent-framework requires Python 3.10+, this runner provides
a demonstration of the agent structure and capabilities without
the full MAF package.

Usage:
    python3 run_agents.py
"""

import sys
import os
import logging
from pathlib import Path
from typing import Dict, List
from datetime import datetime

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Add agents to path
sys.path.insert(0, str(Path(__file__).parent))

from agent_registry import AGENT_REGISTRY, AgentID
from base_agent import BaseAgent
from config.settings import AzureConfig


class AgentRunner:
    """Simplified runner for demonstrating agents (Python 3.9 compatible)."""
    
    def __init__(self):
        self.agents: Dict[AgentID, dict] = {}
        self.load_agents()
    
    def load_agents(self):
        """Load all agents from registry."""
        logger.info("="*70)
        logger.info("LOADING AGENT REGISTRY")
        logger.info("="*70)
        
        for agent_id, entry in AGENT_REGISTRY.items():
            self.agents[agent_id] = {
                "entry": entry,
                "status": "loaded",
                "created_at": datetime.now().isoformat()
            }
            logger.info(f"✓ {entry.display_name} ({agent_id.value})")
        
        logger.info(f"\nTotal agents loaded: {len(self.agents)}")
    
    def show_agent_details(self, agent_id: AgentID):
        """Show details for a specific agent."""
        if agent_id not in self.agents:
            logger.error(f"Agent not found: {agent_id}")
            return
        
        agent_data = self.agents[agent_id]
        entry = agent_data["entry"]
        
        logger.info(f"\n{'='*70}")
        logger.info(f"AGENT DETAILS: {entry.display_name}")
        logger.info(f"{'='*70}")
        logger.info(f"ID: {entry.agent_id.value}")
        logger.info(f"Name: {entry.name}")
        logger.info(f"Description: {entry.description}")
        logger.info(f"Module: Module {entry.module_number}" if entry.module_number else "Module: N/A")
        logger.info(f"Tool Name: {entry.tool_name or 'N/A'}")
        logger.info(f"Can be child agent: {entry.can_be_child}")
        
        if entry.capabilities:
            logger.info(f"Capabilities:")
            for cap in entry.capabilities:
                logger.info(f"  - {cap}")
        
        # Try to load prompt
        agent_name = entry.name.replace("-", "_")
        prompt_path = Path(__file__).parent / "agents" / agent_name / "prompt.md"
        if prompt_path.exists():
            with open(prompt_path) as f:
                prompt_lines = f.readlines()
            logger.info(f"\nPrompt File: ✓ ({len(prompt_lines)} lines)")
            logger.info("First 3 lines:")
            for line in prompt_lines[:3]:
                logger.info(f"  {line.rstrip()}")
        
        logger.info(f"{'='*70}\n")
    
    def run_demo(self):
        """Run a demonstration."""
        logger.info("\n" + "="*70)
        logger.info("AGENT DEMONSTRATION")
        logger.info("="*70)
        
        logger.info("\nConfiguration:")
        logger.info(f"Azure OpenAI Endpoint: {AzureConfig.AZURE_OPENAI_ENDPOINT}")
        logger.info(f"Azure OpenAI Deployment: {AzureConfig.AZURE_OPENAI_DEPLOYMENT}")
        logger.info(f"API Version: {AzureConfig.AZURE_OPENAI_API_VERSION}")
        
        logger.info("\nAgent Summary:")
        for agent_id, agent_data in self.agents.items():
            entry = agent_data["entry"]
            logger.info(f"  - {entry.display_name:30} ({agent_id.value})")
        
        logger.info("\n" + "="*70)
        logger.info("NEXT STEPS")
        logger.info("="*70)
        logger.info("\n1. Install agent-framework with Python 3.10+:")
        logger.info("   pip install agent-framework[azure,devui]==1.0.0b260130")
        logger.info("\n2. Configure Azure credentials in .env file")
        logger.info("\n3. Run with MAF DevServer:")
        logger.info("   python main.py")
        logger.info("\n4. Access DevUI at: http://127.0.0.1:8080")
        logger.info("="*70 + "\n")


def main():
    """Main entry point."""
    try:
        runner = AgentRunner()
        
        # Show details for first agent as example
        runner.show_agent_details(AgentID.FUNDAMENTALS)
        
        # Run demo
        runner.run_demo()
        
        logger.info("✓ All agents loaded successfully!")
        return 0
        
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
