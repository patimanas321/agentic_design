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
    analysis = await analyzer.run(f"Environment Code:\n{env_code}\n\nAnalyze this environment's state/action space.")
    
    # Second: Generate reward function based on analysis
    reward_function = await reward_designer.run(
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


if __name__ == "__main__":
    asyncio.run(main())

---

## 🧩 Reward Function Patterns

LLMs typically generate rewards following recognizable patterns:

**Completion Rewards**: "If task is complete, return +100"

**Progress Rewards**: "For each step toward goal, return +1"

**Efficiency Rewards**: "Complete task with fewer steps, get bonus"

**Safety Rewards**: "Don't collide with obstacles, avoid -10 penalty"

**Exploration Bonuses**: "Visit new states, get +exploration_bonus"

The best rewards combine multiple patterns:

```python
import asyncio
from typing import Dict, Any
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient


async def design_comprehensive_reward(env_description: str) -> Dict[str, Any]:
    """Design comprehensive multi-factor reward using MAF agents"""
    
    # Agent focused on completion rewards
    completion_specialist = Agent(
        client=OpenAIChatClient(),
        name="CompletionSpecialist",
        instructions="Design reward components that encourage task completion.",
    )
    
    # Agent focused on efficiency
    efficiency_specialist = Agent(
        client=OpenAIChatClient(),
        name="EfficiencySpecialist",
        instructions="Design efficiency rewards that minimize time/resources.",
    )
    
    # Agent focused on safety
    safety_specialist = Agent(
        client=OpenAIChatClient(),
        name="SafetySpecialist",
        instructions="Design penalties that prevent unsafe behaviors and constraint violations.",
    )
    
    # Integrator combines all factors
    integrator = Agent(
        client=OpenAIChatClient(),
        name="Integrator",
        instructions="Combine reward components into a comprehensive reward function.",
    )
    
    # Completion reward design
    completion_reward = await completion_specialist.run(
        f"Environment: {env_description}\nDesign a reward that encourages task completion."
    )
    
    # Efficiency reward design
    efficiency_reward = await efficiency_specialist.run(
        f"Environment: {env_description}\nDesign a reward that encourages efficiency."
    )
    
    # Safety penalties
    safety_penalties = await safety_specialist.run(
        f"Environment: {env_description}\nDesign penalties for unsafe behaviors."
    )
    
    # Integrate all factors
    comprehensive_reward = await integrator.run(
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
    """Generate rewards from environment code alone without examples"""
    
    def __init__(self) -> None:
        self.llm_agent = Agent(
            client=OpenAIChatClient(),
            name="RewardGenerator",
            instructions="Generate reward functions from environment descriptions alone.",
        )
    
    async def generate(self, env_code: str, task_description: str) -> Dict[str, Any]:
        """Generate reward from environment code alone"""
        
        prompt = f"""
        Here is the environment code:
        {env_code}
        
        Task: {task_description}
        
        Without any examples, generate a good reward function.
        Analyze the code to understand what's available.
        Think about what behaviors would solve the task efficiently.
        """
        
        # LLM reasons about the environment and generates reward
        result = await self.llm_agent.run(prompt)
        
        return {
            "reward_code": result,
            "task": task_description
        }


async def main() -> None:
    generator = ZeroShotRewardGenerator()
    result = await generator.generate(
        env_code="class BlockStackEnv:\n    def step(self, action): ...",
        task_description="Stack 5 blocks"
    )
    print(result["reward_code"])


if __name__ == "__main__":
    asyncio.run(main())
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
def validate_reward_function(reward_fn, test_states: list) -> dict:
    """Check if generated reward has good properties"""
    
    validation_results = {}
    
    # Test informativeness: rewards should vary
    rewards = [reward_fn(s) for s in test_states]
    variance = sum((r - sum(rewards)/len(rewards))**2 for r in rewards) / len(rewards)
    validation_results['informative'] = variance > 0.1
    
    # Test stability: similar states get similar rewards
    similar_pairs = [(test_states[i], test_states[i+1]) for i in range(len(test_states)-1)]
    reward_diffs = [abs(reward_fn(s1) - reward_fn(s2)) for s1, s2 in similar_pairs]
    max_diff = max(reward_diffs) if reward_diffs else 0
    validation_results['stable'] = max_diff < 1.0
    
    # Test feasibility: rewards are in reasonable range
    validation_results['feasible'] = all(-1000 < r < 1000 for r in rewards)
    
    return validation_results
```

---

## 🎯 Iterative Refinement

Generated rewards can be refined through interaction with RL results:

```python
import asyncio
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient


class IterativeRewardRefinement:
    """Refine generated rewards iteratively based on performance"""
    
    def __init__(self) -> None:
        self.llm_agent = Agent(
            client=OpenAIChatClient(),
            name="RewardRefiner",
            instructions="Analyze reward performance and suggest improvements.",
        )
        self.refinement_history = []
    
    async def refine(
        self, 
        initial_reward: str, 
        performance_score: float,
        failure_analysis: str,
        num_refinements: int = 3
    ) -> str:
        """Iteratively improve reward based on performance feedback"""
        
        current_reward = initial_reward
        
        for iteration in range(num_refinements):
            if performance_score > 0.9:
                # Good enough, stop
                break
            
            # Ask LLM to improve
            prompt = f"""
            Current reward function:
            {current_reward}
            
            Achieved performance: {performance_score:.2f}
            
            Issues observed:
            {failure_analysis}
            
            How could we improve the reward function to fix these issues?
            Provide an improved version.
            """
            
            improved = await self.llm_agent.run(prompt)
            self.refinement_history.append({
                'iteration': iteration,
                'old_performance': performance_score,
                'refinement': improved
            })
            
            current_reward = improved
        
        return current_reward


async def main() -> None:
    refiner = IterativeRewardRefinement()
    result = await refiner.refine(
        initial_reward="reward = blocks_stacked * 10",
        performance_score=0.65,
        failure_analysis="Agent builds unstable towers that collapse"
    )
    print(f"Refined reward: {result}")


if __name__ == "__main__":
    asyncio.run(main())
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
