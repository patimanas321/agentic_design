# Module 4.4: 🔄 Loop Control and Exit Conditions

---

## 🔄 Managing Reward Learning Loops

Eureka's main loop—generate, evaluate, evolve—needs proper control. Without good stopping criteria and resource management, it could run forever. This module covers how to manage the loop effectively.

---

## 🎯 Exit Conditions

When should Eureka stop searching for better rewards?

**Performance Plateau**: If the best reward hasn't improved in N generations, stop. The search has likely found local maxima.

```python
def check_plateau(fitness_history, patience=5):
    """Stop if no improvement for 'patience' generations"""
    if len(fitness_history) < patience:
        return False
    
    recent_best = max(fitness_history[-patience:])
    overall_best = max(fitness_history)
    
    return recent_best == overall_best
```

**Target Reached**: If performance exceeds a threshold, we're done. Example: "Agent can stack 5 blocks reliably, goal achieved."

```python
from autogen import AssistantAgent, ConversableAgent, GroupChat, GroupChatManager
import time

# Loop control with exit conditions using MAF

def create_exit_condition_checker():
    # Exit condition checker agent
    exit_checker = AssistantAgent(
        name="ExitChecker",
        llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
        system_message="You monitor optimization progress and determine when to stop based on: "
                      "performance plateau, target reached, resource limits, or diminishing returns."
    )
    
    return exit_checker

def controlled_eureka_loop(env_description: str, max_generations: int = 20, target_performance: float = 0.95):
    # Exit condition checker
    exit_checker = create_exit_condition_checker()
    
    # Loop controller coordinates evolution
    loop_controller = AssistantAgent(
        name="LoopController",
        llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
        system_message="You orchestrate the main Eureka loop: generate rewards, evaluate, evolve, check exit conditions."
    )
    
    # Fitness tracker monitors performance
    fitness_tracker = AssistantAgent(
        name="FitnessTracker",
        llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
        system_message="You track fitness scores across generations and report improvements."
    )
    
    # Create coordinating group chat
    groupchat = GroupChat(
        agents=[loop_controller, exit_checker, fitness_tracker],
        messages=[],
        max_round=max_generations * 2,
    )
    
    manager = GroupChatManager(groupchat=groupchat, llm_config={"model": "gpt-4"})
    
    # Start controlled loop - chat_messages track all decisions
    start_time = time.time()
    
    loop_controller.initiate_chat(
        manager,
        message=f"Environment: {env_description}\n"
                f"Run Eureka loop for max {max_generations} generations or until target {target_performance} is reached.\n"
                f"Check exit conditions each generation and stop appropriately."
    )
    
    return {
        "loop_history": loop_controller.chat_messages,
        "fitness_history": fitness_tracker.chat_messages,
        "duration_seconds": time.time() - start_time
    }

# Example: Run controlled Eureka
results = controlled_eureka_loop(
    env_description="Block stacking with 5 blocks",
    max_generations=20,
    target_performance=0.95
)
```
                self.log(f"Exiting Eureka: {exit_reason}")
                return self.best_reward_found
            
            # Phase: Evaluate
            fitness = evaluate_rewards(candidates, env)
            self.fitness_history.append(max(fitness))
            
            best_idx = np.argmax(fitness)
            if fitness[best_idx] > self.best_fitness:
                self.best_fitness = fitness[best_idx]
                self.best_reward_found = candidates[best_idx]
            
            # Phase: Evolve
            candidates = evolve_population(candidates, fitness)
            self.generation += 1
    
    def check_exit_conditions(self):
        """Determine if loop should terminate"""
        
        # Plateau check
        if check_plateau(self.fitness_history, self.config.patience):
            return "plateau"
        
        # Target check
        if target_reached(self.best_fitness, self.config.target):
            return "target_reached"
        
        # Resource check
        resource_status = resource_check(
            self.start_time,
            self.config.max_duration,
            self.generation,
            self.config.max_generations
        )
        if resource_status:
            return resource_status
        
        # Diminishing returns
        if diminishing_returns(self.fitness_history):
            return "diminishing_returns"
        
        return None
