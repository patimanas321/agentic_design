# Module 4.4: 🔄 Loop Control and Exit Conditions

---

## 🔄 Managing Reward Learning Loops

Eureka's main loop—generate, evaluate, evolve—needs proper control. Without good stopping criteria and resource management, it could run forever. This module covers how to manage the loop effectively.

---

## 🎯 Exit Conditions

When should Eureka stop searching for better rewards?

**Performance Plateau**: If the best reward hasn't improved in N generations, stop. The search has likely found local maxima.

```python
def check_plateau(fitness_history: list, patience: int = 5) -> bool:
    """Stop if no improvement for 'patience' generations"""
    if len(fitness_history) < patience:
        return False
    
    recent_best = max(fitness_history[-patience:])
    overall_best = max(fitness_history)
    
    return recent_best == overall_best
```

**Target Reached**: If performance exceeds a threshold, we're done. Example: "Agent can stack 5 blocks reliably, goal achieved."

```python
import asyncio
from typing import Dict, Any
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient


async def controlled_eureka_loop(
    env_description: str, 
    max_generations: int = 20, 
    target_performance: float = 0.95
) -> Dict[str, Any]:
    """Run Eureka with controlled loop and exit conditions"""
    
    # Exit condition checker
    exit_checker = Agent(
        client=OpenAIChatClient(),
        name="ExitChecker",
        instructions="Monitor optimization progress and determine when to stop.",
    )
    
    # Loop controller coordinates evolution
    loop_controller = Agent(
        client=OpenAIChatClient(),
        name="LoopController",
        instructions="Orchestrate the main Eureka loop: generate rewards, evaluate, evolve.",
    )
    
    # Fitness tracker monitors performance
    fitness_tracker = Agent(
        client=OpenAIChatClient(),
        name="FitnessTracker",
        instructions="Track fitness scores across generations and report improvements.",
    )
    
    # Run controlled loop
    prompt = f"""
    Environment: {env_description}
    Max generations: {max_generations}
    Target performance: {target_performance}
    
    Run Eureka loop until:
    1. Target performance is reached, OR
    2. Max generations reached, OR
    3. Performance plateaus for 5 generations
    
    Track progress and exit conditions.
    """
    
    loop_result = await loop_controller.run(prompt)
    fitness_report = await fitness_tracker.run("Summarize fitness progression")
    
    return {
        "loop_result": loop_result,
        "fitness_report": fitness_report,
        "completed": True
    }


async def main() -> None:
    result = await controlled_eureka_loop(
        env_description="Block stacking with 5 blocks",
        max_generations=20,
        target_performance=0.95
    )
    print(f"Loop completed: {result['completed']}")
    print(f"Result: {result['loop_result']}")


if __name__ == "__main__":
    asyncio.run(main())
```

---

## 🎯 Resource Management

Track time and computational budget:

```python
import asyncio
import time
from typing import Optional


class ResourceManager:
    """Manage time and computational budget for Eureka searches"""
    
    def __init__(self, max_duration_seconds: int = 3600, max_generations: int = 50):
        self.max_duration = max_duration_seconds
        self.max_generations = max_generations
        self.start_time = time.time()
        self.generation = 0
    
    def check_resources_available(self) -> bool:
        """Check if we have resources for another generation"""
        elapsed = time.time() - self.start_time
        
        # Check time budget
        if elapsed > self.max_duration:
            return False
        
        # Check generation budget
        if self.generation >= self.max_generations:
            return False
        
        return True
    
    def get_exit_reason(self) -> Optional[str]:
        """Get reason for stopping if resources exhausted"""
        elapsed = time.time() - self.start_time
        
        if elapsed > self.max_duration:
            return f"Time limit reached: {elapsed:.1f}s > {self.max_duration}s"
        
        if self.generation >= self.max_generations:
            return f"Generation limit reached: {self.generation} >= {self.max_generations}"
        
        return None
```

---

## 🎯 Curriculum Learning

Rather than immediately searching for perfect rewards, use a curriculum—start simple, gradually increase difficulty.

