# Module 4.2: Reward Generation

## LLM-Based Reward Synthesis

The core of Eureka is using an LLM to generate reward functions from environment descriptions and task goals. The LLM analyzes environment code, available actions, and observations, then proposes reward functions that capture task requirements.

## Environment Analysis

The LLM must understand what the environment offers:

**State Space**: What can the agent observe? Positions, velocities, sensor readings, images?

**Action Space**: What can the agent do? Discrete actions or continuous control?

**Dynamics**: How does the environment change? Deterministic or stochastic?

**Task Goal**: What should the agent achieve?

```python
def analyze_environment_for_reward_generation(env):
    env_analysis = {
        "state_space": extract_state_description(env),
        "action_space": extract_action_description(env),
        "task_goal": task_description,
        "environment_code": env.get_source_code(),
        "constraints": extract_constraints(env)
    }
    return env_analysis

def generate_reward_function(analysis, llm):
    prompt = f"""
    Environment State Space: {analysis['state_space']}
    Environment Actions: {analysis['action_space']}
    Task Goal: {analysis['task_goal']}
    Constraints: {analysis['constraints']}
    
    Design a reward function that will train an RL agent to achieve this goal.
    Consider:
    1. What behaviors should be encouraged?
    2. What undesired behaviors should be discouraged?
    3. What intermediate milestones might guide learning?
    4. Are there safety or efficiency constraints?
    
    Provide a Python function: def reward(state): return value
    """
    
    return llm.generate_code(prompt)
```

## Reward Function Patterns

LLMs typically generate rewards following recognizable patterns:

**Completion Rewards**: "If task is complete, return +100"

**Progress Rewards**: "For each step toward goal, return +1"

**Efficiency Rewards**: "Complete task with fewer steps, get bonus"

**Safety Rewards**: "Don't collide with obstacles, avoid -10 penalty"

**Exploration Bonuses**: "Visit new states, get +exploration_bonus"

The best rewards combine multiple patterns:

```python
# Simple pattern: just completion
def reward_completion_only(state):
    if state.task_complete:
        return 100
    return 0

# Better: progress + efficiency
def reward_progress_and_efficiency(state):
    progress = count_progress_toward_goal(state)
    efficiency = -state.time_steps / 1000  # Penalty for taking time
    return progress * 10 + efficiency

# Best: multi-factor
def reward_comprehensive(state):
    completion = 100 if state.task_complete else 0
    progress = count_progress(state) * 5
    efficiency = -(state.time_steps * 0.1)
    safety = -count_collisions(state) * 10
    exploration = num_new_states_visited(state) * 0.5
    
    return completion + progress + efficiency + safety + exploration
```

## Zero-Shot Reward Generation

Eureka can generate rewards from just the environment code without prior examples:

```python
class ZeroShotRewardGenerator:
    def __init__(self, llm):
        self.llm = llm
    
    def generate(self, env_code, task_description):
        """Generate reward from environment code alone"""
        
        prompt = f"""
        Here is the environment code:
        {env_code}
        
        Task: {task_description}
        
        Without any examples, generate a good reward function.
        Analyze the code to understand what's available.
        Think about what behaviors would solve the task efficiently.
        """
        
        # LLM reasons about the environment
        analysis = self.llm.generate(f"{prompt}\nWhat does this environment do?")
        
        # Generate reward
        reward_code = self.llm.generate(f"{prompt}\nProvide reward function code:")
        
        return reward_code
```

The LLM uses code comprehension to reason about what the agent should optimize for, even without training examples.

## Reward Function Properties

Good generated rewards have certain properties:

**Differentiability**: Smooth gradients help RL algorithms learn.

**Stability**: Similar states get similar rewards (no sudden jumps).

**Informativeness**: Provides signal throughout learning, not just at the end.

**Feasibility**: Achievable by the agent (not requiring impossible actions).

**Alignment**: Matches the actual task goal.

```python
def validate_reward_function(reward_fn, env, task):
    """Check if generated reward has good properties"""
    
    validation_results = {}
    
    # Test informativeness
    states = collect_random_states(env, 100)
    rewards = [reward_fn(s) for s in states]
    variance = compute_variance(rewards)
    validation_results['informative'] = variance > threshold
    
    # Test stability
    similar_pairs = get_similar_state_pairs(states, similarity=0.9)
    reward_diffs = [abs(reward_fn(s1) - reward_fn(s2)) 
                    for s1, s2 in similar_pairs]
    max_diff = max(reward_diffs)
    validation_results['stable'] = max_diff < stability_threshold
    
    # Test feasibility
    test_agent = SimpleAgent()
    success_rate = test_agent.solve_task(env, reward_fn, max_steps=100)
    validation_results['feasible'] = success_rate > 0.1
    
    return validation_results
```

## Iterative Refinement

Generated rewards can be refined through interaction with RL results:

```python
class IterativeRewardRefinement:
    def __init__(self, llm, rl_trainer):
        self.llm = llm
        self.rl_trainer = rl_trainer
        self.refinement_history = []
    
    def refine(self, initial_reward, env, task, num_refinements=3):
        current_reward = initial_reward
        
        for iteration in range(num_refinements):
            # Train agent with current reward
            agent = self.rl_trainer.train(env, current_reward)
            performance = self.rl_trainer.evaluate(agent, env)
            
            if performance < performance_threshold:
                # Ask LLM to improve
                prompt = f"""
                Current reward function:
                {current_reward}
                
                Achieved performance: {performance}
                
                This isn't good enough. The agent {describe_failure_mode(agent)}.
                
                How could we improve the reward function?
                Provide an improved version.
                """
                
                improved = self.llm.generate_code(prompt)
                current_reward = improved
                self.refinement_history.append({
                    'iteration': iteration,
                    'old_performance': performance,
                    'refinement': improved
                })
            else:
                # Good enough, stop
                break
        
        return current_reward
```

## Multi-Task Reward Sharing

Once Eureka finds good rewards, they often transfer to similar tasks:

**Task Family**: Multiple similar tasks (e.g., different block-stacking variations).

**Shared Reward**: One reward function works across the task family.

**Transfer Learning**: Train once with shared reward, fine-tune for each task.

This saves computation since you don't need to run Eureka separately for each variant.

## Key Takeaways

- LLMs generate rewards by analyzing environment code and task descriptions
- Generated rewards combine multiple patterns (completion, progress, efficiency, safety)
- Zero-shot generation works without examples or prior data
- Generated rewards can be validated for key properties
- Iterative refinement improves rewards based on RL training results
- Rewards often transfer across similar tasks in a task family

## See Also

- Module 4.1: Eureka Overview - Framework and architecture
- Module 4.3: Evolutionary Search - Improving generated rewards
- Module 4.4: Loop Control - Managing the full Eureka pipeline
