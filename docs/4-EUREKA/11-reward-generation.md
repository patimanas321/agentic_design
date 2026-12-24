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

```python
from autogen import AssistantAgent, UserProxyAgent

# Environment analysis and reward generation using MAF
def analyze_and_generate_rewards(env_code: str, task_description: str):
    # Agent specialized in environment analysis
    analyzer = AssistantAgent(
        name="EnvironmentAnalyzer",
        llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
        system_message="You analyze RL environments and extract state/action spaces and constraints."
    )
    
    # Agent specialized in reward function design
    reward_designer = AssistantAgent(
        name="RewardDesigner",
        llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
        system_message="You design sophisticated reward functions that guide RL agents effectively."
    )
    
    # User proxy to coordinate
    coordinator = UserProxyAgent(name="coordinator", human_input_mode="NEVER")
    
    # First: Analyze environment via chat_messages
    coordinator.initiate_chat(
        analyzer,
        message=f"Environment Code:\n{env_code}\n\nAnalyze this environment's state/action space."
    )
    
    # Extract analysis from analyzer's chat_messages
    analysis = analyzer.chat_messages[-1]['content']
    
    # Second: Generate reward function
    coordinator.initiate_chat(
        reward_designer,
        message=f"Task: {task_description}\n\nEnvironment Analysis:\n{analysis}\n\n"
                f"Generate a reward function that encourages desired behaviors."
    )
    
    # Extract reward from designer's chat_messages
    reward_function = reward_designer.chat_messages[-1]['content']
    
    return {
        "analysis": analysis,
        "reward_function": reward_function,
        "analysis_history": analyzer.chat_messages,
        "design_history": reward_designer.chat_messages
    }

# Example usage
result = analyze_and_generate_rewards(
    env_code="class BlockStackEnv: ...",
    task_description="Stack 5 blocks stably"
)
```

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
from autogen import AssistantAgent, UserProxyAgent, GroupChat, GroupChatManager

# Reward pattern exploration and multi-factor reward design using MAF

def design_comprehensive_reward(env_description: str):
    # Agent focused on completion rewards
    completion_specialist = AssistantAgent(
        name="CompletionSpecialist",
        llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
        system_message="You design reward components that encourage task completion."
    )
    
    # Agent focused on efficiency
    efficiency_specialist = AssistantAgent(
        name="EfficiencySpecialist",
        llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
        system_message="You design efficiency rewards that minimize time/resources."
    )
    
    # Agent focused on safety
    safety_specialist = AssistantAgent(
        name="SafetySpecialist",
        llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
        system_message="You design penalties that prevent unsafe behaviors and constraint violations."
    )
    
    # Integrator combines all factors
    integrator = AssistantAgent(
        name="Integrator",
        llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
        system_message="You combine reward components from specialists into a comprehensive reward function."
    )
    
    # Multi-agent reward design
    groupchat = GroupChat(
        agents=[completion_specialist, efficiency_specialist, safety_specialist, integrator],
        messages=[],
        max_round=6,
    )
    
    manager = GroupChatManager(groupchat=groupchat, llm_config={"model": "gpt-4"})
    
    # Coordinate reward design through agents' chat_messages
    integrator.initiate_chat(
        manager,
        message=f"Environment: {env_description}\n"
                f"Design a comprehensive multi-factor reward that balances completion, efficiency, and safety."
    )
    
    return {
        "comprehensive_reward": integrator.chat_messages[-1]['content'] if integrator.chat_messages else None,
        "design_history": integrator.chat_messages
    }

# Example
reward_design = design_comprehensive_reward("Block stacking environment with 5 blocks")
print(reward_design["comprehensive_reward"])
```

---

## 🎯 Zero-Shot Reward Generation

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
