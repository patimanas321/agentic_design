# Implementation Roadmap: Building EUREKA Pipeline with MAF

## Overview
This document provides a **detailed, step-by-step roadmap** to implement the EUREKA-like reward learning pipeline using Microsoft Agent Framework (MAF). It's organized by phase with specific deliverables, dependencies, and verification steps.

---

## Pre-Implementation: Answer These Questions First

Before writing any code, the following must be decided:

### Environment Setup
1. **Which Brax environment?** (e.g., `walker2d`, `ant`, `humanoid`)
   - Affects baseline rollout, training time, complexity
   
2. **GPU availability?**
   - Determines training time per candidate
   - Affects iteration speed
   
3. **OpenAI API access?**
   - Required for reward and reflection generation
   - Budget constraints?

### Algorithm Parameters
4. **Number of reward candidates per iteration?** (K)
   - Default: 4-8
   
5. **PPO training steps per candidate?**
   - Default: 1000-5000 steps
   - Affects evaluation quality vs. speed tradeoff
   
6. **Evaluation episodes and horizon?**
   - Default: 10 episodes, 1000-5000 step horizon
   
7. **Maximum iterations?**
   - Default: 10-20
   
8. **Exit criteria?**
   - Target score threshold?
   - Convergence detection (plateau in scores)?
   - Time limit?

### Preferences
9. **Logging verbosity?**
   - Detailed per-iteration logs?
   - Artifact retention (all iterations or just winners)?
   
10. **Model choice?**
    - OpenAI model: `gpt-4o-mini`, `gpt-4o`, or `gpt-4-turbo`?
    - Affects quality and cost

---

## Phase 1: Foundation (Estimated: 4-6 hours)

### 1.1 Project Structure & Dependencies

**Deliverables**:
- [ ] `pyproject.toml` or `requirements.txt` with all dependencies
- [ ] `.env.example` template for configuration
- [ ] `maf_implementation/` directory structure created
- [ ] `configs/` directory with YAML templates

**Step-by-step**:

```bash
# 1. Create project structure
mkdir -p maf_implementation/{tools,executors}
mkdir -p configs tests

# 2. Create pyproject.toml or requirements.txt
# (see MISSING_PIECES.md for full list)

# 3. Create .env.example
cat > .env.example << 'EOF'
OPENAI_API_KEY=sk-...
BRAX_ENV=walker2d
ARTIFACTS_DIR=./artifacts
LOG_LEVEL=INFO
EOF

# 4. Create config templates
touch configs/loop_config.yaml
touch configs/task_spec.yaml
touch configs/environment.yaml
```

**Verification**:
```bash
python -c "import agent_framework; print(agent_framework.__version__)"
python -c "import brax; print(brax.__version__)"
```

---

### 1.2 Configuration System

**Deliverables**:
- [ ] `maf_implementation/config.py` with loading and validation
- [ ] Configuration YAML files in `configs/`
- [ ] Data models in `maf_implementation/models.py`

**Implementation**:

```python
# maf_implementation/config.py

from pathlib import Path
from typing import Any
import yaml
from pydantic import BaseModel, Field

class LoopConfig(BaseModel):
    max_iterations: int = 10
    initial_seed: int = 42
    num_candidates: int = 4
    training_steps_per_candidate: int = 1000
    openai_model: str = "gpt-4o-mini"
    openai_api_key: str = Field(default="", env="OPENAI_API_KEY")

class TaskSpec(BaseModel):
    num_episodes: int = 10
    horizon: int = 1000
    task: str = "walker2d"

class EnvironmentConfig(BaseModel):
    name: str = "walker2d"
    backend: str = "positional"

def load_loop_config(config_path: str) -> LoopConfig:
    with open(config_path) as f:
        data = yaml.safe_load(f)
    return LoopConfig(**data)

def load_task_spec(config_path: str) -> TaskSpec:
    with open(config_path) as f:
        data = yaml.safe_load(f)
    return TaskSpec(**data)

def load_all_config(config_dir: str) -> tuple:
    return (
        load_loop_config(f"{config_dir}/loop_config.yaml"),
        load_task_spec(f"{config_dir}/task_spec.yaml"),
        load_environment_config(f"{config_dir}/environment.yaml"),
    )
```

**Step-by-step**:

1. Create `maf_implementation/models.py` with data classes
2. Create `maf_implementation/config.py` with loaders
3. Populate `configs/loop_config.yaml` with actual values
4. Write tests: `tests/test_config.py`

