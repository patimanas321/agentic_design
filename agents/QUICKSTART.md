# 🚀 Quick Start Guide - EUREKA Pipeline

Get the EUREKA pipeline running in **5 minutes** on your local system.

## ⚡ Prerequisites

- Python 3.8+
- pip
- OpenAI API key (optional for first test run)

## 📦 Step 1: Install

```bash
# Navigate to agents directory
cd /Users/manas/sandbox/agentic_design/agents

# Install dependencies
pip install -r requirements.txt
```

> **Note**: First install may take 2-3 minutes due to JAX compilation.

## 🔑 Step 2: Configure (Optional)

For LLM-based reward generation, set your OpenAI API key:

```bash
# Option A: Environment variable
export OPENAI_API_KEY="sk-your-key-here"

# Option B: .env file in agents directory
echo "OPENAI_API_KEY=sk-your-key-here" > .env

# Option C: Edit config file
nano config/loop_config.yaml  # Uncomment and add openai_api_key
```

## ▶️ Step 3: Run Setup Only (Test)

```bash
# Run setup phase only (no training, fastest test)
python main.py --dry-run

# Expected output:
# ✓ Configuration loaded
# ✓ Run directory created
# ✓ Environment initialized
# ✓ SETUP COMPLETE
```

This takes ~30 seconds and verifies everything is working.

## ▶️ Step 4: Run Full Pipeline

```bash
# Run complete pipeline (setup + loop + output)
python main.py

# Or with debug logging
python main.py --debug

# Or with custom config
python main.py --config /path/to/custom/config
```

## 📊 Check Results

Artifacts are saved to `./artifacts/run_YYYYMMDD_HHMMSS/`:

```bash
# View leaderboard
cat artifacts/run_20231224_143022/leaderboard.csv

# View logs
tail -f logs/pipeline_*.log

# View metadata
cat artifacts/run_20231224_143022/run_metadata.json
```

## 🧪 Test Individual Components

### Test 1: Configuration Loading

```bash
python -c "
from config.settings import load_all_configs
loop, task, env, exit_cond = load_all_configs('./config')
print('✓ Config loaded successfully')
print(f'Max iterations: {loop.max_iterations}')
print(f'Environment: {env.name}')
"
```

**Expected output:**
```
✓ Config loaded successfully
Max iterations: 10
Environment: walker2d
```

### Test 2: Setup Executor

```bash
python -c "
from executors.setup import SetupExecutor
executor = SetupExecutor(config_dir='./config')
state = executor.execute()
print(f'✓ Setup complete')
print(f'Run ID: {state.run_metadata.run_id}')
"
```

**Expected output:**
```
✓ Setup complete
Run ID: 20231224_143022
```

### Test 3: Utilities

```bash
python -c "
from tools.utils import init_run_dir, save_json, load_json
run_dir = init_run_dir()
save_json({'test': 'data'}, f'{run_dir}/test.json')
data = load_json(f'{run_dir}/test.json')
print(f'✓ File I/O working')
print(f'Loaded: {data}')
"
```

**Expected output:**
```
✓ File I/O working
Loaded: {'test': 'data'}
```

### Test 4: Reward Code Execution

```bash
python -c "
from tools.utils import execute_reward_code

code = '''
def reward_fn(obs):
    return obs.sum() if hasattr(obs, 'sum') else sum(obs)
'''

reward_fn = execute_reward_code(code, None)
result = reward_fn([1, 2, 3])
print(f'✓ Reward code executed')
print(f'Result: {result}')
"
```

**Expected output:**
```
✓ Reward code executed
Result: 6
```

## 🎯 Configuration Quick Reference

Edit `config/loop_config.yaml`:

```yaml
# How many times to iterate
max_iterations: 10

# How many reward candidates per iteration
num_candidates: 4

# PPO training steps per candidate (increase for better quality)
training_steps_per_candidate: 1000

# Which OpenAI model to use
openai_model: "gpt-4o-mini"  # Fast & cheap
# openai_model: "gpt-4o"     # Better quality
# openai_model: "gpt-4-turbo" # Most capable
```

Edit `config/task_spec.yaml`:

```yaml
# Brax environment to use
task: "walker2d"  # Options: walker2d, ant, humanoid, fetch, etc.

# Episodes for evaluation
num_episodes: 10

# Max steps per episode
horizon: 1000
```

## 📈 Expected Results

After running `python main.py --dry-run`:

```
Run Details:
  Run ID: 20231224_143022
  Artifacts Directory: ./artifacts/run_20231224_143022
  Leaderboard: ./artifacts/run_20231224_143022/leaderboard.csv
  Max Iterations: 10
  Candidates per Iteration: 4

Ready to start reward learning loop!
```

## 🔍 Debugging

Enable debug logging for more details:

```bash
python main.py --debug

# Or set log level in code
import logging
logging.basicConfig(level=logging.DEBUG)
```

Check logs:

```bash
# View latest log
tail -f logs/pipeline_*.log

# View specific log
cat logs/pipeline_20231224_143022.log
```

## ⚡ Performance Tips

### Fast Test (< 1 minute)
```bash
python main.py --dry-run
```

### Quick Loop Test (5-10 minutes)
```yaml
# config/loop_config.yaml
max_iterations: 2
num_candidates: 2
training_steps_per_candidate: 100
```

### Production (1-2 hours)
```yaml
# config/loop_config.yaml
max_iterations: 20
num_candidates: 4
training_steps_per_candidate: 5000
```

## 🆘 Common Issues

### Issue: "No module named 'config'"
**Solution**: Make sure you're in the `agents` directory:
```bash
cd /Users/manas/sandbox/agentic_design/agents
python main.py
```

### Issue: "OPENAI_API_KEY not set"
**Solution**: Set the environment variable:
```bash
export OPENAI_API_KEY="sk-..."
python main.py
```

### Issue: "Failed to create environment"
**Solution**: Brax may need JAX. Try:
```bash
pip install jax jaxlib --upgrade
```

### Issue: "ModuleNotFoundError: No module named 'brax'"
**Solution**: Install brax:
```bash
pip install brax
```

## 📚 Next Steps

1. ✅ Run `python main.py --dry-run` (verify setup works)
2. ✅ Customize `config/*.yaml` files
3. ✅ Run `python main.py` (run full pipeline)
4. ✅ Check artifacts in `./artifacts/`
5. ✅ Implement Phase 2 (RewardDesignerAgent, EvaluatorExecutor, etc.)

## 🎓 Learning Resources

- **Configuration**: See `config/settings.py` and `config/models.py`
- **Tools**: See `tools/utils.py` for all available functions
- **Executors**: See `executors/setup.py` for executor pattern
- **MAF Integration**: See `IMPLEMENTATION_ROADMAP.md`

## ✨ What's Included

✅ Configuration system (YAML + Pydantic)
✅ Data models and state management
✅ File I/O and artifact management
✅ Brax environment integration
✅ Logging and monitoring
✅ Setup executor (fully implemented)
✅ Main entry point with CLI

## 🚀 Next Phase (Ready to Implement)

- [ ] RewardDesignerAgent - Generate reward functions
- [ ] EvaluatorExecutor - Train and evaluate
- [ ] SelectorExecutor - Pick winner
- [ ] ReflectorAgent - Analyze results
- [ ] ExitCheckerExecutor - Check termination
- [ ] RewardLoopExecutor - Main loop orchestration

Each component has detailed specifications in `IMPLEMENTATION_ROADMAP.md`.

---

**You're ready to run! Start with:**

```bash
cd /Users/manas/sandbox/agentic_design/agents
python main.py --dry-run
```

🎉 Happy experimenting!
