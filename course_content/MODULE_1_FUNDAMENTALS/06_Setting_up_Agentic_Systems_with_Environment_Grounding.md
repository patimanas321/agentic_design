# Setting up Agentic Systems with Environment Grounding

**Source**: Setting up Agentic Systems with Environment Grounding.pdf

## 🎯 Key Concepts

1. Understand how to prepare system artifacts and generate baseline rollouts that enable reward learning
pipelines to function cohesively and reliably.
2. In this EUREKA-like pipeline, the SetupAgent is the first step in the execution flow.
3. It initializes shared state that
downstream agents depend on, including loaded configuration, an artifacts directory, and the initial environment
context.
4. In this
lesson, we’ll walk through agents/setup_agent.
5. Code walk-through
We begin by importing everything the SetupAgent needs to run.
6. agents import BaseAgent Ask
3 from google.
7. This is what allows
ADK to recognize SetupAgent as a runnable agent.
8. InvocationContext is how ADK passes execution state into the agent.
9. This object gives us access to the
shared session state that persists across agents.
10. Even when an agent doesn’t emit meaningful output, it still needs to
yield an event to satisfy the execution contract.
11. AsyncGenerator appears because ADK agents are asynchronous and stream events as they execute.
12. At this point, we’ve declared:
“This file defines an ADK agent that reads configuration and mutates shared execution state.

## 📌 Interview Prep Summary

1. Understand how to prepare system artifacts and generate baseline rollouts that enable reward learning
pipelines to function cohesively and reliably.
2. This is what allows
ADK to recognize SetupAgent as a runnable agent.
3. artifacts import init_run_dir, init_leaderboard, save_json
These imports are especially important because they show what this agent does not do itself.
4. With this in place, the rest of the agent can treat configuration loading as a solved problem.
5. name, content=None)
3 return
This guard is important for two reasons:
ADK workflows can be re-entered or resumed.
6. By loading both here, we ensure that every downstream agent reads from the same source of truth.
7. We’re enforcing a minimal contract:
If these keys are missing.
8. evaluation must contain 'episodes' and 'horizon'"
10 )
This ensures that when we reach policy evaluation later, the evaluator can run without defensive checks scattered
across the codebase.
9. The environment's source code is later provided to LLM-based agents, so reward generation is grounded in the
actual dynamics rather than guesswork.
10. Persisting run metadata
Before moving on, we save key metadata for inspection and reproducibility.
11. json")
This allows us to:
Inspect exactly which configuration produced a given run.

## 💡 Examples & Applications

1. In this EUREKA-like pipeline, the SetupAgent is the first step in the execution flow.
2. AsyncGenerator appears because ADK agents are asynchronous and stream events as they execute.
3. yaml is used to load configuration files, and logger gives us structured logging during setup.
4. artifacts import init_run_dir, init_leaderboard, save_json
These imports are especially important because they show what this agent does not do itself.
5. We define this function outside the agent class because it’s a pure helper function, and it keeps the agent’s execution
logic focused.
6. A few things to note as an implementer:
We subclass BaseAgent so ADK can schedule this class as part of the workflow.
7. name, content=None)
3 return
This guard is important for two reasons:
ADK workflows can be re-entered or resumed.
8. yaml")
As an implementer, this is where you should pause and ask:
Which parts of the system depend on configuration?
loop_cfg controls how the system runs (iterations, candidates, training steps, seed, environment).
9. Summary
In this lesson, we have implemented an agent that:
Runs once.

## 🔗 Related Topics

- Architecture and design patterns
- System implementation strategies
- Performance optimization
- Scalability considerations
- Best practices and guidelines