```

---

## 🎯 Curriculum Learning

Rather than immediately searching for perfect rewards, use a curriculum—start simple, gradually increase difficulty.

```python
class CurriculumEureka:
    def __init__(self, tasks):
        self.tasks = tasks  # Ordered by difficulty
        self.learned_rewards = []
    
    def run(self, env):
        """Progress through tasks, using learned rewards for transfer"""
        
        for task_idx, task in enumerate(self.tasks):
            if task_idx == 0:
                # First task: search from scratch
                reward = run_eureka(env, task, initial_population=None)
            else:
                # Later tasks: start from previous reward
                previous_reward = self.learned_rewards[-1]
                reward = run_eureka(
                    env, task,
                    initial_population=generate_variations(previous_reward)
                )
            
            self.learned_rewards.append(reward)
        
        # Final: use last reward
        return self.learned_rewards[-1]
```

---

## 🎯 Warm Starting from Priors

Don't search from scratch—use known patterns as priors.

```python
class PriorBasedSearch:
    def __init__(self):
        self.reward_patterns = {
            'completion': lambda state: 100 if state.done else 0,
            'progress': lambda state: count_progress(state) * 10,
            'efficiency': lambda state: -state.time_steps * 0.1,
            'exploration': lambda state: num_new_states(state) * 0.5,
        }
    
    def generate_initial_population(self, env, task, include_patterns=True):
        """Start evolution with known patterns"""
        candidates = []
        
        if include_patterns:
            # Add known patterns as seeds
            for pattern_name, pattern_fn in self.reward_patterns.items():
                candidates.append(pattern_fn)
        
        # Generate LLM candidates
        llm_candidates = llm_generate_rewards(env, task)
        candidates.extend(llm_candidates)
        
        return candidates
```

---

## 🎯 Parallel Search

Run multiple independent Eureka searches in parallel, then combine results.

```python
class ParallelEurekaSearch:
    def __init__(self, num_parallel=4):
        self.num_parallel = num_parallel
    
    def run(self, env, task):
        """Run multiple searches in parallel"""
        from concurrent.futures import ProcessPoolExecutor
        
        with ProcessPoolExecutor(max_workers=self.num_parallel) as executor:
            futures = []
            
            # Launch multiple searches
            for i in range(self.num_parallel):
                future = executor.submit(
                    run_eureka_instance,
                    env, task,
                    seed=i,
                    timeout=self.config.per_instance_timeout
                )
                futures.append(future)
            
            # Collect results
            results = []
            for future in futures:
                result = future.result()
                results.append(result)
        
        # Combine: use best or ensemble
        best_reward = max(results, key=lambda r: r['performance'])
        return best_reward['reward']
```

---

## 🎯 Monitoring and Logging

Track what's happening during the search:

```python
class EurekaMonitor:
    def __init__(self, log_dir):
        self.log_dir = log_dir
        self.events = []
    
    def log_generation(self, generation, best_fitness, population_diversity):
        """Record generation metrics"""
        event = {
            'generation': generation,
            'best_fitness': best_fitness,
            'diversity': population_diversity,
            'timestamp': time.time()
        }
        self.events.append(event)
        
        # Periodically write to disk
        if generation % 10 == 0:
            self.save_checkpoint()
    
    def save_checkpoint(self):
        """Save search progress for resumption"""
        checkpoint = {
            'events': self.events,
            'generation': len(self.events),
            'best_found': self.best_reward,
            'timestamp': time.time()
        }
        
        path = os.path.join(self.log_dir, f'checkpoint_{self.generation}.pkl')
        with open(path, 'wb') as f:
            pickle.dump(checkpoint, f)
```

---

## 🎯 Resumable Searches

Large searches might be interrupted. Support resumption:

```python
def load_checkpoint(checkpoint_path):
    """Resume from saved state"""
    with open(checkpoint_path, 'rb') as f:
        checkpoint = pickle.load(f)
    
    return checkpoint

def resume_eureka_search(env, task, checkpoint_path):
    """Continue previous search"""
    checkpoint = load_checkpoint(checkpoint_path)
    
    # Restore state
    start_generation = checkpoint['generation']
    best_reward_so_far = checkpoint['best_found']
    
    # Continue loop
    for generation in range(start_generation, max_generations):
        # ... continue as before
        pass
    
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
