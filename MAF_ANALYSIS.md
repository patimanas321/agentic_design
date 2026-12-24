# Microsoft Agent Framework (MAF) - Analysis & Implementation Plan

## Executive Summary
This document analyzes the feasibility of implementing the EUREKA-like reward learning pipeline using Microsoft Agent Framework (MAF) instead of Google's ADK (Agentic Design Kit).

## 1. Framework Comparison

### Google ADK (Original Document)
- **Architecture**: Sequential agents with shared session state
- **Agents**: SetupAgent → Loop(RewardDesigner → CandidateEvaluator → Selector → Reflector → ExitChecker)
- **State Management**: InvocationContext manages shared session state
- **Communication**: Agents yield events, pass data through context
- **Tools**: Custom tool functions within agents
- **Loop Control**: Iteration counter with exit conditions

### Microsoft Agent Framework (MAF)
- **Architecture**: Workflows with Executors and Agents
- **Components**:
  - **Agents**: Individual AI units that can run with tools
  - **Executors**: Workflow steps (can wrap agents or custom logic)
  - **Workflows**: DAGs connecting executors with edges
  - **WorkflowContext**: Passes data between steps
  - **Tools**: Function tools, MCP tools, code interpreter, etc.
  - **Harness**: Agent execution engine with logging, error handling

## 2. Component Mapping

| ADK Concept | MAF Equivalent | Notes |
|------------|----------------|-------|
| BaseAgent | `Agent` class or `Executor<T>` | Depends on complexity |
| InvocationContext | WorkflowContext | Manages state between steps |
| Configuration Files | YAML/TypedDict config | Same approach supported |
| Shared Session State | Workflow context data | Passed through edges |
| Event Signals | WorkflowEvent types | ExecutorCompletedEvent, etc. |
| Run Directory | Workflow output tracking | File system operations via tools |
| Leaderboard Accumulation | Context state + file I/O | Maintained through workflow |

## 3. Missing Pieces for Full Implementation

Before implementing, these components need clarification/creation:

### A. Configuration System
- [ ] Loop configuration (YAML structure)
- [ ] Environment specification
- [ ] Model configuration (OpenAI API keys, model names)
- [ ] Evaluation specs (episode count, horizon)

### B. Tool Suite
- [ ] `get_env_and_source()` - Environment instantiation & source extraction
- [ ] `init_run_dir()` - Directory structure creation
- [ ] `init_leaderboard()` - Leaderboard file initialization
- [ ] `save_json()` - Metadata persistence
- [ ] Reward generation tools (LLM-based)
- [ ] Policy evaluation tools (PPO training)
- [ ] Baseline rollout generation

### C. Executor Implementations
- [ ] SetupExecutor - Initialization and configuration loading
- [ ] RewardDesignerExecutor - Generates reward function candidates
- [ ] CandidateEvaluatorExecutor - Trains and scores policies
- [ ] SelectorExecutor - Selects best candidate
- [ ] ReflectorExecutor - Analyzes results and generates insights
- [ ] ExitCheckerExecutor - Determines loop termination
- [ ] IterationIncrementerExecutor - Updates iteration counter

### D. Workflow Structure
- [ ] Conditional logic for loop iterations
- [ ] Error handling and recovery
- [ ] Logging and monitoring
- [ ] State serialization for checkpoints

### E. Data Models
- [ ] RunMetadata (config + environment info)
- [ ] CandidateResult (reward function + score)
- [ ] LeaderboardEntry (candidate info per iteration)
- [ ] WorkflowState (current iteration, artifacts, context)

### F. Brax Integration
- [ ] Environment instantiation
- [ ] Rollout generation capability
- [ ] PPO training wrapper

## 4. Implementation Strategy

### Phase 1: Setup & Configuration
1. Create configuration system (loop_config.yaml, task_spec.yaml)
2. Implement configuration loading executor
3. Create data models for configuration and state

### Phase 2: Core Executors
1. SetupExecutor - Initialize environment and state
2. RewardDesignerExecutor - Generate reward candidates
3. CandidateEvaluatorExecutor - Evaluate policies
4. SelectorExecutor - Select winners
5. ReflectorExecutor - Generate insights
6. ExitCheckerExecutor - Check termination
7. IterationIncrementerExecutor - Update counters

### Phase 3: Workflow Assembly
1. Build workflow graph connecting executors
2. Implement loop logic (iteration handling)
3. Connect to Brax environment
4. Add logging and monitoring