**Verification**:
```bash
pytest tests/test_config.py -v
```

---

### 1.3 Data Models

**Deliverables**:
- [ ] `maf_implementation/models.py` with all data classes
- [ ] Type hints throughout
- [ ] Serialization support (JSON)

**Key classes**:

```python
# maf_implementation/models.py

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Dict, Any, Optional

@dataclass
class RunMetadata:
    run_id: str
    timestamp: datetime
    loop_config: 'LoopConfig'
    task_spec: 'TaskSpec'
    environment_config: 'EnvironmentConfig'
    artifacts_dir: str
    baseline_rollout_path: Optional[str] = None

@dataclass
class CandidateResult:
    candidate_id: int
    iteration: int
    reward_code: str
    evaluation_score: float
    training_steps: int
    timestamp: datetime
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class LeaderboardEntry:
    iteration: int
    winner_id: int
    winner_score: float
    all_scores: List[float]
    reflection: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.now)

@dataclass
class WorkflowState:
    run_metadata: RunMetadata
    environment: Any  # Brax Env
    current_iteration: int
    leaderboard: List[LeaderboardEntry] = field(default_factory=list)
    artifacts: Dict[str, str] = field(default_factory=dict)
    exit_reason: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize for persistence"""
        # Implementation here
        pass
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'WorkflowState':
        """Deserialize from persistence"""
        # Implementation here
        pass
```

---

## Phase 2: Tools Suite (Estimated: 8-12 hours)

### 2.1 Environment Tools

**Deliverables**:
- [ ] `maf_implementation/tools/environment_tools.py`
- [ ] Functions: `get_env_and_source()`, `generate_baseline_rollout()`

**Implementation outline**:

```python
# maf_implementation/tools/environment_tools.py

from typing import Tuple, Dict, Any
import brax
from brax import Env

async def get_env_and_source(env_name: str) -> Tuple[Env, str]:
    """
    Instantiate Brax environment and extract source code.
    
    Args:
        env_name: Name of environment (e.g., 'walker2d')
    
    Returns:
        Tuple of (Env instance, Environment source code as string)
    
    Raises:
        ValueError: If environment not found
    """
    try:
        env = brax.make(env_name)
    except Exception as e:
        raise ValueError(f"Failed to create environment '{env_name}': {e}")
    
    # Extract source
    # (Implementation depends on how Brax stores source)
    env_source = _extract_env_source(env_name)
    
    return env, env_source

async def generate_baseline_rollout(
    env: Env,
    num_steps: int = 1000,
    seed: int = 0
) -> Dict[str, Any]:
    """Generate rollout with random policy."""
    # Implementation here
    pass

def _extract_env_source(env_name: str) -> str:
    """Extract environment source from Brax."""
    # Implementation here
    pass
```

**Testing**:
```bash
pytest tests/test_environment_tools.py -v
```

---

### 2.2 Filesystem Tools

**Deliverables**:
- [ ] `maf_implementation/tools/fs_tools.py`
- [ ] Functions: `init_run_dir()`, `save_json()`, `load_json()`, etc.

**Implementation outline**:

```python
# maf_implementation/tools/fs_tools.py

from pathlib import Path
from datetime import datetime
import json

def init_run_dir(base_dir: str = "./artifacts") -> str:
    """
    Create timestamped run directory.
    
    Returns:
        Path to created run directory
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    run_dir = Path(base_dir) / f"run_{timestamp}"
    run_dir.mkdir(parents=True, exist_ok=True)
    
    # Create subdirectories
    (run_dir / "iterations").mkdir(exist_ok=True)
    (run_dir / "artifacts").mkdir(exist_ok=True)
    (run_dir / "logs").mkdir(exist_ok=True)
    
    return str(run_dir)

def init_leaderboard(run_dir: str) -> str:
    """Initialize leaderboard CSV file."""
    leaderboard_path = Path(run_dir) / "leaderboard.csv"
    with open(leaderboard_path, "w") as f:
        f.write("iteration,winner_id,winner_score,all_scores,timestamp\n")
    return str(leaderboard_path)

def save_json(data: Any, file_path: str) -> None:
    """Save data to JSON file."""
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as f:
        json.dump(data, f, indent=2, default=str)

def load_json(file_path: str) -> Any:
    """Load data from JSON file."""
    with open(file_path, "r") as f:
        return json.load(f)

def append_to_leaderboard(leaderboard_path: str, entry: 'LeaderboardEntry') -> None:
    """Append entry to leaderboard CSV."""
    with open(leaderboard_path, "a") as f:
        f.write(f"{entry.iteration},{entry.winner_id},{entry.winner_score},"
                f'"{entry.all_scores}",{entry.timestamp}\n')
```

