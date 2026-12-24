# Module 4.2: 🎯 Reward Generation

---

## 🎯 LLM-Based Reward Synthesis

The core of Eureka is using an LLM to generate reward functions from environment descriptions and task goals. The LLM analyzes environment code, available actions, and observations, then proposes reward functions that capture task requirements.

---

## 🎯 Environment Analysis

The LLM must understand what the environment offers:

**State Space**: What can the agent observe? Positions, velocities, sensor readings, images?

**Action Space**: What can the agent do? Discrete actions or continuous control?

**Dynamics**: How does the environment change? Deterministic or stochastic?

**Task Goal**: What should the agent achieve?

---

```python
import asyncio
from typing import Dict, Any
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient

async def analyze_and_generate_rewards(env_code: str, task_description: str) -> Dict[str, Any]:
    """Analyze environment and generate reward function using MAF agents."""
    # Agent specialized in environment analysis
    analyzer = Agent(
        client=OpenAIChatClient(),
        name="EnvironmentAnalyzer",
        instructions="Analyze RL environments and extract state/action spaces and constraints.",
    )
    
    # Agent specialized in reward function design
    reward_designer = Agent(
        client=OpenAIChatClient(),
        name="RewardDesigner",
        instructions="Design sophisticated reward functions that guide RL agents effectively.",
    )
    
    # First: Analyze environment
    analysis = await analyzer.chat(f"Environment Code:\n{env_code}\n\nAnalyze this environment's state/action space.")
    
    # Second: Generate reward function based on analysis
    reward_function = await reward_designer.chat(
        f"Task: {task_description}\n\nEnvironment Analysis:\n{analysis}\n\n"
        "Generate a reward function that encourages desired behaviors."
    )
    
    return {
        "analysis": analysis,
        "reward_function": reward_function,
    }

async def main() -> None:
    # Example usage
    result = await analyze_and_generate_rewards(
        env_code="class BlockStackEnv:\n    def __init__(self): ...",
        task_description="Stack 5 blocks stably"
    )
    print(f"Analysis: {result['analysis']}")
    print(f"Reward function: {result['reward_function']}")

---

## 🧩 Reward Function Patterns

LLMs typically generate rewards following recognizable patterns:

**Completion Rewards**: "If task is complete, return +100"

**Progress Rewards**: "For each step toward goal, return +1"

**Efficiency Rewards**: "Complete task with fewer steps, get bonus"

**Safety Rewards**: "Don't collide with obstacles, avoid -10 penalty"

**Exploration Bonuses**: "Visit new states, get +exploration_bonus"

The best rewards combine multiple patterns:

---

```python
import asyncio
from typing import Dict, Any
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient

async def design_comprehensive_reward(env_description: str) -> Dict[str, Any]:
    """Design comprehensive multi-factor reward using MAF agents."""
    # Agent focused on completion rewards
    completion_specialist = Agent(

def design_comprehensive_reward(env_description: str):
    # Agent focused on completion rewards
    completion_specialist = Agent(
        client=OpenAIChatClient(),
        name="CompletionSpecialist",
        instructions="You design reward components that encourage task completion.",
    )
    
    # Agent focused on efficiency
    efficiency_specialist = Agent(
        client=OpenAIChatClient(),
        name="EfficiencySpecialist",
        instructions="You design efficiency rewards that minimize time/resources.",
    )
    
    # Agent focused on safety
    safety_specialist = Agent(
        client=OpenAIChatClient(),
        name="SafetySpecialist",
        instructions="You design penalties that prevent unsafe behaviors and constraint violations.",
    )
    
    # Integrator combines all factors
    integrator = Agent(
        client=OpenAIChatClient(),
        name="Integrator",
        instructions="Combine reward components from specialists into a comprehensive reward function.",
    )
    
    # Completion reward design
    completion_reward = await completion_specialist.chat(
        f"Environment: {env_description}\nDesign a reward that encourages task completion."
    )
    
    # Efficiency reward design
    efficiency_reward = await efficiency_specialist.chat(
        f"Environment: {env_description}\nDesign a reward that encourages efficiency."
    )
    
    # Safety penalties
    safety_penalties = await safety_specialist.chat(
        f"Environment: {env_description}\nDesign penalties for unsafe behaviors."
    )
    
    # Integrate all factors
    comprehensive_reward = await integrator.chat(
        f"Completion reward: {completion_reward}\n"
        f"Efficiency reward: {efficiency_reward}\n"
        f"Safety penalties: {safety_penalties}\n"
        f"Combine these into a comprehensive multi-factor reward function."
    )
    
    return {
        "completion_reward": completion_reward,
        "efficiency_reward": efficiency_reward,
        "safety_penalties": safety_penalties,
        "comprehensive_reward": comprehensive_reward
    }

async def main() -> None:
    # Example
    reward_design = await design_comprehensive_reward("Block stacking environment with 5 blocks")
    print(f"Comprehensive reward: {reward_design['comprehensive_reward']}")

if __name__ == "__main__":
    asyncio.run(main())
```

---

## 🎯 Zero-Shot Reward Generation

Eureka can generate rewards from just the environment code without prior examples:

```python
import asyncio
from typing import Dict, Any
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient

class ZeroShotRewardGenerator:
    def __init__(self) -> None:
        self.llm_agent = Agent(
            client=OpenAIChatClient(),
            name="RewardGenerator",
            instructions="Generate reward functions from environment descriptions alone.",
        )
    
    async def generate(self, env_code: str, task_description: str) -> Dict[str, Any]:
        """Generate reward from environment code alone."""
        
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

---

## 🎯 Reward Function Properties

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

---

## 🎯 Iterative Refinement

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

---

## 🎯 Multi-Task Reward Sharing

Once Eureka finds good rewards, they often transfer to similar tasks:

**Task Family**: Multiple similar tasks (e.g., different block-stacking variations).

**Shared Reward**: One reward function works across the task family.

**Transfer Learning**: Train once with shared reward, fine-tune for each task.

This saves computation since you don't need to run Eureka separately for each variant.

---

## 🎯 Key Takeaways

✅ **LLMs generate rewards** by analyzing environment code and task descriptions

✅ **Generated rewards combine multiple patterns**: completion, progress, efficiency, safety

✅ **Zero-shot generation** works without examples or prior data

✅ **Validation** checks for key reward properties

✅ **Iterative refinement** improves rewards based on RL training results

✅ **Rewards often transfer** across similar tasks in a task family
