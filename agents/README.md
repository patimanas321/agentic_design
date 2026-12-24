# 🚀 EUREKA Pipeline with Microsoft Agent Framework

A complete implementation of the EUREKA reward learning pipeline using Microsoft Agent Framework (MAF).

## 📋 Overview

This project implements a EUREKA-like iterative reward function design system using MAF. The pipeline:

1. **Initializes** the environment and configuration
2. **Iterates** K times, each iteration:
   - Generates reward function candidates using LLM
   - Trains PPO policies with each candidate
   - Evaluates and scores policies
   - Selects the best performing reward
   - Reflects on results to inform next iteration
3. **Terminates** based on exit conditions (score, convergence, time)
4. **Reports** final results and artifacts

## 🏗️ Project Structure

```
agents/
├── __init__.py
├── main.py                 # 🎯 Entry point - Start here!
├── requirements.txt        # Dependencies
│
├── config/
│   ├── __init__.py
│   ├── settings.py        # Configuration loading & validation
│   ├── models.py          # Data models
│   ├── loop_config.yaml   # Loop parameters
│   ├── task_spec.yaml     # Task specification
│   ├── environment.yaml   # Environment config
│   └── exit_conditions.yaml # Exit criteria
│
├── tools/
│   ├── __init__.py
│   └── utils.py          # Utility functions
│       ├── Filesystem tools (init_run_dir, save_json, etc.)
│       ├── Environment tools (get_env_and_source, etc.)
│       ├── Training tools (execute_reward_code, etc.)
│       └── Logging tools
│
├── executors/
│   ├── __init__.py
│   ├── setup.py          # SetupExecutor
│   ├── reward_designer.py # RewardDesignerAgent (TODO)
│   ├── evaluator.py      # EvaluatorExecutor (TODO)
│   ├── selector.py       # SelectorExecutor (TODO)
│   ├── reflector.py      # ReflectorAgent (TODO)
│   ├── exit_checker.py   # ExitCheckerExecutor (TODO)
│   └── loop.py          # RewardLoopExecutor (TODO)
│
└── workflow/
    ├── __init__.py
    └── builder.py        # Workflow construction (TODO)
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
# Navigate to agents directory
cd agents

# Install requirements
pip install -r requirements.txt
```

### 2. Configure

The configuration files are ready to use with defaults:

- `config/loop_config.yaml` - Loop iterations, candidates, training steps
- `config/task_spec.yaml` - Task (walker2d), episodes, horizon
- `config/environment.yaml` - Environment backend
- `config/exit_conditions.yaml` - Exit criteria

**To customize**, edit the YAML files:

```yaml
# agents/config/loop_config.yaml
max_iterations: 10
num_candidates: 4
training_steps_per_candidate: 1000
openai_model: "gpt-4o-mini"
```

### 3. Set OpenAI API Key

```bash
# Option 1: Environment variable
export OPENAI_API_KEY="sk-..."

# Option 2: .env file
echo "OPENAI_API_KEY=sk-..." > .env

# Option 3: Edit config file
nano config/loop_config.yaml
```

### 4. Run the Pipeline

```bash
# Full pipeline (setup + loop + output)
python main.py

# Setup only (dry-run mode)
python main.py --dry-run

# With debug logging
python main.py --debug

# Custom config directory
python main.py --config /path/to/config
```

## 📊 Output

After running, artifacts are saved to `./artifacts/run_YYYYMMDD_HHMMSS/`:

```
run_20231224_143022/
├── leaderboard.csv           # Scores per iteration
├── run_metadata.json         # Run configuration
├── environment_source.py     # Environment code
├── iterations/
│   ├── iteration_001/
│   │   ├── candidates.json   # Generated reward functions
│   │   ├── scores.json       # Evaluation scores
│   │   └── winner.py         # Best reward function
│   └── ...
├── artifacts/
│   ├── baseline_rollout.html # Initial rollout
│   ├── rollouts/             # Policy visualizations
│   └── ...
├── logs/
│   └── pipeline_*.log        # Detailed logs
└── checkpoints/
    └── checkpoint_*.json     # Iteration checkpoints
```

## 💻 Code Examples

### Example 1: Load Configuration