```python
import asyncio
from typing import List
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient


class CurriculumEureka:
    """Progress through tasks from simple to complex, sharing learned rewards"""
    
    def __init__(self, tasks: List[str]):
        self.tasks = tasks  # Ordered by difficulty
        self.learned_rewards: List[str] = []
        self.eureka_agent = Agent(
            client=OpenAIChatClient(),
            name="EurekaOptimizer",
            instructions="Optimize reward functions for RL tasks.",
        )
    
    async def run(self, env_description: str) -> str:
        """Progress through tasks, using learned rewards for transfer"""
        
        for task_idx, task in enumerate(self.tasks):
            if task_idx == 0:
                # First task: search from scratch
                prompt = f"Environment: {env_description}\nTask: {task}\nGenerate optimal reward function."
                reward = await self.eureka_agent.run(prompt)
            else:
                # Later tasks: start from previous reward as base
                previous_reward = self.learned_rewards[-1]
                prompt = f"""
                Environment: {env_description}
                Previous task reward: {previous_reward}
                New task: {task}
                
                Adapt the reward function for this new task.
                """
                reward = await self.eureka_agent.run(prompt)
            
            self.learned_rewards.append(reward)
            print(f"Task {task_idx + 1}/{len(self.tasks)}: Learned reward")
        
        # Final: use last reward
        return self.learned_rewards[-1]


async def main() -> None:
    tasks = [
        "Stack 2 blocks",
        "Stack 3 blocks",
        "Stack 5 blocks stably"
    ]
    
    curriculum = CurriculumEureka(tasks)
    final_reward = await curriculum.run("Block stacking environment")
    print(f"Final reward: {final_reward}")


if __name__ == "__main__":
    asyncio.run(main())
```

---

## 🎯 Warm Starting from Priors

Don't search from scratch—use known patterns as priors.

```python
import asyncio
from typing import Dict, Callable, List
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient


class PriorBasedSearch:
    """Start evolution with known reward patterns as seeds"""
    
    def __init__(self):
        self.reward_patterns = {
            'completion': "Return 100 if task complete else 0",
            'progress': "Return progress_count * 10",
            'efficiency': "Return -time_steps * 0.1",
            'exploration': "Return num_new_states * 0.5",
        }
        self.generator = Agent(
            client=OpenAIChatClient(),
            name="PatternGenerator",
            instructions="Generate reward functions combining known patterns.",
        )
    
    async def generate_initial_population(
        self, 
        env_description: str, 
        task: str,
        include_patterns: bool = True
    ) -> List[str]:
        """Start evolution with known patterns as seeds"""
        
        candidates = []
        
        if include_patterns:
            # Add known patterns as seeds
            for pattern_name, pattern_desc in self.reward_patterns.items():
                candidates.append(f"{pattern_name}: {pattern_desc}")
        
        # Generate LLM candidates
        prompt = f"""
        Environment: {env_description}
        Task: {task}
        Known patterns: {', '.join(self.reward_patterns.keys())}
        
        Generate 3 reward functions combining these patterns.
        """
        
        llm_candidates = await self.generator.run(prompt)
        candidates.append(llm_candidates)
        
        return candidates


async def main() -> None:
    search = PriorBasedSearch()
    candidates = await search.generate_initial_population(
        env_description="Block stacking",
        task="Stack 5 blocks"
    )
    print(f"Generated {len(candidates)} candidates with priors")


if __name__ == "__main__":
    asyncio.run(main())
```

---

## 🎯 Parallel Search

Run multiple independent Eureka searches in parallel, then combine results.

```python
import asyncio
from typing import List, Dict, Any
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient


class ParallelEurekaSearch:
    """Run multiple reward searches in parallel for diversity"""
    
    def __init__(self, num_parallel: int = 4):
        self.num_parallel = num_parallel
        self.searcher = Agent(
            client=OpenAIChatClient(),
            name="RewardSearcher",
            instructions="Search for optimal reward functions.",
        )
    
    async def run(self, env_description: str, task: str) -> Dict[str, Any]:
        """Run multiple searches in parallel"""
        
        # Launch multiple searches concurrently
        tasks = []
        for i in range(self.num_parallel):
            prompt = f"""
            Seed: {i}
            Environment: {env_description}
            Task: {task}
            
            Search for best reward function (independent trial {i+1}).
            """
            search_task = asyncio.create_task(self.searcher.run(prompt))
            tasks.append(search_task)
        
        # Gather all results
        results = await asyncio.gather(*tasks)
        
        # Select best (in production: compare performance)
        best_reward = results[0]  # Simplified selection
        
        return {
            "all_results": results,
            "best_reward": best_reward,
            "num_trials": self.num_parallel
        }


async def main() -> None:
    search = ParallelEurekaSearch(num_parallel=4)
    result = await search.run(
        env_description="Block stacking",
        task="Stack 5 blocks"
    )
    print(f"Best reward from {result['num_trials']} parallel searches")


if __name__ == "__main__":
    asyncio.run(main())
```

