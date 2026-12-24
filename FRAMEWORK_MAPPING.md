# ADK to MAF Migration: Visual Architecture Mapping

## High-Level Flow Comparison

### Google ADK Architecture (Original Document)
```
┌─────────────────────────────────────────────────────────────┐
│                     ADK Workflow                             │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────────┐                                           │
│  │  SetupAgent  │  (runs once)                              │
│  │              │                                            │
│  │ • Load config                                            │
│  │ • Init environment                                       │
│  │ • Create artifacts dir                                  │
│  │ • Generate baseline rollout                             │
│  └──────────────┘                                           │
│         │                                                   │
│         ↓                                                   │
│  ┌────────────────────────────────────────────────────┐    │
│  │            RewardLoopAgent (Iterated)              │    │
│  ├────────────────────────────────────────────────────┤    │
│  │                                                    │    │
│  │  Iteration i (runs max_iterations times)         │    │
│  │  ───────────────────────────────────────────      │    │
│  │                                                    │    │
│  │  ┌─────────────────────────────────────────┐     │    │
│  │  │ RewardDesignerOpenAIAgent               │     │    │
│  │  │ → Generates K candidate reward functions│     │    │
│  │  └─────────────────────────────────────────┘     │    │
│  │          │                                        │    │
│  │          ↓                                        │    │
│  │  ┌─────────────────────────────────────────┐     │    │
│  │  │ CandidateEvaluatorAgent                 │     │    │
│  │  │ → Trains PPO policy for each candidate  │     │    │
│  │  │ → Evaluates and scores                  │     │    │
│  │  └─────────────────────────────────────────┘     │    │
│  │          │                                        │    │
│  │          ↓                                        │    │
│  │  ┌─────────────────────────────────────────┐     │    │
│  │  │ SelectorAgent                           │     │    │
│  │  │ → Picks best candidate                  │     │    │
│  │  │ → Updates leaderboard                   │     │    │
│  │  └─────────────────────────────────────────┘     │    │
│  │          │                                        │    │
│  │          ↓                                        │    │
│  │  ┌─────────────────────────────────────────┐     │    │
│  │  │ RewardReflectorOpenAIAgent              │     │    │
│  │  │ → Analyzes results                      │     │    │
│  │  │ → Writes reflection on improvements    │     │    │
│  │  └─────────────────────────────────────────┘     │    │
│  │          │                                        │    │
│  │          ↓                                        │    │
│  │  ┌─────────────────────────────────────────┐     │    │
│  │  │ ExitCheckerAgent                        │     │    │
│  │  │ → Checks termination conditions         │     │    │
│  │  │ → Signals loop exit if met              │     │    │
│  │  └─────────────────────────────────────────┘     │    │
│  │          │                                        │    │
│  │          ↓                                        │    │
│  │  ┌─────────────────────────────────────────┐     │    │
│  │  │ IncrementIterationAgent                 │     │    │
│  │  │ → Updates iteration counter             │     │    │
│  │  └─────────────────────────────────────────┘     │    │
│  │          │                                        │    │
│  │          └──→ [Check exit flag]                  │    │
│  │                │                                 │    │
│  │                ├─→ [Exit] → Done                 │    │
│  │                └─→ [Continue] → Next iteration   │    │
│  │                                                    │    │
│  └────────────────────────────────────────────────────┘    │
│                                                              │
└─────────────────────────────────────────────────────────────┘

Shared State (InvocationContext):
├── Configuration
├── Environment
├── Run Metadata
├── Artifacts Directory
├── Leaderboard
└── Iteration Counter
```

---

## Proposed MAF Architecture

### Option A: Sequential Workflow with Loop Executor

