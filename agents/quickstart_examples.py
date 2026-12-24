#!/usr/bin/env python3
"""
Quick Start Guide - MAF Agent System Usage Examples

Run this file to see practical examples of using the agent system.
"""

import sys
sys.path.insert(0, '.')

from services import get_agent_manager, get_course_tools
from agent_registry import AgentID, list_module_agents

def print_header(title):
    """Print a formatted header."""
    print(f"\n{'='*70}")
    print(f"  {title}")
    print(f"{'='*70}\n")

def example_1_basic_routing():
    """Example 1: Basic request routing."""
    print_header("Example 1: Basic Request Routing")
    
    manager = get_agent_manager()
    
    # Route a request to Fundamentals Agent
    print("🎯 Query: 'What is the ReAct framework?'")
    print("📌 Target: Fundamentals Agent\n")
    
    response = manager.route_request(
        AgentID.FUNDAMENTALS,
        "What is the ReAct framework?"
    )
    
    # Print first 300 chars
    print(f"Response (truncated):\n{response[:300]}...\n")
    
    print("✅ Successfully routed request to agent!\n")

def example_2_multiple_agents():
    """Example 2: Query multiple agents."""
    print_header("Example 2: Query Multiple Agents")
    
    manager = get_agent_manager()
    
    queries = [
        (AgentID.FUNDAMENTALS, "What is an AI agent?"),
        (AgentID.TRUSTWORTHINESS, "How do I ensure my agent is safe?"),
        (AgentID.MACRS, "What is a conversational system?"),
        (AgentID.EUREKA, "How do I design a reward function?"),
    ]
    
    for agent_id, query in queries:
        print(f"📌 Agent: {agent_id.value}")
        print(f"❓ Query: {query}")
        
        response = manager.route_request(agent_id, query)
        # Print just the first 100 chars to show it works
        print(f"✅ Response (first 100 chars): {response[:100]}...\n")

def example_3_list_agents():
    """Example 3: List all agents and their capabilities."""
    print_header("Example 3: Available Agents")
    
    print("All registered agents:\n")
    
    for entry in list_module_agents():
        print(f"Module {entry.module_number}: {entry.display_name}")
        print(f"  ID: {entry.agent_id}")
        print(f"  Description: {entry.description}")
        if entry.capabilities:
            print(f"  Capabilities:")
            for cap in entry.capabilities[:3]:
                print(f"    • {cap}")
        print()

def example_4_agent_statistics():
    """Example 4: Get agent statistics."""
    print_header("Example 4: Agent Statistics")
    
    manager = get_agent_manager()
    
    # Make some requests
    for agent_id in [AgentID.FUNDAMENTALS, AgentID.MACRS, AgentID.EUREKA]:
        manager.route_request(agent_id, "Tell me about your expertise")
    
    # Get system status
    print("System Status:")
    print("-" * 70)
    
    status = manager.get_status()
    print(f"Total Agents: {status['total_agents']}")
    print(f"Total Requests: {status['total_requests']}")
    print(f"Created At: {status['created_at']}\n")
    
    print("Per-Agent Statistics:")
    print("-" * 70)
    
    for agent_id, stats in status['agents'].items():
        print(f"{stats['name']:30s} | Requests: {stats['request_count']:2d} | Errors: {stats['error_count']}")
    
    print()

def example_5_course_tools():
    """Example 5: Use course tools."""
    print_header("Example 5: Course Tools")
    
    tools = get_course_tools()
    
    # Search for content
    print("🔍 Searching for 'ReAct framework'...\n")
    
    results = tools.search_content("ReAct framework")
    
    if results:
        print(f"Found {len(results)} matching sections:\n")
        for i, result in enumerate(results[:2]):
            print(f"Match {i+1}: {result['file']}")
            print(f"Content snippet:")
            print(result['content'][:200] + "...\n")
    else:
        print("No results found.\n")
    
    # Generate interview question
    print("-" * 70)
    print("\n📝 Generating Interview Question...\n")
    
    question = tools.generate_interview_question("Agent Design", "mid-level")
    print(question)

def example_6_full_workflow():
    """Example 6: Full workflow - Multi-step interaction."""
    print_header("Example 6: Full Workflow - Multi-Step Query")
    
    manager = get_agent_manager()
    
    workflow = [
        (AgentID.FUNDAMENTALS, 
         "What are the key components of an AI agent?"),
        (AgentID.TRUSTWORTHINESS,
         "How do I ensure my agent follows safety guidelines?"),
        (AgentID.MACRS,
         "How would I build a multi-agent system?"),
    ]
    
    print("Executing workflow:\n")
    
    for step, (agent_id, query) in enumerate(workflow, 1):
        print(f"Step {step}: Query {agent_id.value}")
        print(f"  Question: {query}")
        
        response = manager.route_request(agent_id, query)
        
        # Extract first sentence
        first_sentence = response.split('\n')[0]
        print(f"  Response: {first_sentence}\n")
    
    print("✅ Workflow complete!\n")

def example_7_creating_custom_query():
    """Example 7: Custom agent query."""
    print_header("Example 7: Custom Agent Query")
    
    manager = get_agent_manager()
    
    print("Interactive Agent Query Example:\n")
    
    # Get the Web Agents Expert
    web_agent = manager.get_agent(AgentID.WEB_AGENTS)
    
    print(f"Agent: {web_agent.display_name}")
    print(f"ID: {web_agent.agent_id}")
    print(f"Description: {web_agent.description}\n")
    
    # Custom query
    custom_query = "Design a web scraping agent for an e-commerce website"
    
    print(f"Query: {custom_query}\n")
    print("Response:")
    print("-" * 70)
    
    response = manager.route_request(AgentID.WEB_AGENTS, custom_query)
    print(response[:500] + "...")
    print("\n")

def main():
    """Run all examples."""
    print("\n")
    print("╔" + "="*68 + "╗")
    print("║" + " "*68 + "║")
    print("║" + "  MAF AGENT SYSTEM - QUICK START GUIDE & EXAMPLES".center(68) + "║")
    print("║" + " "*68 + "║")
    print("╚" + "="*68 + "╝")
    
    try:
        # Run examples
        example_1_basic_routing()
        
        example_2_multiple_agents()
        
        example_3_list_agents()
        
        example_4_agent_statistics()
        
        example_5_course_tools()
        
        example_6_full_workflow()
        
        example_7_creating_custom_query()
        
        # Final summary
        print_header("Examples Complete!")
        print("✨ You've seen:")
        print("  • Basic request routing")
        print("  • Multiple agent queries")
        print("  • Listing all agents")
        print("  • Accessing agent statistics")
        print("  • Using course tools")
        print("  • Multi-step workflows")
        print("  • Custom queries")
        print("\n📖 For more details, see README_MAF.md\n")
        
        return 0
        
    except Exception as e:
        print(f"\n❌ Error: {e}\n")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())
