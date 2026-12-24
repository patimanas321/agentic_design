# Missing Pieces Checklist for MAF Implementation

## A. Configuration & Environment Setup

### A1. Configuration Files Structure
**Status**: ❌ MISSING

Required files:
- `configs/loop_config.yaml` - Iteration control, model settings
- `configs/task_spec.yaml` - Evaluation parameters
- `configs/environment.yaml` - Brax environment specification

**Example structure needed**:
```yaml
# loop_config.yaml
loop:
  max_iterations: 10
  initial_seed: 42
  num_candidates: 4
  training_steps_per_candidate: 1000

model:
  openai_model: "gpt-4o-mini"
  api_key: "${OPENAI_API_KEY}"
  
# task_spec.yaml
evaluation:
  num_episodes: 10
  horizon: 1000
  task: "walker2d"
  
# environment.yaml
environment:
  name: "walker2d"
  backend: "positional"
```

**What we need to know**:
- Specific Brax environment name
- Exact loop parameters
- Model preferences
- Evaluation criteria

---

### A2. Configuration Loading & Validation
**Status**: ❌ MISSING

**Component**: `maf_implementation/config.py`

**Required functions**:
```python
def load_loop_config(config_path: str) -> dict
def load_task_spec(config_path: str) -> dict
def load_environment_config(config_path: str) -> dict
def validate_config(config: dict) -> bool
```

**Dependencies**: PyYAML, Pydantic (for validation)

---

## B. Data Models

### B1. Configuration Models
**Status**: ❌ MISSING

**Required classes**:
```python
class LoopConfig:
    max_iterations: int
    initial_seed: int
    num_candidates: int
    training_steps_per_candidate: int
    openai_model: str

class TaskSpec:
    num_episodes: int
    horizon: int
    task: str
    
class EnvironmentConfig:
    name: str
    backend: str
```

---

### B2. Execution State Models
**Status**: ❌ MISSING

**Required classes**:
```python
class RunMetadata:
    run_id: str
    timestamp: datetime
    config: LoopConfig
    task_spec: TaskSpec
    environment: EnvironmentConfig
    artifacts_dir: str

class CandidateResult:
    candidate_id: int
    iteration: int
    reward_code: str
    evaluation_score: float
    training_steps: int
    timestamp: datetime

class LeaderboardEntry:
    iteration: int
    winner_candidate_id: int
    winner_score: float
    all_scores: list[float]
    reflection: str
    
class WorkflowState:
    current_iteration: int
    run_metadata: RunMetadata
    leaderboard: list[LeaderboardEntry]
    artifacts: dict[str, str]  # artifact_name -> file_path
```

---

## C. Tool Suite

### C1. Environment Tools
**Status**: ❌ MISSING

**Component**: `maf_implementation/tools/environment_tools.py`

**Required functions**:

1. **get_env_and_source(env_name: str) → Tuple[Env, str]**
   - Instantiate Brax environment by name
   - Extract environment source code as string
   - Return environment object and source
   - **Dependencies**: brax, brax.envs

2. **generate_baseline_rollout(env: Env, num_steps: int) → dict**
   - Run environment with random policy
   - Generate HTML visualization
   - Return rollout data
   - **Dependencies**: brax, visualization tools

3. **extract_environment_metadata(env: Env) → dict**
   - Extract observation/action spaces
   - Get environment specifications
   - Return as structured dict

**What we need to know**:
- Which Brax environments are available?
- Rollout visualization format preference?
- Performance metrics to track?

---

### C2. Filesystem Tools
**Status**: ❌ MISSING

**Component**: `maf_implementation/tools/fs_tools.py`

**Required functions**:

1. **init_run_dir(run_id: str, base_path: str) → str**
   - Create timestamped run directory
   - Create subdirectories (iterations, artifacts, etc.)
   - Return run directory path
   - **Dependencies**: pathlib, os

2. **init_leaderboard(run_dir: str) → str**
   - Create CSV or JSON leaderboard file
   - Write headers
   - Return leaderboard file path
   - **Dependencies**: csv, json

3. **save_json(data: Any, file_path: str) → None**
   - Serialize and save data to JSON
   - Create parent directories if needed
   - Handle errors gracefully
   - **Dependencies**: json, pathlib

4. **load_json(file_path: str) → Any**
   - Load and deserialize JSON file
   - Handle missing files
   - **Dependencies**: json

5. **append_to_leaderboard(leaderboard_path: str, entry: LeaderboardEntry) → None**
   - Append new entry to leaderboard
   - Maintain CSV/JSON format
   - **Dependencies**: csv or json

---

### C3. Leaderboard Management
**Status**: ❌ MISSING

**Component**: `maf_implementation/tools/leaderboard_tools.py`

**Required functions**:

1. **create_leaderboard() → Leaderboard**
   - Initialize empty leaderboard
   - Set up tracking

2. **add_entry(leaderboard: Leaderboard, entry: LeaderboardEntry) → Leaderboard**
   - Add candidate result
   - Update rankings

