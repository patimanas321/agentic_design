# Module 7.1: 🔗 ChainBuddy

---

## ⚠️ Solving the LLM Pipeline Blank Page Problem

ChainBuddy addresses a critical problem: how do you design complex LLM pipelines when you're not sure what steps are needed?

**The Problem**: Given a task like "analyze customer feedback and suggest improvements", there are many ways to build a pipeline—different models, different prompts, different orchestration. Where do you start?

**The Solution**: ChainBuddy is an AI assistant that helps design LLM pipelines. It understands pipeline components, can reason about data flow, and can generate pipeline configurations.

---

## 🏗️ How ChainBuddy Works

**1. Requirement Gathering**: ConversationalAgent collects requirements from the user.

```python
import asyncio
from typing import Dict, Any
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient

class ChainBuddyRequirementGathererMAF:
    """ChainBuddy requirement gathering using MAF."""
    
    def __init__(self) -> None:
        # Requirement analyst gathers needs through conversation
        self.requirement_analyst = Agent(
            client=OpenAIChatClient(),
            name="RequirementAnalyst",
            instructions="Gather pipeline requirements through structured conversation.",
        )
    
    async def gather_requirements(self, initial_description: str) -> str:
        """Gather pipeline requirements through conversation."""
        # First, understand the basic need
        clarification = await self.requirement_analyst.chat(
            f"Initial description: {initial_description}\n"
            "Ask clarifying questions to understand full requirements."
        )
        
        # Follow up to get more details
        details = await self.requirement_analyst.chat(
            f"Based on that clarification, what are the specific requirements?"
        )
        
        return details

async def main() -> None:
    # Example
    gatherer = ChainBuddyRequirementGathererMAF()
    result = await gatherer.gather_requirements("Build a text processing pipeline")
    print(f"Requirements: {result}")

if __name__ == "__main__":
    asyncio.run(main())
```

**2. Pipeline Generation**: Based on requirements, generate candidate pipeline configurations.

```python
import asyncio
from typing import Dict, Any, List
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient

class ChainBuddyPipelineGeneratorMAF:
    """ChainBuddy pipeline generation using MAF."""
    
    def __init__(self) -> None:
        self.generator = Agent(
            client=OpenAIChatClient(),
            name="PipelineGenerator",
            instructions="Generate multiple LLM pipeline configurations based on requirements.",
        )
    
    async def generate_pipelines(self, requirements: str) -> List[Dict[str, Any]]:
        """Generate candidate pipelines based on requirements."""
        # Generate candidate pipelines
        result = await self.generator.chat(
            f"Requirements:\n{requirements}\n\n"
            "Generate 5 different pipeline configurations.\n"
            "Consider: sequential, parallel, hierarchical, iterative approaches."
        )
        
        return {"raw_response": result}
    
    async def evaluate_pipeline(self, pipeline_config: str, requirements: str) -> str:
        """Evaluate pipeline fitness for requirements."""
        evaluation = await self.generator.chat(
            f"Pipeline:\n{pipeline_config}\n\nRequirements:\n{requirements}\n\n"
            "Evaluate fit and suggest improvements."
        )
        return evaluation

async def main() -> None:
    # Example
    generator = ChainBuddyPipelineGeneratorMAF()
    pipelines = await generator.generate_pipelines(
        "Process customer text feedback -> extract sentiment -> generate response"
    )
    print(f"Generated pipelines: {pipelines}")

if __name__ == "__main__":
    asyncio.run(main())
```
                "reasoning": extract_reasoning(config_text)
            }
            pipelines.append(pipeline)
        
        return pipelines
```

**3. Testing and Refinement**: Evaluate candidates on test data, keep best, refine.

```python
class ChainBuddyEvaluator:
    def evaluate_pipelines(self, pipelines, test_data):
        """Test each pipeline candidate"""
        
        results = []
        
        for pipeline in pipelines:
            # Execute on test data
            executor = PipelineExecutor(pipeline)
            outputs = []
            
            for test_case in test_data:
                output = executor.run(test_case)
                outputs.append(output)
            
            # Measure quality
            quality = measure_quality(outputs, expected_outputs)
            efficiency = measure_efficiency(executor.stats)
            
            results.append({
                "pipeline": pipeline,
                "quality": quality,
                "efficiency": efficiency,
                "score": quality * 0.7 + efficiency * 0.3  # Weighted score
            })
        
        # Sort by score
        return sorted(results, key=lambda x: x["score"], reverse=True)
    
    def suggest_improvements(self, evaluated_pipelines, top_n=3):
        """Suggest how to improve top pipelines"""
        
        top = evaluated_pipelines[:top_n]
        
        for result in top:
            pipeline = result["pipeline"]
            quality = result["quality"]
            
            if quality < 0.8:
                # Quality is poor, ask what's wrong
                analysis = llm.analyze(f"""
                This pipeline scored {quality}.
                What could be improved?
                - Better prompts?
                - Different models?
                - Different steps?
                - More context?
                """)
                
                improvements = generate_improvements(analysis)
                return improvements
```

---

## 🎯 Pipeline Orchestration

ChainBuddy can generate complex orchestration patterns:

```python
def example_generated_pipeline():
    """Example of pipeline ChainBuddy might generate"""
    
    return Pipeline([
        Step("parse_input", "Parse customer feedback into structured format",
             model="gpt-4", prompt="Extract: topic, sentiment, suggestion"),
        
        Step("analyze_sentiment", "Analyze emotional tone",
             model="claude", prompt="Rate sentiment -1 to 1 with reasoning"),
        
        Parallel([
            Step("extract_issues", "What problems are mentioned?",
                 model="gpt-4"),
            Step("identify_improvements", "What improvements does user suggest?",
                 model="gpt-4"),
            Step("assess_priority", "How important is this feedback?",
                 model="gpt-4")
        ]),
        
        Step("synthesize", "Combine all analyses into recommendation",
             model="claude", prompt="Given sentiment, issues, improvements, priority: provide actionable recommendation"),
        
        Step("format_output", "Format for dashboard",
             model="gpt-3.5", prompt="Format as JSON: { summary, priority, actions }")
    ])
```

---

## 🎯 Key Takeaways

✅ **ChainBuddy automates** LLM pipeline design

✅ **Interactive requirement gathering** phase

✅ **Generates multiple candidate** pipelines

✅ **Tests and ranks candidates** on actual data

✅ **Suggests improvements** for underperforming pipelines

✅ **Reduces time** from idea to working pipeline
