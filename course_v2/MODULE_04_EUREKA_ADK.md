# Module 4: Implementing Eureka with Google ADK

**Duration:** 5 Lessons + 1 Breakout Session | **Estimated Time:** 120 minutes

## Overview

This module transforms Eureka from concept to code. Using Google's Agent Development Kit (ADK), you'll implement each component of a Eureka-like system: environment setup, reward generation, evaluation, selection, and reflection. By the end, you'll understand not just how the system works conceptually, but how to build it in practice.

---

## Learning Objectives

By the end of this module, you will:

- **Understand** Google ADK's agent orchestration model
- **Implement** agents for each stage of Eureka's pipeline
- **Configure** reward learning loops with proper state management
- **Evaluate** agent performance using real metrics
- **Apply** the patterns to your own learning problems

---

## Lesson 1: Agent Design Code Structure & Output Demonstration

### Google ADK Overview

**ADK** = **Agent Development Kit** (from Google/Google Cloud)

Purpose: Framework for building agent workflows that orchestrate multiple specialized agents.

Key principles:
- Agents are modular, composable units
- State is shared and persistent across agents
- Agents communicate through structured state
- Workflows are defined as agent graphs

### SetupAgent & Beyond: The Complete Eureka Pipeline

```
┌──────────────────────────────────────────────────────────────┐
│                    EUREKA PIPELINE WITH ADK                  │
└──────────────────────────────────────────────────────────────┘

[1. SetupAgent] 
   Purpose: Initialize everything
   Outputs: Environment, config, baseline metrics
   
           ↓
        
[2. RewardDesignAgent]
   Purpose: Generate reward functions
   Input: Task description, previous results
   Output: Candidate reward functions (K variants)
   
           ↓
        
[3. CandidateEvaluatorAgent]
   Purpose: Train and evaluate each reward
   Input: Reward functions, environment
   Output: Performance scores for each reward
   
           ↓
        
[4. SelectorAgent]
   Purpose: Choose best performing reward
   Input: Performance scores
   Output: Winner + ranked list
   
           ↓
        
[5. ReflectorAgent]
   Purpose: Analyze what worked/failed
   Input: Performance data, reward code
   Output: Insights for next iteration
   
           ↓
        
[6. LoopControlAgent]
   Purpose: Decide: continue iterating or stop?
   Input: Performance trends, iteration count
   Output: Continue/Stop decision
   
           ↓ (if Continue)
        Loop back to Step 2
```

### File Structure

```
agents/
├── setup_agent.py          # Initializes environment & state
├── reward_design_agent.py  # Generates reward functions
├── evaluator_agent.py      # Trains agents with rewards
├── selector_agent.py       # Selects best reward
├── reflector_agent.py      # Analyzes & provides insights
├── loop_control.py         # Manages iteration logic
│
├── config/
│   ├── loop_config.yaml    # Number of iterations, candidates
│   ├── task_spec.yaml      # Task definition
│   └── settings.py         # Shared configuration
│
├── tools/
│   ├── env_tools.py        # Environment utilities
│   ├── training_tools.py   # RL training functions
│   └── reward_tools.py     # Reward function helpers
│
└── main/
    └── agent.py            # Entry point that orchestrates all
```

### Eureka Project Structure

A complete Eureka project looks like:

```
eureka_project/
├── agents/              # Agent implementations (above)
├── environments/
│   ├── bipedal_walk.py
│   └── manipulation.py
├── configs/
│   ├── bipedal_walk_config.yaml
│   └── manipulation_config.yaml
├── outputs/
│   ├── run_20240101_120000/
│   │   ├── iteration_001/
│   │   │   ├── reward_candidate_1.py
│   │   │   ├── reward_candidate_2.py
│   │   │   └── performance_metrics.json
│   │   ├── iteration_002/
│   │   │...
│   │   ├── leaderboard.csv
│   │   └── final_reward.py
│   └── run_20240101_140000/
│...
└── requirements.txt
```

---

## Lesson 2: SetupAgent & Environment Grounding

### SetupAgent's Role

**SetupAgent** runs once at the beginning and prepares everything downstream agents need.

```python
class SetupAgent(BaseAgent):
    """Initialize shared state for Eureka pipeline."""
    
    async def _run_async_impl(self, ctx: InvocationContext):
        """
        Setup runs once and initializes:
        1. Configuration loading
        2. Environment initialization
        3. Output directory creation
        4. Baseline metrics
        5. Shared state preparation
        """
```

