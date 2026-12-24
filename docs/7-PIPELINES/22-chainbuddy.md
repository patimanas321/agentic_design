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
from autogen import AssistantAgent, UserProxyAgent, GroupChat, GroupChatManager

# ChainBuddy requirement gathering using MAF
class ChainBuddyRequirementGathererMAF:
    def __init__(self):
        # Requirement analyst gathers needs through conversation
        self.requirement_analyst = AssistantAgent(
            name="RequirementAnalyst",
            llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
            system_message="Gather pipeline requirements through structured conversation."
        )
        
        # User provides input
        self.user = UserProxyAgent(
            name="user",
            human_input_mode="NEVER",
            code_execution_config={"work_dir": "tmp"}
        )
    
    def gather_requirements(self, initial_description: str):
        # Create conversation to understand needs
        self.user.initiate_chat(
            self.requirement_analyst,
            message=f"Initial description: {initial_description}\n"
                   f"Ask clarifying questions to understand full requirements."
        )
        
        # Return gathered requirements from chat_messages
        return self.requirement_analyst.chat_messages

# Example
gatherer = ChainBuddyRequirementGathererMAF()
result = gatherer.gather_requirements("Build a text processing pipeline")
```

**2. Pipeline Generation**: Based on requirements, generate candidate pipeline configurations.

```python
from autogen import AssistantAgent

# ChainBuddy pipeline generation using MAF
class ChainBuddyPipelineGeneratorMAF:
    def __init__(self):
        self.generator = AssistantAgent(
            name="PipelineGenerator",
            llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
            system_message="Generate multiple LLM pipeline configurations based on requirements."
        )
    
    def generate_pipelines(self, requirements: str):
        # Generate candidate pipelines via agent reasoning
        self.generator.receive_message({
            "role": "user",
            "content": f"Requirements:\n{requirements}\n\n"
                      f"Generate 5 different pipeline configurations.\n"
                      f"Consider: sequential, parallel, hierarchical, iterative approaches."
        })
        
        # Extract pipelines from chat_messages
        return self.generator.chat_messages[-1]['content'] if self.generator.chat_messages else "No pipelines"
    
    def evaluate_pipeline(self, pipeline_config: str, requirements: str):
        # Evaluate pipeline fitness for requirements
        self.generator.receive_message({
            "role": "user",
            "content": f"Pipeline:\n{pipeline_config}\n\nRequirements:\n{requirements}\n\n"
                      f"Evaluate fit and suggest improvements."
        })
        return self.generator.chat_messages[-1]['content'] if self.generator.chat_messages else "Evaluated"

# Example
generator = ChainBuddyPipelineGeneratorMAF()
pipelines = generator.generate_pipelines("Process customer text feedback -> extract sentiment -> generate response")
```
                "prompts": extract_prompts(config_text),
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