```
┌─────────────────────────────────────────────────────────────┐
│                   MAF Workflow                               │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────────────────┐                                  │
│  │   SetupExecutor      │  (Executor<None, WorkflowState>) │
│  │                      │                                  │
│  │ • Load config        │                                  │
│  │ • Init environment   │                                  │
│  │ • Create artifacts   │                                  │
│  │ • Generate baseline  │                                  │
│  └──────────────────────┘                                  │
│           │                                                │
│           ↓                                                │
│  ┌──────────────────────────────────────────────────────┐  │
│  │      RewardLoopExecutor (Executor<..., ..>)         │  │
│  │  Internally manages iterations                       │  │
│  ├──────────────────────────────────────────────────────┤  │
│  │                                                      │  │
│  │  For i in range(max_iterations):                   │  │
│  │  ┌────────────────────────────────────────────┐    │  │
│  │  │  RewardDesignAgent                         │    │  │
│  │  │  → Calls OpenAI LLM                        │    │  │
│  │  │  → Generates K candidates                 │    │  │
│  │  └────────────────────────────────────────────┘    │  │
│  │           │                                         │  │
│  │           ↓                                         │  │
│  │  ┌────────────────────────────────────────────┐    │  │
│  │  │  EvaluatorExecutor                         │    │  │
│  │  │  → Trains policies with candidates        │    │  │
│  │  │  → Scores them                            │    │  │
│  │  └────────────────────────────────────────────┘    │  │
│  │           │                                         │  │
│  │           ↓                                         │  │
│  │  ┌────────────────────────────────────────────┐    │  │
│  │  │  SelectorExecutor                          │    │  │
│  │  │  → Selects best                            │    │  │
│  │  │  → Updates leaderboard                     │    │  │
│  │  └────────────────────────────────────────────┘    │  │
│  │           │                                         │  │
│  │           ↓                                         │  │
│  │  ┌────────────────────────────────────────────┐    │  │
│  │  │  ReflectorAgent                            │    │  │
│  │  │  → Analyzes via LLM                        │    │  │
│  │  │  → Generates insights                      │    │  │
│  │  └────────────────────────────────────────────┘    │  │
│  │           │                                         │  │
│  │           ↓                                         │  │
│  │  ┌────────────────────────────────────────────┐    │  │
│  │  │  Check Exit Conditions                     │    │  │
│  │  │  → Score threshold met?                    │    │  │
│  │  │  → Convergence detected?                   │    │  │
│  │  │  → Max iterations reached?                 │    │  │
│  │  │                                            │    │  │
│  │  │  If YES → Break                            │    │  │
│  │  │  If NO → Continue to next iteration       │    │  │
│  │  └────────────────────────────────────────────┘    │  │
│  │                                                      │  │
│  │  Return: Final LeaderboardState                     │  │
│  └──────────────────────────────────────────────────────┘  │
│           │                                                │
│           ↓                                                │
│  ┌──────────────────────┐                                  │
│  │  OutputExecutor      │                                  │
│  │  → Summarize results │                                  │
│  │  → Generate report   │                                  │
│  └──────────────────────┘                                  │
│           │                                                │
│           ↓                                                │
│       [Final Artifacts]                                    │
│       ├── Leaderboard CSV                                  │
│       ├── Winning reward code                              │
│       ├── Rollouts HTML                                    │
│       ├── Run metadata JSON                                │
│       └── Logs                                             │
│                                                              │
└─────────────────────────────────────────────────────────────┘

Shared State (WorkflowContext):
├── Current iteration number
├── Configuration
├── Environment reference
├── Active leaderboard
├── Artifacts metadata
└── Current iteration results
```

---

## Component Mapping Table

| ADK Component | MAF Equivalent | Implementation Type | Status |
|---------------|---------------|-------------------|--------|
| **Agents** | | | |
| SetupAgent | SetupExecutor | Custom Executor<None, WorkflowState> | ❌ |
| RewardDesignerOpenAIAgent | RewardDesignerAgent (wraps OpenAI) | Agent with OpenAI tools | ❌ |
| CandidateEvaluatorAgent | EvaluatorExecutor | Custom Executor | ❌ |
| SelectorAgent | SelectorExecutor | Custom Executor | ❌ |
| RewardReflectorOpenAIAgent | ReflectorAgent (wraps OpenAI) | Agent with OpenAI tools | ❌ |
| ExitCheckerAgent | Loop logic in RewardLoopExecutor | Custom logic | ❌ |
| IncrementIterationAgent | Loop logic in RewardLoopExecutor | Custom logic | ❌ |
| **State Management** | | | |
| InvocationContext.shared_state | WorkflowContext.data | Built-in context | ✅ |
| Session state persistence | WorkflowState + file I/O | Custom + tools | ❌ |
| Configuration management | Config classes (Pydantic) | Custom models | ❌ |
| **Tools** | | | |
| get_env_and_source() | environment_tools.get_env_and_source() | Custom function tool | ❌ |
| init_run_dir() | fs_tools.init_run_dir() | Custom function tool | ❌ |
| init_leaderboard() | fs_tools.init_leaderboard() | Custom function tool | ❌ |
| save_json() | fs_tools.save_json() | Custom function tool | ❌ |
| PPO training | brax_tools.train_policy() | Custom function tool | ❌ |
| Policy evaluation | brax_tools.evaluate_policy() | Custom function tool | ❌ |
| **Workflow** | | | |
| Sequential execution | Workflow DAG (linear) | WorkflowBuilder | ❌ |
| Loop iteration | RewardLoopExecutor internal loop | Custom executor | ❌ |
| Conditional exit | Exit check inside loop | Programmatic logic | ❌ |
| Event signaling | WorkflowEvent subclasses | Built-in events | ✅ |
| Run persistence | Artifacts + checkpoints | File system | ❌ |

---

## Executor Hierarchy

```
┌─────────────────────────────────────────────────────────────┐
│                    Executor<InputType, OutputType>          │
│                   (from agent_framework)                     │
└─────────────────────────────────────────────────────────────┘
  │
  ├─→ SetupExecutor
  │   Input: None
  │   Output: WorkflowState
  │   Responsibility: Initialize everything
  │
  ├─→ RewardLoopExecutor (Stateful - manages iteration)
  │   Input: WorkflowState
  │   Output: WorkflowState (with final leaderboard)
  │   Responsibility: Orchestrate entire loop
  │   │
  │   ├─→ Contains: RewardDesignerAgent
  │   │   (Wraps OpenAI Agent for LLM calls)
  │   │
  │   ├─→ Contains: EvaluatorExecutor
  │   │   (Runs training & evaluation)
  │   │
  │   ├─→ Contains: SelectorExecutor
  │   │   (Picks winner & updates leaderboard)
  │   │
  │   ├─→ Contains: ReflectorAgent
  │   │   (Wraps OpenAI Agent for analysis)
  │   │
  │   └─→ Internal: Exit check logic
  │
  └─→ OutputExecutor
      Input: WorkflowState
      Output: Summary report
      Responsibility: Generate final outputs
```