### Key Responsibilities

#### 1. Load & Validate Configuration

```python
def load_configuration(config_path):
    """Load loop config and task spec."""
    with open(config_path) as f:
        loop_config = yaml.safe_load(f)
    
    # Validate required fields
    required = ['num_iterations', 'num_candidates', 'task_name']
    for field in required:
        if field not in loop_config:
            raise ValueError(f"Missing required config: {field}")
    
    return loop_config
```

#### 2. Initialize Environment

```python
def initialize_environment(task_name):
    """Create the environment and extract its source code."""
    
    # Import environment based on task
    if task_name == "bipedal_walk":
        from environments import BipedalWalker
        env = BipedalWalker()
    elif task_name == "manipulation":
        from environments import ManipulationEnv
        env = ManipulationEnv()
    else:
        raise ValueError(f"Unknown task: {task_name}")
    
    # Extract environment source for LLM grounding
    env_source = inspect.getsource(env.__class__)
    
    return env, env_source
```

**Why extract environment source?**
- LLM agents need to understand the environment
- Source code shows what state is available
- Shows what actions are possible
- Helps reward generation be more informed

#### 3. Create Output Directory

```python
def setup_run_directory(task_name):
    """Create timestamped run directory."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    run_dir = f"outputs/run_{timestamp}"
    
    os.makedirs(run_dir)
    os.makedirs(f"{run_dir}/iterations")
    os.makedirs(f"{run_dir}/rewards")
    
    return run_dir
```

#### 4. Generate Baseline Rollout

```python
def generate_baseline_rollout(env, num_episodes=5):
    """
    Run environment with random policy to establish baseline.
    
    Why:
    - Shows what untrained behavior looks like
    - Provides comparison point
    - Visualizes environment dynamics
    """
    trajectories = []
    for _ in range(num_episodes):
        obs = env.reset()
        trajectory = []
        done = False
        
        while not done:
            action = env.action_space.sample()  # Random action
            obs, reward, done, info = env.step(action)
            trajectory.append({
                'observation': obs,
                'action': action,
                'reward': reward
            })
        
        trajectories.append(trajectory)
    
    return trajectories
```

#### 5. Initialize Shared State

```python
def initialize_shared_state(ctx, env, config, run_dir):
    """Write everything to context for downstream agents."""
    
    # Persist to context (survives across agent calls)
    ctx.shared_state['environment'] = env
    ctx.shared_state['config'] = config
    ctx.shared_state['run_directory'] = run_dir
    ctx.shared_state['iteration'] = 1
    ctx.shared_state['setup_complete'] = True
    ctx.shared_state['leaderboard'] = []  # Track all results
```

### SetupAgent Code Example

```python
import asyncio
import yaml
from adk import BaseAgent, InvocationContext, Event

class SetupAgent(BaseAgent):
    """Initialize Eureka pipeline."""
    
    async def _run_async_impl(self, ctx: InvocationContext) -> AsyncGenerator[Event, None]:
        
        # Guard: Only run setup once
        if ctx.shared_state.get('_setup_done'):
            yield Event(msg="Setup already completed")
            return
        
        # Step 1: Load configuration
        config = load_configuration('configs/task_config.yaml')
        loop_cfg = load_configuration('configs/loop_config.yaml')
        
        # Step 2: Validate configuration
        self._validate_config(config)
        
        # Step 3: Initialize environment
        env, env_source = initialize_environment(config['task_name'])
        
        # Step 4: Create run directory
        run_dir = setup_run_directory(config['task_name'])
        
        # Step 5: Generate baseline
        baseline = generate_baseline_rollout(env)
        
        # Step 6: Save configuration for reference
        save_json(f"{run_dir}/config.json", config)
        save_json(f"{run_dir}/loop_config.json", loop_cfg)
        
        # Step 7: Store in shared state
        ctx.shared_state['environment'] = env
        ctx.shared_state['env_source'] = env_source
        ctx.shared_state['config'] = config
        ctx.shared_state['loop_config'] = loop_cfg
        ctx.shared_state['run_directory'] = run_dir
        ctx.shared_state['baseline_rollout'] = baseline
        ctx.shared_state['leaderboard'] = []
        ctx.shared_state['iteration'] = 1
        ctx.shared_state['_setup_done'] = True
        
        # Yield completion event
        yield Event(msg=f"Setup complete. Run directory: {run_dir}")
```

---

