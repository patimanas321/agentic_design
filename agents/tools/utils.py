"""
Tools and utilities for the EUREKA pipeline.

Provides functions for environment management, file operations, and training.
"""

import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional, Tuple
import csv

logger = logging.getLogger(__name__)


# ============================================================================
# Filesystem Tools
# ============================================================================

def init_run_dir(base_dir: str = "./artifacts") -> str:
    """
    Create a timestamped run directory.
    
    Args:
        base_dir: Base directory for artifacts
        
    Returns:
        Path to created run directory
        
    Example:
        >>> run_dir = init_run_dir()
        >>> print(run_dir)
        ./artifacts/run_20231224_143022
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    run_dir = Path(base_dir) / f"run_{timestamp}"
    run_dir.mkdir(parents=True, exist_ok=True)
    
    # Create subdirectories
    (run_dir / "iterations").mkdir(exist_ok=True)
    (run_dir / "artifacts").mkdir(exist_ok=True)
    (run_dir / "logs").mkdir(exist_ok=True)
    (run_dir / "checkpoints").mkdir(exist_ok=True)
    
    logger.info(f"Created run directory: {run_dir}")
    return str(run_dir)


def init_leaderboard(run_dir: str) -> str:
    """
    Initialize leaderboard CSV file.
    
    Args:
        run_dir: Run directory path
        
    Returns:
        Path to leaderboard file
        
    Example:
        >>> leaderboard_path = init_leaderboard("./artifacts/run_20231224_143022")
        >>> with open(leaderboard_path) as f:
        ...     print(f.readline())
        iteration,winner_id,winner_score,all_scores,reflection,timestamp
    """
    leaderboard_path = Path(run_dir) / "leaderboard.csv"
    
    with open(leaderboard_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "iteration",
            "winner_id", 
            "winner_score",
            "all_scores",
            "reflection",
            "timestamp"
        ])
    
    logger.info(f"Initialized leaderboard: {leaderboard_path}")
    return str(leaderboard_path)


def save_json(data: Any, file_path: str) -> None:
    """
    Save data to JSON file.
    
    Args:
        data: Data to save
        file_path: Output file path
        
    Example:
        >>> data = {"key": "value", "timestamp": "2023-12-24"}
        >>> save_json(data, "./artifacts/metadata.json")
    """
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(path, "w") as f:
        json.dump(data, f, indent=2, default=str)
    
    logger.info(f"Saved JSON to {file_path}")


def load_json(file_path: str) -> Any:
    """
    Load data from JSON file.
    
    Args:
        file_path: Input file path
        
    Returns:
        Loaded data
        
    Example:
        >>> data = load_json("./artifacts/metadata.json")
        >>> print(data["key"])
        value
    """
    with open(file_path, "r") as f:
        data = json.load(f)
    
    logger.info(f"Loaded JSON from {file_path}")
    return data


def append_to_leaderboard(leaderboard_path: str, entry_dict: Dict[str, Any]) -> None:
    """
    Append entry to leaderboard CSV.
    
    Args:
        leaderboard_path: Path to leaderboard CSV
        entry_dict: Entry as dictionary with keys matching CSV headers
        
    Example:
        >>> entry = {
        ...     "iteration": 1,
        ...     "winner_id": 2,
        ...     "winner_score": 0.75,
        ...     "all_scores": "0.6|0.75|0.65|0.7",
        ...     "reflection": "Good improvement",
        ...     "timestamp": "2023-12-24T14:30:22.123456"
        ... }
        >>> append_to_leaderboard("./artifacts/run_xxx/leaderboard.csv", entry)
    """
    path = Path(leaderboard_path)
    
    with open(path, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "iteration", "winner_id", "winner_score", 
            "all_scores", "reflection", "timestamp"
        ])
        writer.writerow(entry_dict)
    
    logger.info(f"Appended entry to leaderboard for iteration {entry_dict['iteration']}")


# ============================================================================
# Brax Environment Tools
# ============================================================================

def get_env_and_source(env_name: str) -> Tuple[Any, str]:
    """
    Get Brax environment and extract its source code.
    
    Args:
        env_name: Name of environment (e.g., 'walker2d', 'ant', 'humanoid')
        
    Returns:
        Tuple of (environment object, environment source code as string)
        
    Raises:
        ImportError: If brax is not installed
        ValueError: If environment not found
        
    Example:
        >>> env, source = get_env_and_source('walker2d')
        >>> print(type(env))
        <class 'brax.envs.walker2d.Walker2d'>
        >>> print(source[:100])
        # Brax environment source code...
    """
    try:
        import brax
        from brax import envs
    except ImportError:
        raise ImportError("brax not installed. Install with: pip install brax")
    
    try:
        env = brax.make(env_name)
        logger.info(f"Created Brax environment: {env_name}")
    except Exception as e:
        raise ValueError(f"Failed to create environment '{env_name}': {e}")
    
    # Try to extract source code (simplified version)
    source = f"# Brax Environment: {env_name}\n"
    source += f"# Created at: {datetime.now()}\n"
    source += f"# Type: {type(env)}\n"
    
    if hasattr(env, '__doc__'):
        source += f"\n{env.__doc__}\n"
    
    logger.info(f"Extracted source for environment: {env_name}")
    return env, source


def execute_reward_code(code: str, env: Any) -> Callable:
    """
    Safely execute LLM-generated reward function code.
    
    Args:
        code: Python code string defining reward function
        env: Brax environment (for reference)
        
    Returns:
        Callable reward function
        
    Raises:
        ValueError: If code is unsafe or invalid
        
    Example:
        >>> code = '''
        ... def reward_fn(obs):
        ...     return obs.sum()
        ... '''
        >>> reward_fn = execute_reward_code(code, env)
        >>> reward = reward_fn(some_observation)
    """
    import ast
    
    # Validate code for safety
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        raise ValueError(f"Invalid Python syntax: {e}")
    
    # Check for dangerous patterns
    dangerous_names = {'__import__', 'exec', 'eval', 'compile', 'open', 'input'}
    
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and node.id in dangerous_names:
            raise ValueError(f"Dangerous function not allowed: {node.id}")
        if isinstance(node, ast.Attribute) and node.attr in dangerous_names:
            raise ValueError(f"Dangerous attribute not allowed: {node.attr}")
    
    # Execute code in safe namespace
    safe_globals = {
        '__builtins__': {
            'sum': sum,
            'len': len,
            'max': max,
            'min': min,
            'abs': abs,
        },
        'env': env,
    }
    
    safe_locals = {}
    
    try:
        exec(code, safe_globals, safe_locals)
    except Exception as e:
        raise ValueError(f"Error executing code: {e}")
    
    # Extract reward function
    if 'reward_fn' not in safe_locals:
        raise ValueError("Code must define a 'reward_fn' function")
    
    reward_fn = safe_locals['reward_fn']
    
    if not callable(reward_fn):
        raise ValueError("'reward_fn' must be callable")
    
    logger.info("Successfully created reward function from code")
    return reward_fn


# ============================================================================
# Logging and Monitoring Tools
# ============================================================================

def setup_logging(log_dir: str, level: str = "INFO") -> logging.Logger:
    """
    Setup logging for the pipeline.
    
    Args:
        log_dir: Directory for log files
        level: Logging level (DEBUG, INFO, WARNING, ERROR)
        
    Returns:
        Configured logger instance
        
    Example:
        >>> logger = setup_logging("./artifacts/run_xxx/logs", level="DEBUG")
        >>> logger.info("Pipeline started")
    """
    log_path = Path(log_dir) / f"pipeline_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    
    logger = logging.getLogger("eureka_pipeline")
    logger.setLevel(getattr(logging, level))
    
    # File handler
    file_handler = logging.FileHandler(log_path)
    file_handler.setLevel(getattr(logging, level))
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(getattr(logging, level))
    
    # Formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)
    
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    # Test run directory creation
    run_dir = init_run_dir()
    print(f"✓ Created run directory: {run_dir}")
    
    # Test leaderboard initialization
    leaderboard_path = init_leaderboard(run_dir)
    print(f"✓ Initialized leaderboard: {leaderboard_path}")
    
    # Test JSON save/load
    test_data = {"test": "data", "value": 42}
    save_json(test_data, f"{run_dir}/test.json")
    loaded = load_json(f"{run_dir}/test.json")
    print(f"✓ Saved and loaded JSON: {loaded}")
    
    # Test reward code execution
    test_code = """
def reward_fn(obs):
    '''Simple reward: sum of observations'''
    return obs.sum() if hasattr(obs, 'sum') else sum(obs)
"""
    
    try:
        reward_fn = execute_reward_code(test_code, None)
        result = reward_fn([1, 2, 3])
        print(f"✓ Executed reward function: result = {result}")
    except Exception as e:
        print(f"✗ Error: {e}")