---

### 2.3 Brax Training Tools

**Deliverables**:
- [ ] `maf_implementation/tools/brax_tools.py`
- [ ] Functions: `train_policy()`, `evaluate_policy()`, `execute_reward_code()`

**Implementation outline**:

```python
# maf_implementation/tools/brax_tools.py

from typing import Callable, Tuple, Any
import jax
import optax
from brax import Env
from brax.training import ppo

async def train_policy(
    env: Env,
    reward_fn: Callable,
    num_steps: int = 1000,
    seed: int = 0
) -> Tuple[Callable, float]:
    """
    Train PPO policy with given reward function.
    
    Args:
        env: Brax environment
        reward_fn: Function that computes reward
        num_steps: Training steps
        seed: Random seed
    
    Returns:
        Tuple of (trained policy function, final score)
    """
    # Wrap env with reward function
    # Train with PPO (using brax.training.ppo)
    # Return policy and score
    pass

async def evaluate_policy(
    env: Env,
    policy: Callable,
    num_episodes: int = 10,
    horizon: int = 1000,
    seed: int = 0
) -> float:
    """
    Evaluate trained policy.
    
    Returns:
        Average cumulative reward across episodes
    """
    pass

def execute_reward_code(code: str, env: Env) -> Callable:
    """
    Safely execute LLM-generated reward code.
    
    Args:
        code: Python code string defining reward function
        env: Environment (for access to observation space info)
    
    Returns:
        Reward function callable
    
    Raises:
        ValueError: If code is unsafe or invalid
    """
    # Validate code (no imports, no system calls, etc.)
    # Create safe globals/locals
    # Execute code
    # Return reward function
    pass

def _validate_reward_code(code: str) -> bool:
    """Check code for safety."""
    # Use ast module to parse and check
    pass
```

---

## Phase 3: Executors (Estimated: 12-16 hours)

### 3.1 SetupExecutor

**Deliverables**:
- [ ] `maf_implementation/executors/setup.py`
- [ ] SetupExecutor class implementing `Executor<None, WorkflowState>`

**Implementation outline**:

```python
# maf_implementation/executors/setup.py

from agent_framework import Executor, WorkflowContext
from maf_implementation.models import WorkflowState, RunMetadata
from maf_implementation.config import load_all_config
from maf_implementation.tools import environment_tools, fs_tools
from pathlib import Path
from datetime import datetime

class SetupExecutor(Executor[None, WorkflowState]):
    """
    Initializes the EUREKA pipeline.
    
    Responsibilities:
    - Load configuration
    - Initialize Brax environment
    - Create artifacts directory
    - Initialize leaderboard
    - Generate baseline rollout
    - Prepare shared state
    """
    
    def __init__(self, config_dir: str = "./configs"):
        super().__init__(id="setup_executor")
        self.config_dir = config_dir
    
    async def handle(
        self,
        input: None,
        ctx: WorkflowContext[WorkflowState]
    ) -> WorkflowState:
        """Main execution logic."""
        
        # Step 1: Load configuration
        loop_cfg, task_spec, env_cfg = load_all_config(self.config_dir)
        
        # Step 2: Initialize environment
        env, env_source = await environment_tools.get_env_and_source(env_cfg.name)
        
        # Step 3: Create artifacts directory
        run_dir = fs_tools.init_run_dir()
        leaderboard_path = fs_tools.init_leaderboard(run_dir)
        
        # Step 4: Create run metadata
        run_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        metadata = RunMetadata(
            run_id=run_id,
            timestamp=datetime.now(),
            loop_config=loop_cfg,
            task_spec=task_spec,
            environment_config=env_cfg,
            artifacts_dir=run_dir,
        )
        
        # Step 5: Save metadata
        fs_tools.save_json(
            {
                "run_id": run_id,
                "timestamp": str(metadata.timestamp),
                "config": loop_cfg.dict(),
                "task_spec": task_spec.dict(),
            },
            f"{run_dir}/run_metadata.json"
        )
        
        # Step 6: Generate baseline rollout
        baseline = await environment_tools.generate_baseline_rollout(env)
        baseline_path = f"{run_dir}/baseline_rollout.html"
        fs_tools.save_json(baseline, baseline_path)
        
        # Step 7: Create WorkflowState
        state = WorkflowState(
            run_metadata=metadata,
            environment=env,
            current_iteration=1,
            leaderboard=[],
            artifacts={
                "run_dir": run_dir,
                "leaderboard": leaderboard_path,
                "baseline_rollout": baseline_path,
                "env_source": f"{run_dir}/environment.py",
            }
        )
        
        # Save environment source
        fs_tools.save_json(env_source, state.artifacts["env_source"])
        
        # Step 8: Send state to next executor
        await ctx.send_message(f"Setup complete. Run dir: {run_dir}")
        return state
```

