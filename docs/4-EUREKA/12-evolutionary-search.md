# Module 4.3: 🧬 Evolutionary Search

---

## 🎯 Improving Rewards Through Evolution

After generating initial candidate rewards, Eureka uses evolutionary algorithms to refine and improve them. This process tests variations of successful rewards, keeps the best performers, and generates new variations from them.

---

## 🎯 Evolutionary Algorithm Basics

The process mimics biological evolution: variation, selection, and reproduction.

**Variation**: Create mutations of the current best reward by changing coefficients, structure, or components.

**Selection**: Test all variants, measure performance, rank them.

**Reproduction**: The best performers are used as the basis for the next generation.

```python
from autogen import AssistantAgent, GroupChat, GroupChatManager
import random

# Evolutionary search for optimal rewards using MAF
def run_evolutionary_reward_search(initial_reward: str, num_generations: int = 10):
    # Population manager tracks fitness
    population_manager = AssistantAgent(
        name="PopulationManager",
        llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
        system_message="You manage the population of reward functions and track fitness scores."
    )
    
    # Mutator creates variations
    mutator = AssistantAgent(
        name="Mutator",
        llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
        system_message="You create mutations of reward functions by modifying coefficients, adding terms, or restructuring."
    )
    
    # Evaluator assesses fitness
    evaluator = AssistantAgent(
        name="Evaluator",
        llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
        system_message="You evaluate reward functions by running RL training and measuring task performance."
    )
    
    # Coordinator orchestrates evolution
    coordinator = AssistantAgent(
        name="EvolutionCoordinator",
        llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
        system_message="You coordinate the evolutionary search: generate populations, evaluate, select survivors, create offspring."
    )
    
    # Multi-agent evolutionary search
    groupchat = GroupChat(
        agents=[coordinator, mutator, evaluator, population_manager],
        messages=[],
        max_round=num_generations * 3,
    )
    
    manager = GroupChatManager(groupchat=groupchat, llm_config={"model": "gpt-4"})
    
    # Start evolution - all agents' chat_messages track progress
    coordinator.initiate_chat(
        manager,
        message=f"Initial reward: {initial_reward}\n"
                f"Run {num_generations} generations of evolutionary search to improve this reward."
    )
    
    return {
        "best_reward": coordinator.chat_messages[-1]['content'] if coordinator.chat_messages else initial_reward,
        "evolution_history": coordinator.chat_messages,
        "fitness_progression": evaluator.chat_messages
    }

# Run evolutionary optimization
evolution_results = run_evolutionary_reward_search(
    initial_reward="reward = blocks_stacked * 10 - time_steps * 0.1",
    num_generations=10
)
```

---

## 🎯 Mutation Strategies

Different mutation types explore different areas of reward space:

**Coefficient Mutation**: Adjust numerical values. If the original reward has `progress * 10`, try `progress * 15` or `progress * 8`.

```python
from autogen import AssistantAgent

# Mutation strategy agent using MAF
class MutationStrategies:
    def __init__(self):
        self.coefficient_mutator = AssistantAgent(
            name="CoefficientMutator",
            llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
            system_message="You mutate reward function coefficients by modifying numerical values ±20%."
        )
        
        self.component_adjuster = AssistantAgent(
            name="ComponentAdjuster",
            llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
            system_message="You add or remove reward components like bonuses, penalties, and terms."
        )
        
        self.structure_innovator = AssistantAgent(
            name="StructureInnovator",
            llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
            system_message="You restructure reward functions by changing composition and combining terms differently."
        )
    
    def mutate_coefficients(self, reward_function: str) -> str:
        # Request coefficient mutation from specialized agent
        response = self.coefficient_mutator.send_message(
            f"Mutate this reward function's coefficients by ±20%:\n{reward_function}"
        )
        # Extract mutated version from agent's chat_messages
        return response
    
    def add_remove_component(self, reward_function: str) -> str:
        # Request component modification
        response = self.component_adjuster.send_message(
            f"Add or remove a reward component:\n{reward_function}"
        )
        return response
    
    def restructure(self, reward_function: str) -> str:
        # Request restructuring
        response = self.structure_innovator.send_message(
            f"Restructure this reward function:\n{reward_function}"
        )
        return response
```

**Component Addition/Removal**: Add new reward terms or remove existing ones.

```python
def add_remove_component(reward_fn_code):
    """Add or remove a reward component"""
    
    if random.random() < 0.5 and 'bonus' in reward_fn_code:
        # Remove a component
        lines = reward_fn_code.split('\n')
        # Remove a line with 'bonus' or other component
        mutated = '\n'.join([l for l in lines if 'bonus' not in l])
    else:
        # Add a component
        new_component = generate_new_component()
        mutated = reward_fn_code.rstrip('}') + f"\n    + {new_component}\n}}"
    
    return mutated
```

