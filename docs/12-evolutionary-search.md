# Module 4.3: Evolutionary Search

## Improving Rewards Through Evolution

After generating initial candidate rewards, Eureka uses evolutionary algorithms to refine and improve them. This process tests variations of successful rewards, keeps the best performers, and generates new variations from them.

## Evolutionary Algorithm Basics

The process mimics biological evolution: variation, selection, and reproduction.

**Variation**: Create mutations of the current best reward by changing coefficients, structure, or components.

**Selection**: Test all variants, measure performance, rank them.

**Reproduction**: The best performers are used as the basis for the next generation.

```python
class EvolutionaryRewardSearch:
    def __init__(self, rl_trainer, population_size=10, num_generations=20):
        self.rl_trainer = rl_trainer
        self.population_size = population_size
        self.num_generations = num_generations
        self.population = []
        self.fitness_history = []
    
    def evolve(self, initial_population, env, task):
        """Main evolution loop"""
        
        self.population = initial_population
        
        for generation in range(self.num_generations):
            # Evaluate fitness
            fitness = self.evaluate_population(env, task)
            best_idx = np.argmax(fitness)
            best_fitness = fitness[best_idx]
            
            self.fitness_history.append(best_fitness)
            
            # Selection: keep top performers
            top_indices = np.argsort(fitness)[-self.population_size//2:]
            survivors = [self.population[i] for i in top_indices]
            
            # Mutation: create variations
            offspring = []
            for parent in survivors:
                offspring.append(self.mutate(parent))
            
            # New population
            self.population = survivors + offspring
            
            print(f"Generation {generation}: Best fitness = {best_fitness}")
        
        # Return best found
        final_fitness = self.evaluate_population(env, task)
        best_idx = np.argmax(final_fitness)
        return self.population[best_idx]
    
    def evaluate_population(self, env, task):
        """Train agent with each reward and measure performance"""
        fitness_scores = []
        
        for reward_fn in self.population:
            agent = self.rl_trainer.train(env, reward_fn, episodes=1000)
            score = self.rl_trainer.evaluate(agent, env)
            fitness_scores.append(score)
        
        return np.array(fitness_scores)
    
    def mutate(self, reward_fn):
        """Create a variation of the reward"""
        mutation_type = random.choice(['coefficient', 'component', 'structure'])
        
        if mutation_type == 'coefficient':
            # Change a coefficient
            return self.mutate_coefficients(reward_fn)
        elif mutation_type == 'component':
            # Add/remove a component
            return self.add_remove_component(reward_fn)
        else:
            # Change structure
            return self.restructure(reward_fn)
```

## Mutation Strategies

Different mutation types explore different areas of reward space:

**Coefficient Mutation**: Adjust numerical values. If the original reward has `progress * 10`, try `progress * 15` or `progress * 8`.

```python
def mutate_coefficients(reward_fn_code):
    """Modify coefficients in reward function"""
    import re
    
    mutated = reward_fn_code
    
    # Find all numbers and modify some randomly
    numbers = re.findall(r'\d+', reward_fn_code)
    
    for num in numbers:
        if random.random() < 0.3:  # 30% of coefficients mutate
            factor = random.uniform(0.8, 1.2)  # 20% variation
            new_num = int(float(num) * factor)
            mutated = mutated.replace(str(num), str(new_num), 1)
    
    return mutated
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

## Selection and Reproduction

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

## Convergence Monitoring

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

## Adaptive Evolution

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

## Multi-Objective Evolution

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

## Key Takeaways

- Evolutionary search refines initially generated rewards
- Mutation strategies (coefficient, component, structural) explore different aspects
- Selection keeps best-performing rewards for reproduction
- Diversity monitoring prevents premature convergence
- Adaptive strategies adjust exploration vs. exploitation over time
- Multi-objective evolution finds balanced solutions across multiple goals
- Evolution can run for many generations, finding increasingly good rewards

## See Also

- Module 4.1: Eureka Overview - Full pipeline
- Module 4.2: Reward Generation - Initial candidate rewards
- Module 4.4: Loop Control - Managing multiple reward searches