3. **get_winner(leaderboard: Leaderboard) → CandidateResult**
   - Return best candidate this iteration
   - Handle ties

4. **export_leaderboard(leaderboard: Leaderboard, path: str) → None**
   - Save to CSV for analysis

---

### C4. Brax Integration Tools
**Status**: ❌ MISSING

**Component**: `maf_implementation/tools/brax_tools.py`

**Required functions**:

1. **train_policy(env: Env, reward_fn: Callable, num_steps: int, seed: int) → Tuple[Policy, float]**
   - Train PPO policy with given reward function
   - Return trained policy and final score
   - **Dependencies**: brax, brax.training.ppo, optax
   - **Question**: PPO hyperparameters (learning rate, batch size, etc.)?

2. **evaluate_policy(env: Env, policy: Policy, num_episodes: int, horizon: int) → float**
   - Run trained policy for evaluation
   - Return cumulative reward score
   - **Dependencies**: brax

3. **execute_reward_code(code: str, env: Env) → Callable**
   - Safely execute LLM-generated reward code
   - Return reward function
   - **Dependencies**: ast, operator (for safe eval)

---

## D. Executor Implementations

### D1. SetupExecutor
**Status**: ❌ MISSING

**Component**: `maf_implementation/executors/setup.py`

**Responsibilities**:
- Load configuration files
- Initialize Brax environment
- Create run directory structure
- Initialize leaderboard
- Extract environment source
- Save run metadata
- Generate baseline rollout

**Input**: None (or config paths)
**Output**: WorkflowState (with metadata, environment, baseline rollout)
**Tools needed**: All from Section C

---

### D2. RewardDesignerExecutor
**Status**: ❌ MISSING

**Component**: `maf_implementation/executors/reward_designer.py`

**Responsibilities**:
- Receive iteration context and previous results
- Prompt LLM to generate K candidate reward functions
- Each candidate is Python code
- Save candidate code to artifacts
- Return list of candidates

**Input**: WorkflowState (iteration info, leaderboard history, reflection)
**Output**: List[str] (K reward function codes)
**Tools needed**: 
- OpenAI LLM tool (agent-based)
- File save tool

**What we need**:
- LLM prompt template for reward generation
- Number of candidates K per iteration
- Constraints on generated code

---

### D3. CandidateEvaluatorExecutor
**Status**: ❌ MISSING

**Component**: `maf_implementation/executors/evaluator.py`

**Responsibilities**:
- Receive list of candidate reward codes
- For each candidate:
  - Parse and validate code
  - Train policy with that reward
  - Evaluate trained policy
  - Record score
- Return scores for all candidates

**Input**: List[str] (reward codes), WorkflowState, Environment
**Output**: List[CandidateResult] (scores and metadata)
**Tools needed**: 
- Code execution tool (safe eval)
- Brax training tool
- Policy evaluation tool

**What we need**:
- PPO training hyperparameters
- Training duration per candidate
- Evaluation metric formula

---

### D4. SelectorExecutor
**Status**: ❌ MISSING

**Component**: `maf_implementation/executors/selector.py`

**Responsibilities**:
- Receive candidate results
- Select best candidate by score
- Update leaderboard
- Save winning reward code
- Return winner info and updated leaderboard

**Input**: List[CandidateResult], WorkflowState
**Output**: CandidateResult (winner), Updated WorkflowState
**Tools needed**: Leaderboard tools

---

### D5. ReflectorExecutor
**Status**: ❌ MISSING

**Component**: `maf_implementation/executors/reflector.py`

**Responsibilities**:
- Analyze iteration results
- Prompt LLM to generate insights
- Identify patterns (improving/plateauing)
- Generate suggestions for next iteration
- Save reflection to artifacts

**Input**: CandidateResult (winner), List[CandidateResult] (all), LeaderboardHistory
**Output**: str (reflection text), Updated WorkflowState
**Tools needed**: OpenAI LLM agent

**What we need**:
- LLM prompt template for reflection
- Context to include from history

---

### D6. ExitCheckerExecutor
**Status**: ❌ MISSING

**Component**: `maf_implementation/executors/exit_checker.py`

**Responsibilities**:
- Check exit conditions
- Trigger loop termination if met
- Log decision
- Return exit flag

**Input**: WorkflowState (iteration count, leaderboard history)
**Output**: bool (should_exit), str (reason)
**Tools needed**: Logging

**What we need**:
- Exit criteria (threshold score, convergence detection, max iterations)
- How to detect convergence (plateau detection algorithm)

---

### D7. IterationIncrementerExecutor
**Status**: ❌ MISSING

**Component**: `maf_implementation/executors/incrementer.py`

**Responsibilities**:
- Increment iteration counter
- Update WorkflowState
- Log iteration transition

**Input**: WorkflowState
**Output**: Updated WorkflowState (iteration += 1)
**Tools needed**: Logging

---

## E. Workflow Assembly

### E1. Workflow Builder
**Status**: ❌ MISSING

