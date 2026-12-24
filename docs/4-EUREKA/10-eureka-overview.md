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

## ✅ Advantages of Automated Reward Design

| Advantage | Benefit |
|---|---|
| **🚀 Speed** | Hours instead of weeks of expert design |
| **🧠 Diversity** | LLM generates rewards humans might not think of |
| **📊 Empirical Validation** | Each reward tested against actual task performance |
| **🔄 Adaptability** | Regenerate rewards when tasks change slightly |
| **📈 Scalability** | Same approach for many different RL tasks |

---

## 🎯 When to Use Eureka

**Eureka shines when:**
- ✅ Many similar RL tasks (can share learned rewards)
- ✅ Manual reward design is proving difficult  
- ✅ Can simulate environment efficiently
- ✅ Task description is clear to an LLM

**Eureka is less useful when:**
- ❌ Reward function is obvious  
- ❌ Simulation is expensive  
- ❌ Task is domain-specific  

---

## 🎯 Key Takeaways

✅ **Eureka automates reward function discovery** using LLMs and RL training

✅ **Three-phase approach**: generation → evaluation → evolution

✅ **Much faster** than manual design while finding better rewards

✅ **Leverages LLM reasoning** to generate good initial candidates

✅ **Empirical evaluation** ensures rewards are validated

✅ **Evolutionary search** refines promising rewards

✅ **Scales to many tasks** without domain expertise```python
# Example: Eureka analyzes the environment
environment_code = """
class BlockStackEnvironment:
    def step(self, action):
        # action: grab, move, stack
        # agent can pick up blocks and place them
        
    def observe(self):
        # returns: block positions, agent position, stack heights
        
task = "Stack 5 blocks in a stable tower"
"""

# Eureka LLM might generate:
reward_candidate_1 = """
def reward(state):
    # Simple: count blocks in tower
    return count_stacked_blocks(state) * 10
"""

reward_candidate_2 = """
def reward(state):
    # Better: stacked blocks + stability bonus
    stacked = count_stacked_blocks(state)
    stability_bonus = stability_score(state) * 5
    return stacked * 10 + stability_bonus
"""

reward_candidate_3 = """
def reward(state):
    # Complex: stacked, stable, efficient
    stacked = count_stacked_blocks(state)
    stability = stability_score(state)
    efficiency = efficiency_score(state)  # height vs time
    
    if stacked < 3:
        return stacked * 10  # Early progress is valuable
    else:
        return stacked * 20 + stability * 15 + efficiency * 5
"""
```

**2. Reward Evaluation**: Each candidate reward is tested by training an RL agent with that reward and measuring how well the agent performs. Which reward leads to the best behavior?

```python
from autogen import AssistantAgent, UserProxyAgent, GroupChat, GroupChatManager
import json

# Eureka reward evaluation using MAF
# Multiple agents collaborate to generate and evaluate reward functions

def setup_eureka_reward_evaluator():
    # LLM agent generates reward function candidates
    reward_generator = AssistantAgent(
        name="RewardGenerator",
        llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
        system_message="You generate creative reward functions for RL tasks based on environment specifications."
    )
    
    # Evaluation agent tests rewards and measures performance
    evaluator = AssistantAgent(
        name="Evaluator",
        llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
        system_message="You evaluate reward functions by testing RL agents and reporting performance metrics."
    )
    
    # Analyst selects best rewards for evolution
    analyst = AssistantAgent(
        name="Analyst",
        llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
        system_message="You analyze evaluation results and identify best performing rewards for further evolution."
    )
    
    # Create multi-agent system for reward discovery
    groupchat = GroupChat(
        agents=[reward_generator, evaluator, analyst],
        messages=[],
        max_round=8,
    )
    
    manager = GroupChatManager(groupchat=groupchat, llm_config={"model": "gpt-4"})
    
    # Start Eureka process
    reward_generator.initiate_chat(
        manager,
        message="Task: Stack 5 blocks stably. Generate 3 reward functions that encourage stable stacking and balance rewards."
    )
    
    # All agents' chat_messages contain the full reward generation process
    return {
        "generation_history": reward_generator.chat_messages,
        "evaluation_history": evaluator.chat_messages,
        "best_reward": analyst.chat_messages[-1]['content'] if analyst.chat_messages else None
    }

# Example: Run Eureka reward discovery
eureka_results = setup_eureka_reward_evaluator()
```

**3. Evolutionary Improvement**: Eureka doesn't stop with the initial candidates. It uses evolutionary algorithms to refine the best rewards. Take the best-performing reward, create variations by modifying coefficients and structure, test them, and repeat.

