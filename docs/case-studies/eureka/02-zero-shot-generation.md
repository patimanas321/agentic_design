# Eureka: Zero-Shot Reward Generation

## The Challenge: No Examples, Only Environment Code

**Problem**: How can an AI agent understand a novel environment and generate an effective reward function **without** pre-written examples or templates?

**Available resources**: Only the raw environment source code (Python)

**Eureka's insight**: Treat code as direct context that the LLM can reason about

## How Eureka Perceives Environments

### Input 1: Environment Code
Raw Python source code defining the simulation:

```python
class ShadowHandPenSpin(VecTask):
    def compute_observations(self):
        self.obj_pose = ...      # Object position/orientation
        self.obj_pos = ...
        self.obj_rot = ...
        self.tgt_pose = ...      # Target position/orientation
        self.fingertip_state = ...
        self.fingertip_pos = ...
```

**What this reveals**:
- State/action spaces: What agent can observe and control
- Observable variables: joint positions, object pose, target, velocities
- Physics: How environment evolves
- Success indicators: What constitutes completion

### Input 2: Task Description
Brief natural language description:
- "To make the shadow hand spin the pen to a target orientation"
- Simple, direct, intent-focused
- No complex technical specs needed

## Eureka's Zero-Shot Generation Process

### Step 1: LLM Receives Context
```
Prompt to GPT-4:
├─ Full environment code (or extracted observation portion)
├─ Task description ("spin pen to target orientation")
└─ Request: "Generate Python reward function code"
```

**Key design choice**: Extract only observation code to reduce tokens/latency while preserving critical information

### Step 2: LLM Generates Candidates
Without any few-shot examples or pre-defined templates, the LLM produces multiple independent reward function candidates:

```python
def compute_reward(obj_rot, obj_angvel, ...):
    # Angular velocity penalty
    av_norm = torch.norm(obj_angvel)
    av_penalty = torch.where(
        av_norm > 2.0,
        torch.exp(av_norm - 2.0),
        torch.zeros_like(av_norm)
    )
    
    # Rotation reward
    rot_diff = torch.abs(torch.sum(obj_rot * goal_rot, dim=1) - 1) / 2
    rotation_reward = torch.exp(-rotation_reward_temp * rot_diff)
    
    # Distance reward
    min_distance = torch.min(torch.norm(...))
    distance_reward = torch.clamp(uncapped_distance_reward, 0.0, 1.0)
    
    # Total reward
    total_reward = 0.8 * rotation_reward + 0.3 * distance_reward - 0.2 * angular_velocity_penalty
    
    return total_reward, {"rotation_reward": ..., "distance_reward": ...}
```

**Remarkable capability**: The LLM understands:
- Observable variables from code
- Task goal from natural language
- Reasonable reward structure (components, weights, penalties)
- Executable Python syntax

## Evaluating Initial Zero-Shot Attempts

### How Good Are First Attempts?

**Surprisingly effective** - Eureka's initial rewards often work, producing functional RL policies

However, **functional ≠ optimal**

### Common Limitations

**1. Partial Emphasis**
- Over-focuses on one aspect
- Example: Maximizes rotation but ignores smoothness
- Result: Policy learns jerky, unnatural motion

**2. Logical Inconsistencies**
- Reward might be zero constantly
- Contradictory signal (penalize what you reward)
- Result: Policy doesn't learn or learns wrong behavior

**3. Corner-Case Exploits**
- Agent finds reward "loopholes"
- Example: Spinning endlessly in place for high score
- Example: Flinging object to quickly rack up points
- Result: Technically high reward, but wrong behavior

**4. Poor Scaling**
- Hyperparameters not well-tuned
- Reward components unbalanced
- Incompatible with RL algorithm dynamics

### Why This Happens

LLMs have **output uncertainty and hallucination** even for code:
- Reasonable guess != correct implementation
- Task intent is implicit, not explicit
- No ground truth to verify against until trained

## Structural Design Insight: Explicit Component Exposure

**Key design choice**: Require reward functions to return a **dictionary of components**

```python
return total_reward, {
    "rotation_reward": rotation_reward,
    "distance_reward": distance_reward,
    "angular_velocity_penalty": angular_velocity_penalty
}
```

**Why?**
- Enables granular monitoring during training
- Allows reflection mechanism to analyze individual components
- Facilitates targeted, precise edits in evolutionary search
- Moves beyond black-box fitness scores

## From Zero-Shot to Optimal

The initial zero-shot reward is a **starting point**, not a finish line.

**What happens next**: Eureka uses evolutionary search + reflection to:
- Identify which components underperform
- Mutate hyperparameters intelligently
- Adjust functional forms based on feedback
- Discover new reward structures

## Key Takeaway

**Zero-shot code generation** unlocks automation at scale:
- No need for pre-written templates
- No collection of human examples
- Code as context is universally available
- LLM's reasoning can bridge code → reward

**But**: Automation requires self-improvement mechanisms (evolutionary search + reflection) to move from "functional" to "optimal."

This is why Eureka combines multiple specialized components: the LLM generates, but the system improves.
