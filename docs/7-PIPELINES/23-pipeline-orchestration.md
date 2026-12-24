# Module 7.2: 🏗️ Pipeline Orchestration

---

## 🏗️ Complex Workflow Management

As pipelines grow beyond sequential steps, orchestration becomes critical. How do you coordinate multiple parallel branches? Handle conditional execution? Manage retries and failures?

---

## 🏗️ Pipeline Structures

**Directed Acyclic Graph (DAG)**: Represent pipeline as graph where nodes are steps and edges are dependencies.

```
            Input
              |
         Parse Data
         /    |    \
       /      |      \
   Process   Analyze  Validate
       \      |      /
         \    |    /
         Synthesize
              |
           Output
```

```python
from autogen import AssistantAgent, ConversableAgent, GroupChat, GroupChatManager
from collections import deque

# Pipeline DAG execution using MAF
class PipelineDAGExecutorMAF:
    def __init__(self):
        self.executor = AssistantAgent(
            name="DAGExecutor",
            llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
            system_message="Execute pipeline DAGs respecting dependencies. Coordinate steps and merge results."
        )
        
        self.dependency_tracker = AssistantAgent(
            name="DependencyTracker",
            llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
            system_message="Track step dependencies and determine execution order."
        )
    
    def execute(self, dag_definition: str, initial_input: str):
        # Create GroupChat for DAG execution coordination
        groupchat = GroupChat(
            agents=[self.executor, self.dependency_tracker],
            messages=[],
            max_round=10,
        )
        
        manager = GroupChatManager(groupchat=groupchat, llm_config={"model": "gpt-4"})
        
        # Start execution - agents coordinate via chat_messages
        self.executor.initiate_chat(
            manager,
            message=f"DAG:\n{dag_definition}\n\nExecute with input: {initial_input}\nRespect all dependencies."
        )
        
        return {
            "execution_history": self.executor.chat_messages,
            "results": self.executor.chat_messages[-1]['content'] if self.executor.chat_messages else None
        }

# Example
executor = PipelineDAGExecutorMAF()
result = executor.execute(
    "Step A -> Step B -> Step C, Step B parallel Step D",
    "input_data"
)
```

---

## 🚀 Conditional Execution

Execute different branches based on data:

```python
from autogen import AssistantAgent, ConversableAgent, GroupChat, GroupChatManager

# Conditional pipeline execution using MAF
class ConditionalPipelineMAF:
    def __init__(self):
        self.classifier = AssistantAgent(
            name="Classifier",
            llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
            system_message="Classify input and route to appropriate pipeline."
        )
        
        self.executor = AssistantAgent(
            name="Executor",
            llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
            system_message="Execute the selected pipeline path."
        )
    
    def execute(self, input_data: str):
        # Create GroupChat for conditional execution
        groupchat = GroupChat(
            agents=[self.classifier, self.executor],
            messages=[],
            max_round=4,
        )
        
        manager = GroupChatManager(groupchat=groupchat, llm_config={"model": "gpt-4"})
        
        # Start conditional execution - agents coordinate via chat_messages
        self.classifier.initiate_chat(
            manager,
            message=f"Input: {input_data}\n"
                   f"Classify complexity and route to: fast_pipeline (simple), thorough_pipeline (complex), or multi_path (uncertain)"
        )
        
        return {
            "classification": self.classifier.chat_messages,
            "execution": self.executor.chat_messages,
            "result": self.executor.chat_messages[-1]['content'] if self.executor.chat_messages else None
        }

# Example
conditional = ConditionalPipelineMAF()
result = conditional.execute("Simple customer query: What are your hours?")
```

---

## 🎯 Error Handling and Retries

```python
class RobustPipeline:
    def execute_step_with_retry(self, step_func, inputs, max_retries=3):
        """Execute with automatic retry"""
        
        for attempt in range(max_retries):
            try:
                return step_func(**inputs)
            
            except TemporaryError as e:
                if attempt < max_retries - 1:
                    wait_time = 2 ** attempt  # Exponential backoff
                    time.sleep(wait_time)
                else:
                    raise
            
            except PermanentError as e:
                # Can't retry this, need human intervention
                return self.escalate_to_human(step_func, inputs, error=e)
```

---

## 🎯 Caching and Memoization

Avoid recomputing identical steps:

```python
class CachedPipeline:
    def __init__(self):
        self.cache = {}
    
    def execute_step(self, step_name, step_func, inputs):
        """Execute with caching"""
        
        # Create cache key from inputs
        cache_key = hash(str(sorted(inputs.items())))
        
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        # Execute
        result = step_func(**inputs)
        
        # Cache
        self.cache[cache_key] = result
        
        return result
```

---

## 🎯 Monitoring and Metrics

Track pipeline health:

```python
class PipelineMonitor:
    def __init__(self):
        self.metrics = {}
    
    def track_step(self, step_name, duration, success):
        """Record metrics for a step"""
        
        if step_name not in self.metrics:
            self.metrics[step_name] = {
                "count": 0,
                "total_duration": 0,
                "failures": 0
            }
        
        self.metrics[step_name]["count"] += 1
        self.metrics[step_name]["total_duration"] += duration
        
        if not success:
            self.metrics[step_name]["failures"] += 1
    
    def identify_bottlenecks(self):
        """Find slow or unreliable steps"""
        
        slow_steps = []
        unreliable_steps = []
        
        for step_name, metrics in self.metrics.items():
            avg_duration = metrics["total_duration"] / metrics["count"]
            failure_rate = metrics["failures"] / metrics["count"]
            
            if avg_duration > 10:  # Slow threshold
                slow_steps.append(step_name)
            
            if failure_rate > 0.1:  # 10% failure rate
                unreliable_steps.append(step_name)
        
        return {"slow": slow_steps, "unreliable": unreliable_steps}
```

---

## 🎯 Key Takeaways

✅ **DAGs represent** complex pipelines with conditional dependencies

✅ **Topological sorting** enables correct execution order

✅ **Conditional execution** handles different input types

✅ **Retry logic** handles transient failures

✅ **Caching** avoids redundant computation

✅ **Monitoring** identifies optimization opportunities
