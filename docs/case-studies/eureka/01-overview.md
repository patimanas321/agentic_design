# Eureka: Automating Reward Design with Coding LLMs

## What is Eureka?

An AI agent that **autonomously designs and refines reward functions** for reinforcement learning tasks using evolutionary search, without human-written examples.

**Key capability**: Takes only raw environment code + task description → generates executable reward functions automatically

## The Problem Eureka Solves

### Reward Function Bottleneck
In reinforcement learning (RL), agents learn through interaction and rewards. But:
- **Challenge**: Manual reward design is time-consuming, requires domain expertise
- **Bottleneck**: For every new task/environment, human experts must write reward code from scratch
- **Scale problem**: No pre-existing examples or templates for novel environments

### What Makes This Hard?
- Environment code is complex and diverse
- Task intent might be implicit or poorly specified
- Reward functions must guide RL training effectively
- Edge cases and exploits are common (agent finds reward "loopholes")

## How Eureka Works (High Level)

```
Environment Code + Task Description
        ↓
    Coding LLM (GPT-4)
        ↓
Zero-Shot Reward Generation
        ↓
    Test in GPU Simulator
        ↓
Collect Performance Feedback
        ↓
Reward Reflection Analysis
        ↓
Evolutionary Search: Refine & Iterate
        ↓
Human-Level Reward Functions
```

## Core Design Philosophy

**Eureka embodies four key principles:**

1. **Zero-Shot Code Generation**
   - LLM reads environment code as context
   - Generates executable reward Python without examples
   - Treats structured code as the LLM's "perception" mechanism

2. **Evolutionary Search with Multi-Sampling**
   - Generate many candidates per iteration (robustness)
   - Evaluate in parallel using GPU acceleration
   - Select best performer, mutate for next round

3. **Granular Reflection Mechanism**
   - Don't just track overall fitness score
   - Monitor individual reward components
   - Provide textual feedback on what worked/failed

4. **Self-Improving Loop**
   - In-context learning: LLM uses previous best as template
   - Mutation instructions guide targeted changes
   - Adapts to specific RL algorithm synergies

## Key Components

### 1. Coding LLM (Reasoning Core)
- Acts as agent's "brain"
- Parses environment code
- Generates executable reward function candidates
- Improves based on reflection feedback

### 2. Isaac Gym (GPU-Accelerated Simulator)
- **Tool for rapid evaluation**: Trains RL policies 1000x faster than CPU
- Enables practical evolutionary search
- Parallelizes policy training across GPU

### 3. Reward Reflection Module
- Tracks individual reward components during training
- Generates textual summaries of performance
- Feeds back into LLM for targeted edits

### 4. Evolutionary Search Loop
- Multi-sampling: 16 candidates per iteration
- Mutation: Hyperparameter changes, functional form shifts, new components
- Selection: Keep best, discard rest

## Why Multi-Agent Style Matters

Eureka exhibits agentic design patterns:
- **Specialization**: LLM for code, Isaac Gym for evaluation, reflection for analysis
- **Self-correction**: Learns from failures autonomously
- **Tool augmentation**: Leverages external tools (simulator, reflection)
- **Iterative refinement**: Improves without manual intervention

## Eureka vs. Manual Reward Design

| Aspect | Manual | Eureka |
|--------|--------|--------|
| **Expertise needed** | High (domain expert) | Low (just describe task) |
| **Time per task** | Hours/days | Minutes |
| **Scalability** | Poor (new expert for each task) | Excellent (generalizes) |
| **Adaptability** | Static (manual tweaks) | Dynamic (self-improves) |
| **Performance** | Variable (depends on expert) | Consistent (evolutionary optimization) |

## Real Example: Shadow Hand Pen Spin

**Task**: Rotate a pen to target orientation using a robotic hand

**Traditional approach**:
- Expert manually writes reward combining rotation, distance, velocity penalties
- Tests, tweaks coefficients manually
- Repeats until satisfied (days of iteration)

**Eureka approach**:
- Provide: environment code (how hand/pen physics work) + "spin pen to target orientation"
- Eureka generates initial reward automatically
- Evolves through iterations, testing each candidate
- Delivers human-competitive reward in hours

## Key Insight

**The fundamental breakthrough**: Treating raw environment code as a **direct context signal** that an LLM can understand and reason about, enabling zero-shot generation without examples or templates.

This demonstrates how agentic systems can tackle open-ended design problems by:
- Leveraging structured context (code)
- Combining multiple specialized agents (LLM + simulator + reflection)
- Building self-improvement loops (evolutionary search)
- Automating what previously required human expertise