## Lesson 3: Reward Generation & Evaluation Loop

### RewardDesignerAgent: Generating Candidates

```python
class RewardDesignerAgent(BaseAgent):
    """Generate K candidate reward functions."""
    
    async def _run_async_impl(self, ctx: InvocationContext) -> AsyncGenerator[Event, None]:
        
        # Get context from setup
        env_source = ctx.shared_state['env_source']
        config = ctx.shared_state['config']
        leaderboard = ctx.shared_state['leaderboard']
        iteration = ctx.shared_state['iteration']
        
        # Prepare prompt for LLM
        if iteration == 1:
            # First iteration: Generate from scratch
            prompt = self._create_initial_prompt(env_source, config)
        else:
            # Later iterations: Use reflection + past results
            insights = ctx.shared_state['latest_insights']
            prompt = self._create_iterative_prompt(
                env_source, config, leaderboard, insights
            )
        
        # Call LLM to generate K candidates
        candidates = []
        for i in range(ctx.shared_state['loop_config']['num_candidates']):
            reward_code = self.llm_client.generate_reward(
                prompt=prompt,
                temperature=0.7 + i*0.1  # Vary temperature for diversity
            )
            candidates.append({
                'id': f"iter{iteration}_cand{i+1}",
                'code': reward_code,
                'iteration': iteration
            })
        
        # Store for evaluator
        ctx.shared_state['current_candidates'] = candidates
        
        yield Event(msg=f"Generated {len(candidates)} reward candidates")
```

### CandidateEvaluatorAgent: Training & Scoring

```python
class CandidateEvaluatorAgent(BaseAgent):
    """Train agent with each reward and measure performance."""
    
    async def _run_async_impl(self, ctx: InvocationContext) -> AsyncGenerator[Event, None]:
        
        candidates = ctx.shared_state['current_candidates']
        env = ctx.shared_state['environment']
        config = ctx.shared_state['config']
        
        results = []
        
        for candidate in candidates:
            # Step 1: Compile reward function
            reward_fn = self._compile_reward(candidate['code'])
            
            # Step 2: Train agent with this reward
            policy = self._train_policy(
                env=env,
                reward_fn=reward_fn,
                steps=config['training_steps'],
                seed=config['seed'] + candidate['id']
            )
            
            # Step 3: Evaluate trained policy
            performance = self._evaluate_policy(
                env=env,
                policy=policy,
                num_episodes=config['eval_episodes']
            )
            
            # Step 4: Record results
            result = {
                'candidate_id': candidate['id'],
                'reward_code': candidate['code'],
                'success_rate': performance['success_rate'],
                'avg_reward': performance['avg_reward'],
                'convergence_speed': performance['convergence_steps'],
                'robustness': performance['robustness_score'],
                'training_time': performance['time_seconds']
            }
            
            results.append(result)
            
            yield Event(msg=f"Evaluated {candidate['id']}: Success={result['success_rate']:.2%}")
        
        # Store results for selector
        ctx.shared_state['evaluation_results'] = results
        
        yield Event(msg=f"Completed evaluation of {len(candidates)} candidates")
```

### Evaluation Metrics

```python
def evaluate_policy(env, policy, num_episodes=10):
    """Measure policy performance on task."""
    
    successes = 0
    total_rewards = []
    convergence_steps = None
    
    for episode in range(num_episodes):
        obs = env.reset()
        episode_reward = 0
        done = False
        steps = 0
        
        while not done and steps < config['max_steps']:
            action = policy.predict(obs)
            obs, reward, done, info = env.step(action)
            episode_reward += reward
            steps += 1
        
        total_rewards.append(episode_reward)
        
        # Check if succeeded
        if env.check_success(obs, info):
            successes += 1
        
        # Track convergence: when does reward stop improving?
        if convergence_steps is None and episode_reward > threshold:
            convergence_steps = steps
    
    return {
        'success_rate': successes / num_episodes,
        'avg_reward': np.mean(total_rewards),
        'convergence_steps': convergence_steps,
        'robustness_score': compute_robustness(total_rewards),
        'time_seconds': time_taken
    }
```

---

## Lesson 4: Selection, Reflection & Human Feedback

### SelectorAgent: Choose the Winner