---

## 🎯 Monitoring and Logging

Track what's happening during the search:

```python
import asyncio
import time
from typing import List, Dict, Any
from dataclasses import dataclass


@dataclass
class GenerationEvent:
    """Record metrics for each generation"""
    generation: int
    best_fitness: float
    population_diversity: float
    timestamp: float


class EurekaMonitor:
    """Monitor and log Eureka optimization progress"""
    
    def __init__(self):
        self.events: List[GenerationEvent] = []
        self.start_time = time.time()
    
    def log_generation(
        self, 
        generation: int, 
        best_fitness: float, 
        diversity: float
    ) -> None:
        """Record generation metrics"""
        
        event = GenerationEvent(
            generation=generation,
            best_fitness=best_fitness,
            population_diversity=diversity,
            timestamp=time.time()
        )
        self.events.append(event)
        
        # Periodically print progress
        if generation % 5 == 0:
            elapsed = time.time() - self.start_time
            print(f"Gen {generation}: fitness={best_fitness:.3f}, "
                  f"diversity={diversity:.3f}, elapsed={elapsed:.1f}s")
    
    def get_summary(self) -> Dict[str, Any]:
        """Get overall search summary"""
        if not self.events:
            return {}
        
        return {
            "total_generations": len(self.events),
            "best_fitness": max(e.best_fitness for e in self.events),
            "avg_diversity": sum(e.population_diversity for e in self.events) / len(self.events),
            "total_time": time.time() - self.start_time
        }


async def main() -> None:
    monitor = EurekaMonitor()
    
    # Simulate logging generations
    for gen in range(10):
        monitor.log_generation(gen, fitness=0.5 + gen*0.05, diversity=0.3)
        await asyncio.sleep(0.1)
    
    print(monitor.get_summary())


if __name__ == "__main__":
    asyncio.run(main())
```

---

## 🎯 Resumable Searches

Large searches might be interrupted. Support resumption:

```python
import pickle
import os
from typing import Dict, Any, Optional


class CheckpointManager:
    """Save and resume Eureka searches"""
    
    def __init__(self, checkpoint_dir: str = "./checkpoints"):
        self.checkpoint_dir = checkpoint_dir
        os.makedirs(checkpoint_dir, exist_ok=True)
    
    def save_checkpoint(
        self, 
        generation: int,
        best_reward: str,
        fitness_history: list,
        checkpoint_name: str = "eureka"
    ) -> str:
        """Save search state for resumption"""
        
        checkpoint = {
            'generation': generation,
            'best_reward': best_reward,
            'fitness_history': fitness_history,
            'timestamp': __import__('time').time()
        }
        
        path = os.path.join(self.checkpoint_dir, f"{checkpoint_name}_{generation}.pkl")
        with open(path, 'wb') as f:
            pickle.dump(checkpoint, f)
        
        return path
    
    def load_checkpoint(self, checkpoint_path: str) -> Dict[str, Any]:
        """Load saved state to resume"""
        
        with open(checkpoint_path, 'rb') as f:
            checkpoint = pickle.load(f)
        
        return checkpoint


async def resume_eureka_search(
    checkpoint_path: str,
    max_additional_generations: int = 10
) -> str:
    """Continue previous search from checkpoint"""
    
    manager = CheckpointManager()
    checkpoint = manager.load_checkpoint(checkpoint_path)
    
    # Restore state
    start_generation = checkpoint['generation']
    best_reward_so_far = checkpoint['best_reward']
    fitness_history = checkpoint['fitness_history']
    
    # Continue loop
    for generation in range(start_generation, start_generation + max_additional_generations):
        # Generate, evaluate, evolve...
        fitness_history.append(0.75 + generation * 0.01)  # Simulated improvement
        
        # Periodically save progress
        if generation % 5 == 0:
            manager.save_checkpoint(generation, best_reward_so_far, fitness_history)
    
    return best_reward_so_far
```

---

## 🎯 Key Takeaways

✅ **Use multiple exit conditions**: plateau, target reached, resource limits, diminishing returns

✅ **Curriculum learning** progressively increases task difficulty

✅ **Warm-start** from known reward patterns speeds discovery

✅ **Parallel searches** find better diversity of solutions

✅ **Monitor and log** progress for understanding and debugging

✅ **Support checkpointing** and resumption for large searches

✅ **Diminishing returns** means stop when improvements become marginal