**Structural Mutation**: Change the overall structure—how components combine, what conditions they depend on.

---

## 🎯 Selection and Reproduction

The best rewards are more likely to produce offspring:

```python
class SelectionStrategy:
    def select_parents(self, population, fitness_scores, num_parents):
        """Select parents based on fitness"""
        
        # Normalize fitness to probabilities
        probabilities = fitness_scores / fitness_scores.sum()
        
        # Roulette wheel selection: fitness-based probabilities
        parent_indices = np.random.choice(
            len(population),
            size=num_parents,
            p=probabilities,
            replace=False
        )
        
        return [population[i] for i in parent_indices]
    
    def tournament_selection(self, population, fitness_scores, tournament_size=3):
        """Select via tournament: pick random subset, best wins"""
        
        indices = np.random.choice(len(population), tournament_size)
        tournament_fitness = fitness_scores[indices]
        winner_idx = indices[np.argmax(tournament_fitness)]
        
        return population[winner_idx]
```

---

## 🎯 Convergence Monitoring

Evolution can converge prematurely if the population becomes too similar. Monitoring helps:

```python
class EvolutionMonitor:
    def __init__(self):
        self.diversity_history = []
        self.fitness_history = []
    
    def monitor_generation(self, population, fitness_scores):
        """Track diversity and fitness"""
        
        # Measure diversity
        diversity = self.calculate_diversity(population)
        self.diversity_history.append(diversity)
        
        # Track fitness
        avg_fitness = fitness_scores.mean()
        best_fitness = fitness_scores.max()
        self.fitness_history.append({
            'avg': avg_fitness,
            'best': best_fitness
        })
        
        # Check for convergence
        if diversity < diversity_threshold:
            print("Population converging, adding noise...")
            return "add_diversity_mutation"
        
        if best_fitness has not improved in num_generations:
            print("Fitness plateau reached")
            return "increase_mutation_rate"
        
        return "continue"
    
    def calculate_diversity(self, population):
        """Measure how different rewards are"""
        # Compare reward functions pairwise
        distances = []
        for i in range(len(population)):
            for j in range(i+1, len(population)):
                dist = self.code_distance(population[i], population[j])
                distances.append(dist)
        
        return np.mean(distances) if distances else 0
    
    def code_distance(self, code1, code2):
        """Edit distance between two code strings"""
        # Simple: count different lines
        lines1 = code1.split('\n')
        lines2 = code2.split('\n')
        return sum(1 for a, b in zip(lines1, lines2) if a != b)
```

---

## 🎯 Adaptive Evolution

Evolution strategy can adapt based on progress:

```python
class AdaptiveEvolution:
    def __init__(self):
        self.mutation_rate = 0.1  # Start conservative
        self.generations_since_improvement = 0
    
    def adjust_strategy(self, old_best, new_best):
        """Increase exploration if stuck, focus if improving"""
        
        if new_best > old_best:
            # Improving, focus search
            self.mutation_rate *= 0.9  # Smaller mutations
            self.generations_since_improvement = 0
        else:
            # Stuck, explore more
            self.mutation_rate *= 1.1  # Larger mutations
            self.generations_since_improvement += 1
            
            if self.generations_since_improvement > 5:
                # Haven't improved in 5 generations, restart with diversity
                self.mutation_rate = 0.3
                self.generations_since_improvement = 0
```

---

## 🎯 Multi-Objective Evolution

Sometimes rewards need to optimize multiple objectives (efficiency AND safety):

```python
class ParetoDominance:
    @staticmethod
    def is_dominated(individual_a, individual_b, objectives):
        """Check if individual_a is worse than individual_b in all objectives"""
        
        worse_in_all = True
        better_in_some = False
        
        for obj in objectives:
            if individual_a[obj] > individual_b[obj]:
                worse_in_all = False
            if individual_a[obj] < individual_b[obj]:
                better_in_some = False
        
        return worse_in_all and better_in_some
    
    @staticmethod
    def find_pareto_front(population, objectives):
        """Find non-dominated solutions"""
        pareto_front = []
        
        for individual in population:
            dominated = False
            for other in population:
                if ParetoDominance.is_dominated(individual, other, objectives):
                    dominated = True
                    break
            
            if not dominated:
                pareto_front.append(individual)
        
        return pareto_front
```

---

## 🎯 Key Takeaways

✅ **Evolutionary search refines** initially generated rewards

✅ **Mutation strategies** (coefficient, component, structural) explore different aspects

✅ **Selection keeps best-performing** rewards for reproduction

✅ **Diversity monitoring** prevents premature convergence

✅ **Adaptive strategies** adjust exploration vs. exploitation over time

✅ **Multi-objective evolution** finds balanced solutions across multiple goals

✅ **Evolution can run** for many generations, finding increasingly good rewards
