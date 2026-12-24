"""
Main Entry Point - MAF-based Agent System with DevUI

This script orchestrates the agent system:
1. Configuration loading
2. Agent initialization
3. Service startup
4. DevUI server launch

Usage:
    python main.py                      # Start with defaults
    python main.py --no-devui          # Run without DevUI
    python main.py --debug              # Enable debug mode
    python main.py --port 8000          # Specify API port

Then visit: http://localhost:8001 (DevUI)
API: http://localhost:8000
"""

import sys
import os
import logging
import argparse
from pathlib import Path
from datetime import datetime
import asyncio
import json

# Setup path
sys.path.insert(0, os.path.dirname(__file__))

from config.settings import settings
from services.agent_manager import get_agent_manager, AgentManager
from services.course_tools import get_course_tools
from agent_registry import AGENT_REGISTRY, AgentID, list_module_agents

# Configure logging
def setup_logging(log_level: str = "INFO"):
    """Setup logging for the application."""
    log_dir = settings.app.get_log_dir()
    
    logger = logging.getLogger()
    logger.setLevel(getattr(logging, log_level))
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(getattr(logging, log_level))
    
    # File handler
    log_file = log_dir / f"agents_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    file_handler = logging.FileHandler(log_file)
    file_handler.setLevel(getattr(logging, log_level))
    
    # Formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    console_handler.setFormatter(formatter)
    file_handler.setFormatter(formatter)
    
    # Remove existing handlers
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
    
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    
    return logger


logger = setup_logging(settings.app.LOG_LEVEL)


def print_banner():
    """Print startup banner."""
    banner = """
╔════════════════════════════════════════════════════════════════╗
║                                                                ║
║     🚀 AGENTIC DESIGN - MAF-BASED AGENT SYSTEM                ║
║                                                                ║
║     Microsoft Agent Framework for Course Modules             ║
║     8 Specialized Agents + Orchestration                      ║
║                                                                ║
╚════════════════════════════════════════════════════════════════╝
    """
    print(banner)


def print_agent_summary():
    """Print summary of initialized agents."""
    print("\n" + "="*60)
    print("AGENT SYSTEM INITIALIZED")
    print("="*60 + "\n")
    
    for entry in list_module_agents():
        print(f"  📌 {entry.module_number}. {entry.display_name}")
        print(f"     {entry.description}")
        print()


def print_startup_info(manager: AgentManager, devui_enabled: bool = False):
    """Print startup information."""
    print("\n" + "="*60)
    print("SYSTEM READY")
    print("="*60)
    
    print(f"\n✓ Agents: {len(manager.agents)} initialized")
    print(f"✓ Environment: {settings.app.ENV}")
    print(f"✓ Debug Mode: {settings.app.DEBUG}")
    
    if devui_enabled:
        print(f"\n📱 DevUI Interface:")
        print(f"   🌐 http://localhost:{settings.app.DEVUI_PORT}")
        print(f"\n📡 REST API:")
        print(f"   🌐 http://localhost:{settings.app.API_PORT}")
    
    print(f"\n📂 Logs: {settings.app.LOG_DIR}")
    print(f"📚 Course Content: {settings.app.COURSE_CONTENT_DIR}")
    
    print("\n" + "="*60)
    print("READY FOR REQUESTS")
    print("="*60 + "\n")


async def run_simple_demo():
    """Run a simple demo of the agent system."""
    logger.info("\n" + "="*60)
    logger.info("RUNNING DEMO")
    logger.info("="*60)
    
    manager = get_agent_manager()
    
    # Demo request to Fundamentals Agent
    logger.info("\n📌 Demo: Fundamentals Agent")
    logger.info("-" * 60)
    
    response = manager.route_request(
        AgentID.FUNDAMENTALS,
        "What is the ReAct framework and how does it work?"
    )
    
    logger.info(f"Request: What is the ReAct framework?")
    logger.info(f"Response (first 200 chars): {response[:200]}...")
    
    # Demo with MACRS Agent
    logger.info("\n📌 Demo: MACRS Agent")
    logger.info("-" * 60)
    
    response = manager.route_request(
        AgentID.MACRS,
        "How do I design a multi-agent conversational system?"
    )
    
    logger.info(f"Request: How do I design a multi-agent system?")
    logger.info(f"Response (first 200 chars): {response[:200]}...")
    
    # Print status
    logger.info("\n📊 System Status:")
    logger.info(json.dumps(manager.get_status(), indent=2))


async def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="MAF-based Agent System for Agentic Design Course"
    )
    parser.add_argument(
        "--no-devui",
        action="store_true",
        help="Disable DevUI interface"
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug mode"
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run demo then exit"
    )
    parser.add_argument(
        "--port",
        type=int,
        default=settings.app.API_PORT,
        help="API port (default: 8000)"
    )
    parser.add_argument(
        "--devui-port",
        type=int,
        default=settings.app.DEVUI_PORT,
        help="DevUI port (default: 8001)"
    )
    
    args = parser.parse_args()
    
    # Print banner
    print_banner()
    
    # Update settings if needed
    if args.debug:
        settings.app.DEBUG = True
        logger.setLevel(logging.DEBUG)
    
    # Initialize agent manager
    logger.info("Initializing Agent Manager...")
    manager = get_agent_manager()
    
    # Initialize course tools
    logger.info("Loading Course Tools...")
    tools = get_course_tools()
    
    # Print summary
    print_agent_summary()
    
    # Run demo if requested
    if args.demo:
        await run_simple_demo()
        logger.info("\n✓ Demo complete")
        return 0
    
    # Print startup info
    print_startup_info(manager, devui_enabled=not args.no_devui)
    
    # TODO: Start REST API server
    # TODO: Start DevUI server if enabled
    
    logger.info("Agent system is ready!")
    logger.info("Run with --demo to see example agent interactions")
    logger.info("Press Ctrl+C to exit")
    
    # Keep running
    try:
        while True:
            await asyncio.sleep(1)
    except KeyboardInterrupt:
        logger.info("\n✓ Shutting down...")
        return 0


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