### Phase 4: Integration & Testing
1. Test individual executors
2. Test full workflow
3. Verify outputs (leaderboards, rollouts, artifacts)
4. Performance tuning

## 5. Key Architectural Decisions

### Decision 1: Executor vs Agent Approach
- **Option A**: Wrap each ADK agent as an MAF Agent, embed in Executor
- **Option B**: Implement logic directly in Executors
- **Recommendation**: Option B for simpler state management; Option A for reusability

### Decision 2: Loop Implementation
- **Option A**: Use conditional logic in workflow edges (complex)
- **Option B**: Implement loop in a single "RewardLoopExecutor" that internally iterates
- **Recommendation**: Option B for clarity and control

### Decision 3: State Management
- **Option A**: Store all state in WorkflowContext (simpler but limited)
- **Option B**: Persist state to files; pass references in context (robust)
- **Recommendation**: Hybrid - keep active iteration data in context, checkpoint to disk

### Decision 4: Tool Execution
- **Option A**: Local function tools (simple but limited)
- **Option B**: Function tools with async support (better for I/O)
- **Option C**: Local MCP tools (most flexible)
- **Recommendation**: Option B with fallback to Option C for complex operations

## 6. Code Structure (Proposed)

```
/Users/manas/sandbox/agentic_design/
├── maf_implementation/
│   ├── __init__.py
│   ├── config.py                 # Configuration loading
│   ├── models.py                 # Data models
│   ├── tools/
│   │   ├── __init__.py
│   │   ├── environment_tools.py   # get_env_and_source, etc.
│   │   ├── fs_tools.py            # init_run_dir, save_json, etc.
│   │   ├── leaderboard_tools.py   # Leaderboard management
│   │   └── brax_tools.py          # Brax-specific operations
│   ├── executors/
│   │   ├── __init__.py
│   │   ├── setup.py               # SetupExecutor
│   │   ├── reward_designer.py     # RewardDesignerExecutor
│   │   ├── evaluator.py           # CandidateEvaluatorExecutor
│   │   ├── selector.py            # SelectorExecutor
│   │   ├── reflector.py           # ReflectorExecutor
│   │   ├── exit_checker.py        # ExitCheckerExecutor
│   │   └── incrementer.py         # IterationIncrementerExecutor
│   ├── workflow.py                # Workflow construction
│   └── main.py                    # Entry point
├── configs/
│   ├── loop_config.yaml
│   ├── task_spec.yaml
│   └── environment.yaml
├── tests/
│   ├── test_executors.py
│   ├── test_workflow.py
│   └── test_integration.py
└── README.md
```

## 7. Next Steps

Before implementation begins, please confirm:

1. **Environment**: Which Brax environment (MuJoCo-based locomotion task)?
2. **Reward Model**: OpenAI API access available? Preferred model (gpt-4o-mini, gpt-4, etc.)?
3. **Evaluation**: PPO hyperparameters? Training duration per candidate?
4. **Exit Criteria**: Performance threshold? Max iterations? Time limit?
5. **Logging**: Verbosity level? Log file location?
6. **Hardware**: CPU-only or GPU available for training?

## 8. Feasibility Assessment

| Aspect | Feasibility | Notes |
|--------|-------------|-------|
| Core Architecture | ✅ High | MAF workflows map well to ADK flow |
| State Management | ✅ High | WorkflowContext sufficient for most needs |
| Tool Integration | ✅ High | Support for custom function tools |
| Loop Control | ✅ Medium | Requires careful executor design |
| Integration with Brax | ⚠️ Medium | May need wrapper layer |
| Integration with OpenAI | ✅ High | Direct support via agents |
| Logging & Monitoring | ✅ High | Built-in workflow event system |
| Testing | ✅ High | Standard pytest patterns |

**Overall Verdict**: ✅ **Fully Feasible** - MAF provides sufficient abstractions to implement the EUREKA-like pipeline with clear architectural mapping.

## 9. References

- [Microsoft Agent Framework Documentation](https://learn.microsoft.com/en-us/agent-framework/)
- [Agent Framework GitHub Repository](https://github.com/microsoft/agent-framework)
- [Workflow Documentation](https://learn.microsoft.com/en-us/agent-framework/get-started/workflows)
- [Tools Overview](https://learn.microsoft.com/en-us/agent-framework/agents/tools/)