```python
from autogen import AssistantAgent, UserProxyAgent, GroupChat, GroupChatManager

# Evolutionary reward refinement using MAF
def evolve_rewards(best_reward_candidate: str, num_generations: int = 5):
    # Evolution coordinator manages improvement process
    coordinator = AssistantAgent(
        name="EvolutionCoordinator",
        llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
        system_message="You manage evolutionary search over reward functions. Generate mutations and select improvements."
    )
    
    # Mutator creates variations of rewards
    mutator = AssistantAgent(
        name="Mutator",
        llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
        system_message="You create variations of reward functions by mutating coefficients, adding terms, or restructuring."
    )
    
    # Selector evaluates and chooses best
    selector = AssistantAgent(
        name="Selector",
        llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
        system_message="You evaluate candidate rewards and select the best performing ones."
    )
    
    # Run evolutionary search with multi-agent coordination
    groupchat = GroupChat(
        agents=[coordinator, mutator, selector],
        messages=[],
        max_round=num_generations * 2,
    )
    
    manager = GroupChatManager(groupchat=groupchat, llm_config={"model": "gpt-4"})
    
    # Start evolutionary optimization
    coordinator.initiate_chat(
        manager,
        message=f"Best reward so far: {best_reward_candidate}\n"
                f"Generate {num_generations} generations of mutations and select improvements."
    )
    
    # Extract best reward from coordinator's chat_messages
    final_reward = coordinator.chat_messages[-1]['content'] if coordinator.chat_messages else best_reward_candidate
    
    return {
        "evolved_reward": final_reward,
        "evolution_history": coordinator.chat_messages
    }

# Evolve a reward function over multiple generations
evolved = evolve_rewards("reward = blocks_stacked * height_stability_bonus")
```

## Advantages of Automated Reward Design

**Speed**: Generating and testing dozens of reward candidates takes hours instead of weeks of expert design.

**Diversity**: The LLM can generate reward functions that humans might not have thought of.

**Empirical Validation**: Each reward is tested against actual task performance, not just theory.

**Adaptability**: If a task changes slightly, regenerate rewards instead of redesigning by hand.

**Scalability**: The same approach works for many different RL tasks without task-specific expertise.

## Technical Architecture

```python
class EurekaSystem:
    def __init__(self, environment, task_description):
        self.environment = environment
        self.task = task_description
        self.llm = LanguageModel()
        self.rl_trainer = RLTrainer()
        self.reward_history = []
        self.best_reward = None
        self.best_performance = -float('inf')
    
    def run(self, num_iterations=10):
        """Main Eureka loop"""
        
        # Phase 1: Initial reward generation
        initial_rewards = self.generate_initial_rewards()
        
        # Phase 2: Evaluate and select best
        best_candidate, best_score = self.evaluate_rewards(initial_rewards)
        
        # Phase 3: Iteratively improve
        for iteration in range(num_iterations):
            # Generate variations of best reward
            candidates = self.generate_variations(best_candidate)
            
            # Evaluate
            top_candidate, top_score = self.evaluate_rewards(candidates)
            
            # Update if improved
            if top_score > best_score:
                best_candidate = top_candidate
                best_score = top_score
                self.best_reward = best_candidate
                self.best_performance = top_score
                print(f"Iteration {iteration}: Found better reward! Score: {top_score}")
            
            self.reward_history.append({
                "iteration": iteration,
                "best_score": best_score,
                "reward": best_candidate
            })
        
        return self.best_reward
    
    def generate_initial_rewards(self, num_candidates=5):
        """Use LLM to generate candidate rewards"""
        prompt = f"""
        Environment: {self.environment.code}
        Task: {self.task}
        
        Generate {num_candidates} different reward functions that could train an RL agent to solve this task.
        Focus on different aspects:
        1. Simple reward (just count success)
        2. Reward with efficiency bonus
        3. Reward with safety constraints
        4. Reward with exploration bonus
        5. Complex reward combining multiple factors
        
        Each reward should be a Python function that takes state as input.
        """
        
        response = self.llm.generate(prompt)
        return self.parse_rewards_from_response(response)
    
    def evaluate_rewards(self, reward_candidates):
        """Train RL agents with each reward and compare"""
        best_reward = None
        best_score = -float('inf')
        
        for reward in reward_candidates:
            # Train agent
            agent = self.rl_trainer.train(
                environment=self.environment,
                reward_function=reward,
                episodes=1000
            )
            
            # Evaluate performance
            score = self.rl_trainer.evaluate(agent, self.environment)
            
            self.reward_history.append({
                "reward": reward,
                "score": score
            })
            
            if score > best_score:
                best_score = score
                best_reward = reward
        
        return best_reward, best_score
    
    def generate_variations(self, base_reward):
        """Create mutations of the best reward"""
        # This could involve:
        # - Changing coefficients (10 -> 15)
        # - Adding/removing components
        # - Changing structure
        # - Combining with other successful patterns
        
        prompt = f"""
        Current best reward function:
        {base_reward}
        
        It achieves score {self.best_performance}.
        
        Generate 5 variations that might perform even better.
        Try:
        1. Increasing the main coefficient
        2. Adding a new bonus component
        3. Changing the structure slightly
        4. Combining this with another good approach
        5. Simplifying while keeping key ideas
        """
        
        response = self.llm.generate(prompt)
        return self.parse_rewards_from_response(response)
```

## When to Use Eureka

Eureka shines when:
- You have many similar RL tasks (many variations can share learned rewards)
- Manual reward design is proving difficult or insufficient
- You can simulate the environment efficiently to test rewards quickly
- The task description is clear to an LLM

Eureka is less useful when:
- The reward function is obvious (just "did you complete the task?")
- Simulation is expensive, so you can't evaluate many candidates quickly
- The task is so domain-specific that generic LLM reasoning doesn't apply

## Key Takeaways

- Eureka automates reward function discovery using LLMs and RL training
- Three-phase approach: generation → evaluation → evolution
- Much faster than manual reward design while often finding better rewards
- Leverages LLM reasoning about environment and task to generate good initial candidates
- Empirical evaluation ensures rewards are validated before use
- Evolutionary search refines promising rewards
- Scales to many different RL tasks without domain expertise