```python
class SelectorAgent(BaseAgent):
    """Select best candidate and update leaderboard."""
    
    async def _run_async_impl(self, ctx: InvocationContext) -> AsyncGenerator[Event, None]:
        
        results = ctx.shared_state['evaluation_results']
        leaderboard = ctx.shared_state['leaderboard']
        
        # Rank by success rate (primary metric)
        ranked = sorted(
            results,
            key=lambda x: x['success_rate'],
            reverse=True
        )
        
        # Winner is top ranked
        winner = ranked[0]
        
        # Add to leaderboard
        leaderboard.append({
            'iteration': ctx.shared_state['iteration'],
            'winner_id': winner['candidate_id'],
            'success_rate': winner['success_rate'],
            'timestamp': datetime.now().isoformat()
        })
        
        ctx.shared_state['leaderboard'] = leaderboard
        ctx.shared_state['best_reward'] = winner['reward_code']
        
        # Save winning reward
        save_json(
            f"{ctx.shared_state['run_directory']}/best_reward.py",
            winner['reward_code']
        )
        
        yield Event(msg=f"Winner: {winner['candidate_id']} ({winner['success_rate']:.2%})")
```

### ReflectorAgent: Learn from Results

```python
class ReflectorAgent(BaseAgent):
    """Analyze what worked and why."""
    
    async def _run_async_impl(self, ctx: InvocationContext) -> AsyncGenerator[Event, None]:
        
        results = ctx.shared_state['evaluation_results']
        winner = ctx.shared_state['best_reward']
        leaderboard = ctx.shared_state['leaderboard']
        env_source = ctx.shared_state['env_source']
        
        # Analyze winning reward
        analysis_prompt = f"""
        This reward function achieved success rate of {winner['success_rate']:.2%}:
        
        {winner['reward_code']}
        
        Environment source:
        {env_source}
        
        What design choices made this work well?
        What could be improved in the next iteration?
        """
        
        insights = self.llm_client.analyze_reward(analysis_prompt)
        
        # Track performance trend
        performance_trend = [r['success_rate'] for r in leaderboard]
        improvement_rate = compute_trend(performance_trend)
        
        # Store insights
        ctx.shared_state['latest_insights'] = insights
        ctx.shared_state['performance_trend'] = performance_trend
        
        yield Event(msg=f"Insights: {insights}")
```

### Human Feedback Loop

```python
class HumanReflectionAgent(BaseAgent):
    """Get optional human feedback on current results."""
    
    async def _run_async_impl(self, ctx: InvocationContext) -> AsyncGenerator[Event, None]:
        
        # Only ask every N iterations (not every time)
        iteration = ctx.shared_state['iteration']
        if iteration % 3 != 0:  # Ask every 3rd iteration
            yield Event(msg="Skipping human feedback (not scheduled)")
            return
        
        # Get current best performance
        best_reward = ctx.shared_state['best_reward']
        success_rate = ctx.shared_state['leaderboard'][-1]['success_rate']
        
        # Collect human feedback
        print(f"\n=== Human Feedback Request ===")
        print(f"Current best reward success rate: {success_rate:.2%}")
        print(f"Reward code:\n{best_reward}")
        print("\nProvide feedback (or press Enter to skip):")
        feedback = input("> ")
        
        if feedback.strip():
            # Store feedback
            ctx.shared_state['human_feedback'] = {
                'iteration': iteration,
                'feedback': feedback,
                'timestamp': datetime.now().isoformat()
            }
            
            yield Event(msg=f"Recorded human feedback: {feedback[:50]}...")
        else:
            yield Event(msg="No human feedback provided")
```

---

## Lesson 5: Loop Control, Exit Conditions & System Behavior

### LoopControlAgent: Continue or Stop?

```python
class ExitCheckerAgent(BaseAgent):
    """Determine if we should continue iterating or stop."""
    
    async def _run_async_impl(self, ctx: InvocationContext) -> AsyncGenerator[Event, None]:
        
        leaderboard = ctx.shared_state['leaderboard']
        loop_config = ctx.shared_state['loop_config']
        iteration = ctx.shared_state['iteration']
        
        # Stopping criteria
        
        # 1. Hard cap: Max iterations reached
        if iteration >= loop_config['max_iterations']:
            yield Event(msg=f"Reached max iterations ({loop_config['max_iterations']})")
            ctx.shared_state['should_continue'] = False
            return
        
        # 2. Convergence: Performance plateauing
        recent_improvements = compute_improvements(leaderboard[-5:])
        if recent_improvements < loop_config['min_improvement_threshold']:
            yield Event(msg="Performance plateaued, stopping early")
            ctx.shared_state['should_continue'] = False
            return
        
        # 3. Target reached: Met success goal
        current_best = leaderboard[-1]['success_rate']
        target = loop_config.get('target_success_rate', 0.95)
        if current_best >= target:
            yield Event(msg=f"Reached target success rate ({current_best:.2%})")
            ctx.shared_state['should_continue'] = False
            return
        
        # 4. Improvement still happening: Continue
        ctx.shared_state['should_continue'] = True
        ctx.shared_state['iteration'] += 1
        
        yield Event(msg=f"Continuing to iteration {ctx.shared_state['iteration']}")
```

