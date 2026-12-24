"""
Course Tools Service - Shared tools for agents.

Provides common functionality:
- Search course content
- Explain concepts
- Generate interview questions
- Build system diagrams
"""

import logging
from pathlib import Path
from typing import List, Dict, Any

logger = logging.getLogger(__name__)


class CourseTools:
    """Shared tools for agents to use."""
    
    def __init__(self, course_content_dir: Path = None):
        """Initialize course tools."""
        if course_content_dir is None:
            course_content_dir = Path(__file__).parent.parent.parent / "course_content"
        
        self.course_content_dir = Path(course_content_dir)
        self.indexed_content: Dict[str, str] = {}
        
        self._load_course_content()
    
    def _load_course_content(self):
        """Load and index course content."""
        if not self.course_content_dir.exists():
            logger.warning(f"Course content directory not found: {self.course_content_dir}")
            return
        
        # Load all markdown files
        for md_file in self.course_content_dir.rglob("*.md"):
            try:
                with open(md_file, "r") as f:
                    content = f.read()
                    self.indexed_content[str(md_file.relative_to(self.course_content_dir))] = content
                    logger.debug(f"Loaded: {md_file.name}")
            except Exception as e:
                logger.warning(f"Failed to load {md_file}: {e}")
        
        logger.info(f"✓ Loaded {len(self.indexed_content)} course files")
    
    def search_content(self, query: str, module: int = None) -> List[Dict[str, str]]:
        """
        Search course content.
        
        Args:
            query: Search query
            module: Optional module number to filter
            
        Returns:
            List of matching content sections
        """
        results = []
        query_lower = query.lower()
        
        for filepath, content in self.indexed_content.items():
            # Filter by module if specified
            if module and f"MODULE_{module}" not in filepath:
                continue
            
            # Search in content
            if query_lower in content.lower():
                # Extract relevant section
                lines = content.split("\n")
                for i, line in enumerate(lines):
                    if query_lower in line.lower():
                        # Return context around match
                        start = max(0, i - 2)
                        end = min(len(lines), i + 3)
                        context = "\n".join(lines[start:end])
                        results.append({
                            "file": filepath,
                            "line": i,
                            "content": context,
                        })
        
        return results
    
    def get_module_content(self, module_number: int) -> str:
        """
        Get all content for a module.
        
        Args:
            module_number: Module number (1-8)
            
        Returns:
            Combined content for the module
        """
        content_parts = []
        module_key = f"MODULE_{module_number}_"
        
        for filepath, content in self.indexed_content.items():
            if module_key in filepath:
                content_parts.append(content)
        
        return "\n\n".join(content_parts)
    
    def explain_concept(self, concept: str, level: str = "beginner") -> str:
        """
        Explain a concept from the course.
        
        Args:
            concept: Concept to explain
            level: Explanation level
            
        Returns:
            Explanation text
        """
        # Search for concept
        results = self.search_content(concept)
        
        if not results:
            return f"No content found for '{concept}'. Try a different search term."
        
        # Return first relevant section
        return results[0].get("content", "")
    
    def generate_interview_question(self, topic: str, difficulty: str = "mid-level") -> str:
        """
        Generate an interview question.
        
        Args:
            topic: Topic for the question
            difficulty: Question difficulty
            
        Returns:
            Interview question
        """
        return f"""
Interview Question ({difficulty.upper()})
=================================
Topic: {topic}

Consider the following:
1. What are the core principles?
2. How would you implement this?
3. What are common pitfalls?
4. How would you test it?
5. What's the real-world application?

Take 10-15 minutes to think through and prepare your answer.
"""
    
    def create_architecture_diagram(self, system_name: str) -> str:
        """
        Create an ASCII architecture diagram.
        
        Args:
            system_name: Name of the system
            
        Returns:
            ASCII diagram
        """
        return f"""
{system_name} Architecture
{'='*40}

┌─────────────────────────────────┐
│   User / Interface              │
└──────────────┬──────────────────┘
               │
        ┌──────▼──────┐
        │   Agents    │
        │  (8 Module) │
        └──────┬──────┘
               │
     ┌─────────┼─────────┐
     │         │         │
  ┌──▼──┐  ┌──▼──┐  ┌───▼──┐
  │Tools│  │LLM  │  │Memory│
  └─────┘  └─────┘  └──────┘
     │         │         │
     └─────────┼─────────┘
               │
        ┌──────▼──────┐
        │   Azure     │
        │ Resources   │
        └─────────────┘
"""
    
    def get_learning_path(self, topic: str) -> str:
        """
        Get a learning path for a topic.
        
        Args:
            topic: Topic to learn
            
        Returns:
            Learning path description
        """
        return f"""
Learning Path: {topic}
{'='*40}

Phase 1: Foundations (1-2 weeks)
- Core concepts and vocabulary
- Simple examples
- Basic theory

Phase 2: Hands-On (2-3 weeks)
- Code-along tutorials
- Build small projects
- Experiment

Phase 3: Advanced (2-3 weeks)
- Read research papers
- Study implementations
- Solve complex problems

Phase 4: Mastery (Ongoing)
- Teach others
- Contribute
- Innovate
"""


# Global course tools instance
_tools: CourseTools = None


def get_course_tools() -> CourseTools:
    """Get the global course tools instance."""
    global _tools
    if _tools is None:
        _tools = CourseTools()
    return _tools