---

## Data Flow Through Workflow

```
SetupExecutor
     │
     │ Output: WorkflowState {
     │   - config: LoopConfig
     │   - environment: Env
     │   - run_dir: str
     │   - artifacts: dict
     │   - iteration: 1
     │   - leaderboard: []
     │ }
     │
     ↓
RewardLoopExecutor
     │
     ├─→ RewardDesignerAgent.run(reflection + history)
     │   Output: List[str] (K reward function codes)
     │
     ├─→ EvaluatorExecutor.run(codes, env)
     │   Output: List[CandidateResult] (scores)
     │
     ├─→ SelectorExecutor.run(candidates)
     │   Output: CandidateResult (winner)
     │   Side effect: Update leaderboard
     │
     ├─→ ReflectorAgent.run(winner, history)
     │   Output: str (reflection text)
     │
     └─→ [Check exit] → Update iteration → Loop or Exit
     │
     │ Output: Updated WorkflowState {
     │   - iteration: i
     │   - leaderboard: [entry_1, ..., entry_i]
     │   - exit_reason: str
     │ }
     │
     ↓
OutputExecutor
     │
     │ Output: Final report with artifacts
```

---

## Comparison: State Management

### ADK Approach
```python
# State lives in InvocationContext, shared across agents
ctx.shared_state["environment"] = env
ctx.shared_state["leaderboard"].append(entry)
ctx.shared_state["iteration"] += 1

# Agents read/write directly
env = ctx.shared_state["environment"]
leaderboard = ctx.shared_state["leaderboard"]
```

### MAF Approach (Proposed)
```python
# State wrapped in WorkflowState dataclass
state = WorkflowState(
    config=config,
    environment=env,
    iteration=1,
    leaderboard=[],
    artifacts={}
)

# State passed through executor outputs/inputs
async def setup_executor(input: None, ctx: WorkflowContext) -> WorkflowState:
    state = WorkflowState(...)
    await ctx.send_message(state)  # Pass to next executor
    return state

async def loop_executor(input: WorkflowState, ctx: WorkflowContext) -> WorkflowState:
    state = input  # Receive state
    # ... modify state ...
    await ctx.yield_output(state)  # Return to workflow
    return state
```

**Key Difference**: 
- ADK: Shared mutable state in context
- MAF: Immutable state passed through workflow edges (more functional)

---

## Workflow Edge Connections

```
SetupExecutor
    ↓
    └─→ [edge: WorkflowState]
        ↓
RewardLoopExecutor (stateful - iterates internally)
    ↓
    └─→ [edge: WorkflowState]
        ↓
OutputExecutor
    ↓
    └─→ [edge: Report]
        ↓
     [Complete]
```

**Alternative (without internal loop in RewardLoopExecutor)**:
```
SetupExecutor
    ↓
RewardDesignerAgent → EvaluatorExecutor → SelectorExecutor → ReflectorAgent
    ↓                    ↓                   ↓                ↓
  [all in parallel or series based on edges]
    ↓
[Check exit condition]
    ├─→ [if exit] → OutputExecutor → Done
    └─→ [if continue] → Loop back to RewardDesignerAgent
        (requires cycle in DAG, which MAF doesn't support natively)
```

**Conclusion**: Option A (stateful RewardLoopExecutor) is cleaner for MAF.

---

## Decision Matrix: Key Implementation Choices

| Decision Point | Option A | Option B | Option C | Recommended |
|---|---|---|---|---|
| **Loop Implementation** | Stateful executor with internal loop | Conditional edges + cycle (not supported) | Separate loop service | **Option A** |
| **State Structure** | Pass WorkflowState through edges | Mutable dict in context | File-based state | **Option A** (Option B as fallback) |
| **LLM Integration** | Wrap in Agent, embed in executor | Direct API calls in executor | Separate LLM service | **Option A** |
| **Brax Integration** | Function tools | Direct code in executor | External service | **Option A** |
| **Code Execution** | Safe eval with ast.literal_eval | Direct exec (risky) | Separate sandbox | **Option A** |

---

## Migration Checklist

- [ ] Framework decision confirmed (MAF)
- [ ] Architecture option confirmed (Option A)
- [ ] Blocking questions answered
- [ ] Configuration files template created
- [ ] Data models defined
- [ ] Tools suite stubbed
- [ ] Executors stubbed
- [ ] Workflow builder implemented
- [ ] Unit tests created
- [ ] Integration test created
- [ ] Documentation completed
- [ ] Example run completed
- [ ] Repository pushed to GitHub

---