**Testing**:
```python
# tests/test_setup_executor.py
import pytest
from maf_implementation.executors.setup import SetupExecutor

@pytest.mark.asyncio
async def test_setup_executor_creates_artifacts():
    executor = SetupExecutor(config_dir="configs")
    state = await executor.handle(None, mock_context)
    
    assert state.run_metadata is not None
    assert state.environment is not None
    assert state.artifacts["run_dir"] is not None
```

---

### 3.2 RewardDesignerAgent (Wraps OpenAI)

**Deliverables**:
- [ ] `maf_implementation/executors/reward_designer.py`
- [ ] RewardDesignerAgent wrapping OpenAI LLM

**Implementation outline**:

```python
# maf_implementation/executors/reward_designer.py

from agent_framework import Agent
from agent_framework.foundry import FoundryChatClient
from azure.identity import AzureCliCredential
from maf_implementation.models import WorkflowState
import json

class RewardDesignerAgent:
    """
    Generates reward function candidates using LLM.
    """
    
    def __init__(self, model: str = "gpt-4o-mini", num_candidates: int = 4):
        self.model = model
        self.num_candidates = num_candidates
        self.agent = Agent(
            client=FoundryChatClient(
                # Configuration from env
            ),
            instructions=self._get_instructions(),
        )
    
    async def run(self, state: WorkflowState) -> list[str]:
        """
        Generate K reward function candidates.
        
        Args:
            state: Current workflow state with history
        
        Returns:
            List of K Python code strings (reward functions)
        """
        
        # Build prompt with context
        prompt = self._build_prompt(state)
        
        # Call LLM
        response = await self.agent.run(prompt)
        
        # Parse response to extract K codes
        candidates = self._parse_response(response)
        
        return candidates
    
    def _get_instructions(self) -> str:
        return """You are a reward function designer for reinforcement learning.
        
Your task is to generate creative, diverse reward functions for training RL agents.

Each reward function should:
1. Be valid Python code
2. Take observation as input
3. Return a scalar reward
4. Be novel and different from previous attempts

Output exactly K reward functions, each wrapped in ```python...``` blocks."""
    
    def _build_prompt(self, state: WorkflowState) -> str:
        """Build prompt with context from previous iterations."""
        
        env_source = state.artifacts.get("env_source", "")
        
        prompt = f"""
Current environment: {state.run_metadata.environment_config.name}

Environment source:
{env_source}

Previous leaderboard:
{self._format_leaderboard(state)}

Please generate {self.num_candidates} novel reward functions.
Each should be in a ```python...``` code block.
"""
        return prompt
    
    def _format_leaderboard(self, state: WorkflowState) -> str:
        """Format leaderboard as text for LLM context."""
        # Implementation here
        pass
    
    def _parse_response(self, response: str) -> list[str]:
        """Extract code blocks from LLM response."""
        import re
        pattern = r"```python\n(.*?)\n```"
        matches = re.findall(pattern, response, re.DOTALL)
        return matches
```

---

### 3.3 EvaluatorExecutor

**Deliverables**:
- [ ] `maf_implementation/executors/evaluator.py`
- [ ] Trains and scores candidate policies

**Implementation outline**:

```python
# maf_implementation/executors/evaluator.py

from agent_framework import Executor, WorkflowContext
from maf_implementation.models import WorkflowState, CandidateResult
from maf_implementation.tools import brax_tools
from datetime import datetime

class EvaluatorExecutor(Executor[tuple[WorkflowState, list[str]], list[CandidateResult]]):
    """
    Evaluates candidate reward functions by training policies.
    """
    
    async def handle(
        self,
        input: tuple[WorkflowState, list[str]],
        ctx: WorkflowContext[list[CandidateResult]]
    ) -> list[CandidateResult]:
        """
        Train and evaluate each candidate.
        """
        state, candidate_codes = input
        results = []
        
        for idx, code in enumerate(candidate_codes):
            # Step 1: Create reward function from code
            try:
                reward_fn = brax_tools.execute_reward_code(code, state.environment)
            except Exception as e:
                # Log error and use default reward
                await ctx.send_message(f"Error in candidate {idx}: {e}")
                continue
            
            # Step 2: Train policy
            await ctx.send_message(f"Training candidate {idx}...")
            policy, score = await brax_tools.train_policy(
                env=state.environment,
                reward_fn=reward_fn,
                num_steps=state.run_metadata.loop_config.training_steps_per_candidate,
                seed=state.run_metadata.loop_config.initial_seed + idx,
            )
            
            # Step 3: Create result
            result = CandidateResult(
                candidate_id=idx,
                iteration=state.current_iteration,
                reward_code=code,
                evaluation_score=score,
                training_steps=state.run_metadata.loop_config.training_steps_per_candidate,
                timestamp=datetime.now(),
            )
            results.append(result)
            
            await ctx.send_message(f"Candidate {idx} score: {score}")
        
        return results
```

---

### 3.4 SelectorExecutor, ReflectorAgent, ExitCheckerExecutor

(Similar structure to above - refer to MISSING_PIECES.md for details)

---

## Phase 4: Workflow Assembly (Estimated: 4-6 hours)

### 4.1 Workflow Builder

**Deliverables**:
- [ ] `maf_implementation/workflow.py`
- [ ] `build_reward_loop()` function

**Implementation outline**:

```python
# maf_implementation/workflow.py

from agent_framework import WorkflowBuilder, Executor
from maf_implementation.executors import (
    SetupExecutor,
    RewardLoopExecutor,
    OutputExecutor,
)

def build_reward_workflow(config_dir: str = "./configs") -> Workflow:
    """
    Construct the complete EUREKA reward learning workflow.
    
    Structure:
    SetupExecutor → RewardLoopExecutor → OutputExecutor
    """
    
    setup = SetupExecutor(config_dir=config_dir)
    loop = RewardLoopExecutor(config_dir=config_dir)
    output = OutputExecutor()
    
    workflow = (
        WorkflowBuilder(start_executor=setup)
        .add_edge(setup, loop)
        .add_edge(loop, output)
        .build()
    )
    
    return workflow
```

### 4.2 RewardLoopExecutor (Most Complex)

**Deliverables**:
- [ ] `maf_implementation/executors/loop.py`
- [ ] Stateful executor that manages iteration

**Implementation outline**:

```python
# maf_implementation/executors/loop.py

class RewardLoopExecutor(Executor[WorkflowState, WorkflowState]):
    """
    Manages the iterative reward learning loop.
    
    For each iteration:
    1. RewardDesignerAgent generates candidates
    2. EvaluatorExecutor trains and scores
    3. SelectorExecutor picks winner
    4. ReflectorAgent analyzes
    5. Check exit condition
    6. Loop or terminate
    """
    
    async def handle(
        self,
        input: WorkflowState,
        ctx: WorkflowContext[WorkflowState]
    ) -> WorkflowState:
        
        state = input
        max_iterations = state.run_metadata.loop_config.max_iterations
        
        while state.current_iteration <= max_iterations:
            await ctx.send_message(
                f"=== Iteration {state.current_iteration} ===\n"
            )
            
            # Step 1: Generate candidates
            designer = RewardDesignerAgent(
                model=state.run_metadata.loop_config.openai_model,
                num_candidates=state.run_metadata.loop_config.num_candidates,
            )
            candidates = await designer.run(state)
            
            # Step 2: Evaluate
            evaluator = EvaluatorExecutor()
            results = await evaluator.handle((state, candidates), ctx)
            
            # Step 3: Select winner
            selector = SelectorExecutor()
            winner, updated_state = await selector.handle(
                (state, results),
                ctx
            )
            state = updated_state
            
            # Step 4: Reflect
            reflector = ReflectorAgent(model=state.run_metadata.loop_config.openai_model)
            reflection = await reflector.run(state)
            
            # Step 5: Check exit
            should_exit, reason = self._check_exit(state)
            
            if should_exit:
                await ctx.send_message(f"Exiting: {reason}")
                state.exit_reason = reason
                break
            
            # Step 6: Increment
            state.current_iteration += 1
        
        await ctx.send_message("Loop complete")
        return state
    
    def _check_exit(self, state: WorkflowState) -> tuple[bool, str]:
        """Check termination conditions."""
        # Implementation here
        pass
```