```python
from config.settings import load_all_configs, validate_configs

# Load all configurations
loop_cfg, task_spec, env_cfg, exit_cond = load_all_configs("./config")

# Validate
validate_configs(loop_cfg, task_spec, env_cfg)

print(f"Max iterations: {loop_cfg.max_iterations}")
print(f"Environment: {env_cfg.name}")
print(f"Model: {loop_cfg.openai_model}")
```

### Example 2: Setup Pipeline

```python
from executors.setup import SetupExecutor

# Initialize setup
executor = SetupExecutor(config_dir="./config")

# Execute setup
state = executor.execute()

# Access results
print(f"Run ID: {state.run_metadata.run_id}")
print(f"Artifacts: {state.artifacts}")
print(f"Environment: {type(state.environment).__name__}")
```

### Example 3: Work with Artifacts

```python
from tools.utils import init_run_dir, save_json, load_json, append_to_leaderboard
from config.models import LeaderboardEntry

# Create run directory
run_dir = init_run_dir()

# Save data
data = {"iteration": 1, "score": 0.75}
save_json(data, f"{run_dir}/results.json")

# Load data
loaded = load_json(f"{run_dir}/results.json")

# Append to leaderboard
entry = LeaderboardEntry(
    iteration=1,
    winner_id=2,
    winner_score=0.75,
    all_scores=[0.6, 0.75, 0.65, 0.7],
    reflection="Good improvement"
)
append_to_leaderboard(
    f"{run_dir}/leaderboard.csv",
    entry.to_dict()
)
```

### Example 4: Execute Reward Code

```python
from tools.utils import execute_reward_code

# LLM-generated reward function (from agent)
reward_code = """
def reward_fn(obs):
    '''Forward movement reward'''
    if hasattr(obs, 'shape') and len(obs.shape) > 1:
        # Batch dimension
        return obs[:, 0] * 0.1  # Reward forward movement
    else:
        # Single observation
        return obs[0] * 0.1
"""

# Create callable reward function
reward_fn = execute_reward_code(reward_code, env=None)

# Use reward function
observation = [1.0, 0.5, 0.2]
reward = reward_fn(observation)
print(f"Reward: {reward}")
```

### Example 5: Setup Logging

```python
import logging
from tools.utils import setup_logging

# Setup logger
logger = setup_logging("./logs", level="DEBUG")

# Use logger
logger.info("Pipeline started")
logger.debug("Debug information")
logger.warning("Warning message")
logger.error("Error occurred")
```

## 🧪 Testing

Run tests with pytest:

```bash
# Run all tests
pytest tests/

# Run with coverage
pytest tests/ --cov=agents

# Run specific test
pytest tests/test_config.py::test_load_loop_config -v

# Debug mode
pytest tests/ -v -s
```

## 📚 Key Modules

### `config/settings.py`
- Load and validate YAML configurations
- Pydantic models for type safety
- Environment variable support

```python
from config.settings import LoopConfig, TaskSpec, load_all_configs

loop_cfg = LoopConfig(max_iterations=10, num_candidates=4)
all_configs = load_all_configs("./config")
```

### `config/models.py`
- Data classes for pipeline state
- Serialization/deserialization
- Checkpoint management

```python
from config.models import WorkflowState, LeaderboardEntry

state.save_checkpoint("./checkpoints")
entry.to_csv_row()
```

### `tools/utils.py`
- Filesystem operations
- Brax environment integration
- Code execution safety
- Logging setup

```python
from tools.utils import init_run_dir, get_env_and_source, execute_reward_code

run_dir = init_run_dir()
env, source = get_env_and_source("walker2d")
reward_fn = execute_reward_code(code, env)
```

### `executors/setup.py`
- Pipeline initialization
- Environment setup
- Configuration validation
- Artifact preparation

```python
from executors.setup import SetupExecutor

executor = SetupExecutor()
state = executor.execute()
```

## 🔧 Configuration Deep Dive

### Loop Configuration (`loop_config.yaml`)

```yaml
max_iterations: 10              # Maximum iterations
initial_seed: 42                # Random seed
num_candidates: 4               # Reward candidates per iteration
training_steps_per_candidate: 1000  # PPO training steps
openai_model: "gpt-4o-mini"    # LLM to use
```

### Task Specification (`task_spec.yaml`)

```yaml
num_episodes: 10        # Evaluation episodes
horizon: 1000          # Steps per episode
task: "walker2d"       # Brax environment
```

