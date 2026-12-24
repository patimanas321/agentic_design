"""
Module 1: Fundamentals Agent - AI Agent Foundations

Expert in agent architecture, reasoning frameworks, and decision-making patterns.
"""

import os
from pathlib import Path
from typing import Dict, Any

from base_agent import SpecializedAgent, AgentConfig, create_tool


class FundamentalsAgent(SpecializedAgent):
    """
    Fundamentals Agent - Expert in AI agent foundations and design principles.
    
    Capabilities:
    - Explain agent architecture and design patterns
    - Teach ReAct framework and reasoning patterns
    - Provide code tutorials for simple agent implementations
    - Design learning progressions
    - Create interview preparation materials
    """
    
    def __init__(self):
        """Initialize the Fundamentals Agent."""
        config = AgentConfig(
            agent_id="agent-fundamentals",
            display_name="Fundamentals Expert",
            description="Expert in AI agent foundations, reasoning frameworks, and decision-making",
            prompt_file=None,  # Will load from prompt.md
        )
        
        super().__init__(config, module_number=1, module_name="FUNDAMENTALS")
        
        # Register tools specific to this agent
        self.tools = self._register_tools()
    
    def _register_tools(self) -> Dict[str, Any]:
        """Register tools available to this agent."""
        tools = {}
        
        # Tool: Explain concept
        tools["explain_concept"] = create_tool(
            name="explain_concept",
            description="Explain a fundamental AI agent concept with examples",
            callable_func=self._explain_concept,
            schema={
                "type": "object",
                "properties": {
                    "concept": {
                        "type": "string",
                        "description": "The concept to explain (e.g., ReAct, Planning, Decision Trees)",
                    },
                    "level": {
                        "type": "string",
                        "enum": ["beginner", "intermediate", "advanced"],
                        "description": "The explanation level",
                    },
                },
                "required": ["concept"],
            },
        )
        
        # Tool: Generate interview question
        tools["generate_interview_question"] = create_tool(
            name="generate_interview_question",
            description="Generate an interview question on a specific topic",
            callable_func=self._generate_interview_question,
            schema={
                "type": "object",
                "properties": {
                    "topic": {
                        "type": "string",
                        "description": "Topic for the interview question",
                    },
                    "difficulty": {
                        "type": "string",
                        "enum": ["junior", "mid-level", "senior"],
                        "description": "Difficulty level",
                    },
                },
                "required": ["topic"],
            },
        )
        
        # Tool: Design learning path
        tools["design_learning_path"] = create_tool(
            name="design_learning_path",
            description="Create a learning progression for a topic",
            callable_func=self._design_learning_path,
            schema={
                "type": "object",
                "properties": {
                    "topic": {"type": "string", "description": "Learning topic"},
                    "current_level": {
                        "type": "string",
                        "enum": ["none", "beginner", "intermediate"],
                        "description": "Current knowledge level",
                    },
                    "target_level": {
                        "type": "string",
                        "enum": ["intermediate", "advanced", "expert"],
                        "description": "Target knowledge level",
                    },
                },
                "required": ["topic"],
            },
        )
        
        # Tool: Provide code example
        tools["provide_code_example"] = create_tool(
            name="provide_code_example",
            description="Generate a code example for a concept",
            callable_func=self._provide_code_example,
            schema={
                "type": "object",
                "properties": {
                    "concept": {"type": "string", "description": "The concept to exemplify"},
                    "language": {
                        "type": "string",
                        "enum": ["python", "javascript", "pseudocode"],
                        "description": "Programming language",
                    },
                    "complexity": {
                        "type": "string",
                        "enum": ["simple", "moderate", "complex"],
                        "description": "Code complexity level",
                    },
                },
                "required": ["concept"],
            },
        )
        
        return tools
    
    def get_tools(self) -> Dict[str, Any]:
        """Return available tools."""
        return self.tools
    
    def process_request(self, request: str, context: Dict[str, Any] = None) -> str:
        """
        Process a user request about AI agent fundamentals.
        
        Args:
            request: User's question or request
            context: Optional context dictionary
            
        Returns:
            Agent's response
        """
        # Load course content
        course_content = self.load_course_content()
        
        # Build the response
        response = f"""I'm here to help you understand AI Agent Fundamentals!

Your Question: {request}

Based on the fundamentals course content, I can help you with:
- **Agent Architecture**: Design patterns and components
- **ReAct Framework**: Reasoning, Acting, and Thinking cycles
- **Decision Making**: Planning and reasoning strategies
- **Tool Integration**: Using external resources and APIs
- **Code Examples**: Implementing simple agents in Python

## My Approach
I'll explain concepts clearly, provide concrete examples, and help you build a solid understanding of agent foundations.

## Suggested Tools
I can use these tools to help you better:
- 📚 Explain core concepts at your level
- 🎯 Generate interview questions for practice
- 🛤️ Design a learning path tailored to your goals
- 💻 Provide code examples you can experiment with

What would you like to explore? Feel free to ask about any aspect of agent fundamentals, and I'll provide detailed explanations with examples.

---
*Note: I have access to the complete Module 1 course content. I can reference specific lessons and provide detailed technical explanations.*
"""
        
        return response
    
    def _explain_concept(self, concept: str, level: str = "beginner") -> str:
        """Explain a fundamental concept."""
        explanations = {
            "ReAct": {
                "beginner": """
ReAct (Reasoning + Acting) is a framework where agents:
1. **Reason** about what they need to do
2. **Act** by calling tools or taking actions
3. **Think** about the results and plan next steps

Think of it like a human solving a problem: think → do → reflect → repeat.
                """,
                "intermediate": """
ReAct (Reasoning + Acting) combines:
- **Thought**: Chain-of-thought reasoning to plan actions
- **Action**: Execute tools with specific parameters
- **Observation**: Process tool results
- **Loop**: Repeat until reaching the goal

This creates a transparent, interpretable decision-making process.
                """,
                "advanced": """
ReAct implements an interpretable agent loop with:
- In-context examples of thought/action/observation
- Language model for reasoning and grounding
- Tool definitions for grounded execution
- State tracking through multi-turn conversations
- Backtracking on failures via reasoning

Key insight: Interleaving reasoning and execution improves both accuracy and interpretability.
                """,
            },
            "Planning": {
                "beginner": """
Planning is how agents break down complex goals into steps.

Simple example:
Goal: Make a cup of coffee
1. Get a cup
2. Add coffee grounds
3. Add hot water
4. Wait
5. Drink

Agents do the same thing: break goals into steps.
                """,
                "intermediate": """
Planning methods:
- **Hierarchical**: Break goals into subgoals recursively
- **Search-based**: Find goal path using search algorithms
- **Constraint-based**: Satisfy conditions and constraints
- **Learning-based**: Use experience to improve plans

Each method has tradeoffs in complexity and optimality.
                """,
                "advanced": """
Modern planning approaches:
- **LLM-based**: Use language models for plan generation
- **Graph-based**: Build dependency graphs of subtasks
- **Reactive**: Adjust plans based on observations
- **Learned models**: Use world models for planning

Combining reasoning (planning) with acting (execution) is key to intelligent agents.
                """,
            },
        }
        
        return explanations.get(concept, {}).get(level, f"I can explain {concept} at {level} level, but let me provide a general explanation first.")
    
    def _generate_interview_question(self, topic: str, difficulty: str = "mid-level") -> str:
        """Generate an interview question."""
        questions = {
            "agent-design": {
                "junior": "What is an AI agent and how does it differ from a traditional program?",
                "mid-level": "Design a simple web scraping agent. What components would it need? How would you structure the ReAct loop?",
                "senior": "Compare ReAct and ReWOO frameworks. When would you choose one over the other? How do they handle complex reasoning chains?",
            },
            "planning": {
                "junior": "What is a plan in the context of AI agents?",
                "mid-level": "Describe how you would implement hierarchical planning for a task scheduling agent.",
                "senior": "How would you design an adaptive planning system that learns from failures and adjusts strategies?",
            },
            "tool-use": {
                "junior": "What is a tool in the context of AI agents?",
                "mid-level": "How would you design tool definitions for an agent? What metadata is essential?",
                "senior": "Design a system where agents can discover and compose tools dynamically. What challenges would you face?",
            },
        }
        
        q_dict = questions.get(topic.lower(), questions["agent-design"])
        return q_dict.get(difficulty, q_dict.get("mid-level", f"Interview question on {topic}"))
    
    def _design_learning_path(self, topic: str, current_level: str = "none", target_level: str = "advanced") -> str:
        """Design a learning progression."""
        path = f"""
## Learning Path for {topic}

**Current Level**: {current_level.capitalize()}
**Target Level**: {target_level.capitalize()}

### Phase 1: Foundations (1-2 weeks)
- Core concepts and vocabulary
- Simple examples and analogies
- Basic theory

### Phase 2: Hands-On Practice (2-3 weeks)
- Code-along tutorials
- Build small projects
- Experiment with variations

### Phase 3: Deep Dive (2-3 weeks)
- Read research papers
- Study advanced implementations
- Solve complex problems

### Phase 4: Mastery (Ongoing)
- Teach others the concepts
- Contribute to projects
- Create novel applications

### Recommended Resources
- Module 1 course content
- Interactive coding exercises
- Real-world project challenges

Would you like specific recommendations for any phase?
        """
        return path
    
    def _provide_code_example(self, concept: str, language: str = "python", complexity: str = "simple") -> str:
        """Provide a code example."""
        if language == "python" and complexity == "simple":
            if "ReAct" in concept or "react" in concept.lower():
                return """
# Simple ReAct Loop in Python

class SimpleAgent:
    def __init__(self, tools):
        self.tools = tools
    
    def run(self, goal):
        while True:
            # 1. Reason about next step
            thought = self.reason(goal)
            print(f"💭 Thought: {thought}")
            
            # 2. Decide on action
            action = self.decide_action(thought)
            print(f"🎯 Action: {action}")
            
            # 3. Execute tool
            observation = self.tools[action["tool"]](**action["params"])
            print(f"👁️ Observation: {observation}")
            
            # 4. Check if done
            if self.is_goal_reached(observation):
                return observation
    
    def reason(self, goal):
        # Use LLM to reason about next step
        return f"I need to {goal}"
    
    def decide_action(self, thought):
        return {"tool": "search", "params": {"query": thought}}
    
    def is_goal_reached(self, observation):
        return "success" in str(observation).lower()
                """
        
        return f"Here's a {complexity} {language} example for {concept}:\n\n[Code example would be generated here based on the concept]"


# Module-level factory function
def create_fundamentals_agent() -> FundamentalsAgent:
    """Create and return a Fundamentals Agent instance."""
    return FundamentalsAgent()