**Component**: `maf_implementation/workflow.py`

**Required functions**:

1. **build_reward_loop() → Workflow**
   - Construct workflow DAG
   - Connect executors in proper sequence
   - Implement loop logic (iteration handling)
   - Handle conditional branching (exit check)

**Current challenge**: 
- MAF workflows are DAGs (not naturally iterative)
- Solution: Wrap loop logic inside a single "RewardLoopExecutor" that internally iterates
- OR: Use conditional edges based on exit check output

**What we need**:
- Decision on loop implementation approach
- Error handling strategy

---

### E2. Main Entry Point
**Status**: ❌ MISSING

**Component**: `maf_implementation/main.py`

**Required**:
```python
async def main():
    # Initialize agents/executors
    # Build workflow
    # Run workflow
    # Collect results
    # Return summary

if __name__ == "__main__":
    asyncio.run(main())
```

---

## F. Dependencies

### F1. Python Packages Needed
**Status**: ❌ MISSING

```
# Core
agent-framework[foundry]>=0.1.0  # or appropriate version
azure-identity>=1.0.0
python-dotenv>=1.0.0

# ML/RL
brax>=0.9.0
jax>=0.4.0
optax>=0.1.0
ml-python-utils>=0.3.0  # For PPO

# Utilities
pyyaml>=6.0
pydantic>=2.0
numpy>=1.20

# Testing
pytest>=7.0
pytest-asyncio>=0.20.0
pytest-cov>=4.0

# Dev
black>=22.0
pylint>=2.15.0
```

**File needed**: `requirements.txt` or `pyproject.toml`

---

## G. Environment Variables & Secrets

### G1. Configuration Needed
**Status**: ❌ MISSING

```bash
# API Keys
OPENAI_API_KEY=sk-...
AZURE_OPENAI_ENDPOINT=https://...
AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4o-mini

# Paths
ARTIFACTS_BASE_DIR=/path/to/artifacts
CONFIGS_DIR=/path/to/configs

# Logging
LOG_LEVEL=INFO
LOG_FILE=/path/to/logs/agentic_design.log
```

**What we need**:
- OpenAI API access confirmation
- Preferred model selection
- File path conventions

---

## H. Testing Infrastructure

### H1. Unit Tests
**Status**: ❌ MISSING

**Component**: `tests/test_executors.py`

**Tests needed**:
- SetupExecutor: config loading, env creation
- RewardDesignerExecutor: LLM code generation
- CandidateEvaluatorExecutor: training and scoring
- SelectorExecutor: winner selection
- ReflectorExecutor: analysis generation
- ExitCheckerExecutor: termination logic
- IterationIncrementerExecutor: state update

---

### H2. Integration Tests
**Status**: ❌ MISSING

**Component**: `tests/test_workflow.py`

**Tests needed**:
- Full workflow execution (1 iteration)
- Multi-iteration runs
- Error handling and recovery
- Artifact generation and persistence
- Leaderboard accuracy

---

## Priority Ordering

### Must-Have (Phase 1)
1. Configuration loading system
2. Data models
3. SetupExecutor
4. IterationIncrementerExecutor
5. ExitCheckerExecutor

### Core Functionality (Phase 2)
6. RewardDesignerExecutor + LLM integration
7. CandidateEvaluatorExecutor + Brax integration
8. SelectorExecutor
9. Environment and filesystem tools
10. Workflow assembly

### Enhancement (Phase 3)
11. ReflectorExecutor
12. Advanced logging and monitoring
13. Testing suite
14. Documentation

---

## Blocking Questions (Need Answers Before Implementation)

| Question | Impact | Priority |
|----------|--------|----------|
| Which Brax environment? | Phase 1 Setup | Critical |
| PPO hyperparameters? | Phase 2 Training | Critical |
| OpenAI API budget/limits? | Phase 2 Reward Gen | High |
| Exit criteria algorithm? | Phase 1 Logic | High |
| Artifact retention policy? | Phase 3 Storage | Medium |
| Multi-GPU support needed? | Phase 2 Eval | Medium |
| Human-in-the-loop reflection? | Phase 3 UX | Low |

---

## Summary Table

| Category | Count | Critical | High | Medium |
|----------|-------|----------|------|--------|
| Configuration | 2 | 2 | - | - |
| Data Models | 4 | 2 | 2 | - |
| Tools | 10 | 3 | 4 | 3 |
| Executors | 7 | 7 | - | - |
| Workflow | 2 | 2 | - | - |
| Dependencies | 1 | 1 | - | - |
| Env Vars | 1 | 1 | - | - |
| Testing | 2 | 2 | - | - |
| **TOTAL** | **29** | **20** | **6** | **3** |

**Effort Estimate**:
- Configuration & Models: 4-6 hours
- Tools Suite: 8-12 hours
- Executors: 12-16 hours
- Workflow Assembly: 4-6 hours
- Testing: 6-8 hours
- **Total: 34-48 hours**

---