---

## Phase 5: Integration & Testing (Estimated: 6-8 hours)

### 5.1 Unit Tests

**Deliverables**:
- [ ] `tests/test_config.py` - Configuration loading
- [ ] `tests/test_models.py` - Data model serialization
- [ ] `tests/test_executors.py` - Individual executor logic
- [ ] `tests/test_tools.py` - Tool functions

**Run**:
```bash
pytest tests/ -v --cov=maf_implementation
```

---

### 5.2 Integration Tests

**Deliverables**:
- [ ] `tests/test_integration.py` - Full workflow test
- [ ] Single iteration test
- [ ] Multi-iteration test

**Example**:

```python
# tests/test_integration.py

@pytest.mark.asyncio
async def test_single_iteration():
    """Test one complete iteration."""
    workflow = build_reward_workflow(config_dir="tests/fixtures/configs")
    result = await workflow.run(None)
    
    assert result.current_iteration == 1
    assert len(result.leaderboard) == 1
    assert result.leaderboard[0].winner_score > 0
```

---

### 5.3 End-to-End Test (Optional - GPU Required)

**Deliverables**:
- [ ] E2E test with real environment
- [ ] Real PPO training
- [ ] Real LLM calls (or mocked)

---

## Phase 6: Documentation & Deployment (Estimated: 2-3 hours)

### 6.1 Documentation

**Deliverables**:
- [ ] `README.md` - Project overview and setup
- [ ] `docs/ARCHITECTURE.md` - System architecture
- [ ] `docs/QUICKSTART.md` - Getting started guide
- [ ] Code docstrings in all modules

### 6.2 Configuration Examples

**Deliverables**:
- [ ] `configs/loop_config.example.yaml`
- [ ] `configs/task_spec.example.yaml`
- [ ] `.env.example`

### 6.3 Git Setup & Push

**Deliverables**:
- [ ] Initialize git repository
- [ ] Create `.gitignore`
- [ ] Commit initial structure
- [ ] Push to GitHub

---

## Implementation Timeline

| Phase | Tasks | Estimated Hours | Actual Hours | Status |
|-------|-------|-----------------|--------------|--------|
| **1. Foundation** | Config, Models, Structure | 4-6 | | ⏳ Not Started |
| **2. Tools** | Environment, FS, Brax | 8-12 | | ⏳ Not Started |
| **3. Executors** | Setup, Designer, Evaluator, Selector, Reflector, Exit, Loop | 12-16 | | ⏳ Not Started |
| **4. Workflow** | Builder, Integration | 4-6 | | ⏳ Not Started |
| **5. Testing** | Unit, Integration, E2E | 6-8 | | ⏳ Not Started |
| **6. Docs & Deploy** | README, Docs, GitHub | 2-3 | | ⏳ Not Started |
| **TOTAL** | | **36-51 hours** | | |

---

## Success Criteria

- [ ] Project structure created
- [ ] All 29 missing pieces implemented
- [ ] Unit tests pass (>90% coverage)
- [ ] Integration test completes 1 iteration successfully
- [ ] Documentation complete
- [ ] Code pushed to GitHub
- [ ] README includes setup and usage instructions
- [ ] E2E test demonstrates full pipeline (optional, if GPU available)

---

## Common Pitfalls & Solutions

| Pitfall | Solution |
|---------|----------|
| State management complexity | Use dataclasses; pass immutable state through workflow |
| LLM code generation errors | Implement robust parsing and fallback mechanisms |
| PPO training timeout | Reduce training steps; use GPU; implement timeout handling |
| OpenAI API rate limits | Implement exponential backoff; batch requests |
| File I/O errors | Use pathlib; create directories with `exist_ok=True` |
| Circular imports | Use TYPE_CHECKING for forward references |

---

## Next Steps

1. **Review this document** and answer the 10 blocking questions above
2. **Confirm Phase 1 starting point** (project structure creation)
3. **Schedule implementation work** using the phase breakdown
4. **Weekly check-ins** to verify progress and handle blockers
5. **GPU setup** (if not already available)
6. **GitHub repository setup** (if not already done)

---