### IncrementIterationAgent: Move Forward

```python
class IncrementIterationAgent(BaseAgent):
    """Prepare for next iteration."""
    
    async def _run_async_impl(self, ctx: InvocationContext) -> AsyncGenerator[Event, None]:
        
        iteration = ctx.shared_state['iteration']
        leaderboard = ctx.shared_state['leaderboard']
        
        # Create iteration directory
        iter_dir = f"{ctx.shared_state['run_directory']}/iteration_{iteration:03d}"
        os.makedirs(iter_dir)
        
        # Save iteration state
        save_json(f"{iter_dir}/state.json", {
            'iteration': iteration,
            'best_so_far': leaderboard[-1]['success_rate'],
            'timestamp': datetime.now().isoformat()
        })
        
        yield Event(msg=f"Prepared iteration {iteration}")
```

### Complete Loop Assembly

```python
# In agent.py - defines the full workflow

from adk import SequentialAgent

def build_eureka_loop():
    """Build the iterative Eureka learning loop."""
    
    setup_agent = SetupAgent()
    
    # The repeating loop body
    loop_body = [
        RewardDesignerAgent(),           # Generate K rewards
        CandidateEvaluatorAgent(),       # Train & evaluate each
        SelectorAgent(),                 # Pick best
        ReflectorAgent(),                # Analyze results
        HumanReflectionAgent(),          # Optional: human feedback
        ExitCheckerAgent(),              # Should we stop?
        IncrementIterationAgent(),       # Prepare for next
    ]
    
    # Wrap the loop
    learning_loop = LoopAgent(
        sub_agents=loop_body,
        max_iterations=loop_config['max_iterations']
    )
    
    # Put it all together
    workflow = SequentialAgent(
        sub_agents=[setup_agent, learning_loop]
    )
    
    return workflow
```

### Configuration Files

**loop_config.yaml:**
```yaml
# Iteration control
max_iterations: 20
target_success_rate: 0.90
min_improvement_threshold: 0.02
convergence_patience: 3  # Stop if no improvement for 3 iterations

# Reward generation
num_candidates: 5
num_reward_dimensions: 3  # Try 3-5 reward components

# Training
training_steps: 100000
eval_episodes: 10
learning_rate: 0.001

# Sampling
seed: 42
```

**task_spec.yaml:**
```yaml
task_name: bipedal_walk
description: "Train a bipedal robot to walk forward"

observations:
  - position_x
  - position_y
  - pitch_angle
  - roll_angle
  - velocity_x
  - velocity_y
  - joint_angles
  - joint_velocities

actions:
  - joint_torque_1
  - joint_torque_2
  - joint_torque_3

constraints:
  - must_stay_upright
  - cannot_fall
  - should_move_forward

success_criteria:
  - forward_distance: 10.0
  - episodes_succeeded: 0.9  # 90% success rate
```

---

## Breakout Session: Thinking Through Eureka (Mock Interview)

### Scenario

You're designing a Eureka-like system for autonomous vehicle behavior in parking scenarios. Your system should:

1. **Learn** reward functions for safe parking
2. **Optimize** performance across multiple objectives
3. **Adapt** as requirements change
4. **Explain** decisions to human safety engineers

### Design Challenge

**Question 1: Architecture**
"Walk me through how you'd architect this system. What agents would you need? How do they communicate?"

**Expected Answer Structure:**
```
SetupAgent: Initialize environment (parking lot simulator, vehicle dynamics)
├─ Output: Vehicle state space, action space, success criteria

RewardDesignerAgent: Generate reward functions
├─ Consider: Speed, safety, comfort (smooth acceleration)
├─ Trade-off: Fast parking vs. safe parking
└─ Output: Multiple reward candidates

EvaluatorAgent: Test each reward with real vehicle dynamics
├─ Measure: Parking success, collision avoidance, comfort
└─ Output: Performance scores

SelectorAgent: Choose best reward for this iteration
├─ Rank by: Safety (primary), efficiency (secondary)
└─ Output: Winner

ReflectorAgent: Understand why this worked
├─ Analyze: What about parking made this reward effective?
└─ Output: Insights for next iteration

LoopControl: Decide continue/stop
├─ Check: Performance improving? Converged?
└─ Decision: Next iteration or finished?
```

