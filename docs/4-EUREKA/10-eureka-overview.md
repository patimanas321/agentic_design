# Module 4.1: 🚀 Eureka Overview

## 🤔 What is Eureka?

**Eureka** is a framework for **automated reward design in reinforcement learning**. Rather than manually crafting reward functions, Eureka uses language models to generate rewards based on environment code and task descriptions.

> **Key Innovation**: Instead of human experts spending weeks designing a good reward function, an LLM can analyze the environment and generate multiple candidate rewards in minutes. These are tested, evaluated, and refined to find the best rewards for the task.

---

## ⚠️ The Reward Problem

In reinforcement learning, the **reward function is crucial**—it tells the agent what to optimize for. A poorly designed reward can lead to bizarre behaviors.

**Example**: Train an agent to stack blocks.
- ❌ Naive reward: "blocks stacked = 1 point each"  
  Result: Agent stacks blocks but doesn't care if the stack is stable or wobbly.
- ✅ Better reward: "blocks stacked AND stack height maintained for 5 seconds = points"  
  Result: Agent builds stable towers.

> **Problem**: Discovering such nuanced rewards manually is tedious and error-prone. **Eureka automates this.**

---

## 🔄 How Eureka Works

Eureka follows a three-step process:

| Phase | Function |
|---|---|
| **1️⃣ Reward Generation** | LLM analyzes environment and generates candidate reward functions |
| **2️⃣ Reward Evaluation** | Train RL agent with each reward, measure performance |
| **3️⃣ Evolutionary Improvement** | Refine best rewards through mutation and selection |

---

### Phase 1: Reward Generation

```python
import asyncio
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient


async def generate_reward_candidates() -> dict:
    """LLM generates multiple reward function candidates"""
    
    reward_generator = Agent(
        client=OpenAIChatClient(),
        name="RewardGenerator",
        instructions="Generate creative reward functions for RL tasks. Focus on different aspects: simplicity, efficiency, stability, and exploration.",
    )
    
    task_description = """
    Task: Stack 5 blocks in a stable tower
    Environment: Can grab, move, and stack blocks
    State: Block positions, agent position, stack heights
    """
    
    # Generate multiple reward candidates
    prompt = f"""
    {task_description}
    
    Generate 3 different reward functions:
    1. Simple reward (count blocks stacked)
    2. Reward with stability bonus (stacked blocks + stability)
    3. Complex reward (stacked + stable + efficient)
    
    Each should be a Python function taking state as input.
    """
    
    candidates = await reward_generator.run(prompt)
    
    return {
        "candidates": candidates,
        "task": task_description
    }
```

### Phase 2: Reward Evaluation

```python
import asyncio
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient


async def evaluate_rewards(candidates: str, task: str) -> dict:
    """Evaluate reward functions by training agents"""
    
    evaluator = Agent(
        client=OpenAIChatClient(),
        name="RewardEvaluator",
        instructions="Evaluate reward functions by analyzing their training outcomes and performance metrics."
    )
    
    # Evaluate each candidate
    evaluation_prompt = f"""
    Task: {task}
    
    Reward candidates to evaluate:
    {candidates}
    
    For each reward:
    1. Analyze if it aligns with the task
    2. Predict potential issues
    3. Rate effectiveness 1-10
    4. Recommend which performs best
    """
    
    evaluation = await evaluator.run(evaluation_prompt)
    
    return {
        "evaluation": evaluation,
        "best_reward": "Selected based on evaluation analysis"
    }
```

### Phase 3: Evolutionary Improvement

```python
import asyncio
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient


async def evolve_best_reward(
    best_reward: str, 
    num_generations: int = 3
) -> dict:
    """Refine best reward through evolutionary search"""
    
    mutator = Agent(
        client=OpenAIChatClient(),
        name="RewardMutator",
        instructions="Create variations of reward functions by mutating coefficients, adding terms, or restructuring."
    )
    
    selector = Agent(
        client=OpenAIChatClient(),
        name="RewardSelector",
        instructions="Evaluate candidate reward variations and select the most promising ones."
    )
    
    # Evolve over multiple generations
    current_best = best_reward
    evolution_history = []
    
    for generation in range(num_generations):
        # Mutate best reward
        mutation_prompt = f"""
        Current best reward:
        {current_best}
        
        Generate 3 variations by:
        1. Adjusting coefficients
        2. Adding a new bonus component
        3. Restructuring the formula
        """
        
        variants = await mutator.run(mutation_prompt)
        evolution_history.append({"generation": generation, "variants": variants})
        
        # Select best variant
        selection_prompt = f"""
        Original: {current_best}
        
        Variants:
        {variants}
        
        Which variant would likely perform best? Explain why.
        """
        
        best_variant = await selector.run(selection_prompt)
        current_best = best_variant
    
    return {
        "evolved_reward": current_best,
        "evolution_history": evolution_history
    }


async def main() -> None:
    """Run complete Eureka reward discovery process"""
    
    # Phase 1: Generate candidates
    print("Phase 1: Generating reward candidates...")
    gen_result = await generate_reward_candidates()
    
    # Phase 2: Evaluate
    print("Phase 2: Evaluating rewards...")
    eval_result = await evaluate_rewards(
        gen_result["candidates"],
        gen_result["task"]
    )
    
    # Phase 3: Evolve
    print("Phase 3: Evolving best reward...")
    final_result = await evolve_best_reward(eval_result["best_reward"])
    
    print(f"\nFinal best reward:\n{final_result['evolved_reward']}")


if __name__ == "__main__":
    asyncio.run(main())
```

---

## ✅ Advantages of Automated Reward Design

| Advantage | Benefit |
|---|---|
| **🚀 Speed** | Hours instead of weeks of expert design |
| **🧠 Diversity** | LLM generates rewards humans might not think of |
| **📊 Empirical Validation** | Each reward tested against actual task performance |
| **🔄 Adaptability** | Regenerate rewards when tasks change slightly |
| **📈 Scalability** | Same approach for many different RL tasks |