### Environment Configuration (`environment.yaml`)

```yaml
name: "walker2d"       # Environment name
backend: "positional"  # Brax backend
```

### Exit Conditions (`exit_conditions.yaml`)

```yaml
target_score: 0.9              # Target score threshold
convergence_window: 3          # Iterations to check
convergence_threshold: 0.01    # Min improvement
max_time_hours: 24.0          # Max runtime
```

## 📈 Monitoring & Logs

Logs are saved to `./logs/pipeline_YYYYMMDD_HHMMSS.log`:

```
2023-12-24 14:30:22 - eureka_pipeline - INFO - [1/8] Loading configuration files...
2023-12-24 14:30:22 - eureka_pipeline - INFO - ✓ Configuration loaded
2023-12-24 14:30:23 - eureka_pipeline - INFO - [2/8] Validating configuration...
2023-12-24 14:30:23 - eureka_pipeline - INFO - ✓ Setup complete
...
```

## 🤝 Integration with MAF

This project is structured to integrate with Microsoft Agent Framework:

1. **Executors** map to MAF `Executor<InputType, OutputType>`
2. **WorkflowState** flows through workflow edges
3. **Tools** wrap as MAF function tools
4. **Agents** (RewardDesigner, Reflector) wrap LLM calls

See `IMPLEMENTATION_ROADMAP.md` for full MAF integration details.

## ⚙️ Advanced Usage

### Custom Configuration

```python
from config.settings import LoopConfig, TaskSpec

# Create custom config programmatically
loop = LoopConfig(
    max_iterations=20,
    num_candidates=8,
    training_steps_per_candidate=2000,
    openai_model="gpt-4o"
)

task = TaskSpec(
    num_episodes=20,
    horizon=2000,
    task="humanoid"
)
```

### Checkpoint & Resume

```python
from config.models import WorkflowState

# Save checkpoint
checkpoint_path = state.save_checkpoint("./checkpoints")

# Load checkpoint
checkpoint_data = load_json(checkpoint_path)
print(f"Resuming from iteration {checkpoint_data['iteration']}")
```

### Custom Logging

```python
import logging
from tools.utils import setup_logging

# Custom logger for components
logger = setup_logging("./logs", level="DEBUG")
logger.info("Starting custom process")
logger.debug("Debug details")
```

## 🐛 Troubleshooting

### "OPENAI_API_KEY not set"
```bash
export OPENAI_API_KEY="sk-..."
# or add to config/loop_config.yaml
```

### "Brax environment not found"
```python
# Valid Brax environments: walker2d, ant, humanoid, fetch, etc.
# Check: https://github.com/google/brax/tree/main/brax/envs
```

### "Config file not found"
```bash
# Ensure config files exist in agents/config/
ls agents/config/
# Should show: loop_config.yaml, task_spec.yaml, environment.yaml, exit_conditions.yaml
```

## 📖 Documentation

For detailed documentation, see:

- `EXECUTIVE_SUMMARY.md` - Overview and feasibility
- `IMPLEMENTATION_ROADMAP.md` - Step-by-step implementation guide
- `MISSING_PIECES.md` - Detailed component checklist
- `FRAMEWORK_MAPPING.md` - Architecture diagrams

## 🤖 Next Steps (Phase 2+)

The following components are ready to be implemented:

- [ ] **RewardDesignerAgent** - LLM-based reward generation
- [ ] **EvaluatorExecutor** - PPO training and evaluation
- [ ] **SelectorExecutor** - Winner selection and leaderboard update
- [ ] **ReflectorAgent** - Analysis and insights
- [ ] **ExitCheckerExecutor** - Termination logic
- [ ] **RewardLoopExecutor** - Main iteration orchestration
- [ ] **Workflow Builder** - Connect all components

Each component has detailed specifications in `IMPLEMENTATION_ROADMAP.md`.

## 📄 License

This project is part of the EUREKA research implementation with MAF.

## 👤 Author

Manas (Original EUREKA documentation authors: OpenAI Researchers)

## 📧 Support

For issues or questions, refer to:
- Microsoft Agent Framework: https://learn.microsoft.com/en-us/agent-framework/
- Brax: https://github.com/google/brax
- OpenAI API: https://platform.openai.com/docs