**Question 2: Reward Specification**
"What would your initial reward function look like?"

**Expected Answer:**
```python
def parking_reward(state, action):
    """
    Reward for successful, safe parking.
    """
    # Primary: Reach parking spot
    distance_to_spot = compute_distance(state['position'], target_spot)
    position_reward = -distance_to_spot
    
    # Safety: Avoid collisions
    min_distance_to_obstacle = compute_closest_obstacle(state)
    safety_reward = -max(0, collision_threshold - min_distance_to_obstacle)
    
    # Comfort: Smooth acceleration
    acceleration = compute_acceleration(action)
    comfort_reward = -abs(acceleration)
    
    # Success bonus
    if has_parked(state):
        success_bonus = 1000
    else:
        success_bonus = 0
    
    # Combine with weights
    total = (
        10 * position_reward +      # Primary objective
        100 * safety_reward +       # Safety critical
        5 * comfort_reward +        # Nice to have
        success_bonus
    )
    
    return total
```

**Question 3: Evolution & Improvement**
"If Iteration 1 achieved 65% success, what might Eureka discover in Iteration 2?"

**Expected Answer:**
```
Analyzing Iteration 1 (65% success):

Successes: 65% of episodes parked successfully
Failures: 35% of episodes collided or took too long

Failure analysis:
- 20% of failures: Vehicle overshot parking spot
- 10% of failures: Vehicle hit adjacent vehicles
- 5% of failures: Vehicle was too jerky (comfort failed)

Eureka's reflection:
"The position reward worked, but vehicle overshoots the spot.
Maybe I need to add:
- Reward for reducing velocity as distance decreases
- Penalty for abrupt steering changes
- Bonus for precise distance control"

Iteration 2 improved reward:

def improved_reward(state, action):
    # Everything from before...
    
    # NEW: Velocity control
    velocity = compute_velocity(state)
    distance_to_target = compute_distance(state, target)
    velocity_reward = -(velocity / (distance_to_target + 1))
    # Reward: Lower speed near target
    
    # NEW: Steering smoothness
    steering_change = compute_steering_delta(action)
    steering_reward = -abs(steering_change)
    
    return (
        10 * position_reward +
        100 * safety_reward +
        5 * comfort_reward +
        15 * velocity_reward +      # NEW weight
        3 * steering_reward +        # NEW weight
        success_bonus
    )

Result: Expected 78% success (improvement from 65%)
```

**Question 4: Challenges**
"What's the hardest part of this system? How would you handle it?"

**Expected Answer Candidates:**

1. **Multi-Objective Trade-off**
   - Safety vs. Speed: Can't always have both
   - Solution: Weighted sum with explicit priorities

2. **Reward Hacking**
   - Vehicle might find unexpected ways to maximize reward
   - Solution: Detailed specification + regularization + validation

3. **Sample Efficiency**
   - Training agent with new reward = expensive
   - Solution: Use realistic simulator, parallelize training

4. **Domain Shift**
   - Reward trained in one parking lot type may fail in another
   - Solution: Train on diverse scenarios, test on holdout environments

---

## Summary & Key Takeaways

| Concept | Key Idea |
|---------|----------|
| **SetupAgent** | Initializes everything: environment, config, state |
| **RewardDesignerAgent** | LLM-based reward function generation |
| **EvaluatorAgent** | Train and score reward functions |
| **SelectorAgent** | Choose best performer |
| **ReflectorAgent** | Analyze what worked and why |
| **LoopControlAgent** | Decide: continue iterating or stop? |
| **Google ADK** | Framework that orchestrates all these agents |

---

## Next Steps

You now understand the complete Eureka pipeline from theory to implementation. Next:

- **Module 5:** Design Exercise - Apply these patterns to Smart Parking
- **Module 6:** Different paradigm - LLM Pipelines (ChainBuddy)
- **Module 7-8:** Web Agents - Extend patterns to web automation

---

## Additional Resources

- **Google ADK Docs:** Official documentation and examples
- **Eureka Paper:** Original research publication
- **Environment Templates:** Pre-built environments for experimentation

