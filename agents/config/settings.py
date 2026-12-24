"""
Configuration management for EUREKA pipeline with MAF.

This module handles loading and validating configuration from YAML files.
"""

from pathlib import Path
from typing import Any, Dict, Tuple
from dataclasses import dataclass, asdict
import yaml
from pydantic import BaseModel, Field, validator
import logging

logger = logging.getLogger(__name__)


# ============================================================================
# Pydantic Models for Configuration
# ============================================================================

class LoopConfig(BaseModel):
    """Configuration for the reward learning loop."""
    
    max_iterations: int = Field(default=10, ge=1, description="Maximum iterations")
    initial_seed: int = Field(default=42, ge=0, description="Random seed")
    num_candidates: int = Field(default=4, ge=1, description="Reward candidates per iteration")
    training_steps_per_candidate: int = Field(default=1000, ge=1, description="PPO training steps")
    openai_model: str = Field(default="gpt-4o-mini", description="OpenAI model to use")
    openai_api_key: str = Field(default="", description="OpenAI API key (from env if empty)")
    
    class Config:
        env_file = ".env"
        case_sensitive = False
    
    @validator('openai_api_key', pre=True, always=True)
    def load_api_key(cls, v):
        """Load API key from environment if not provided."""
        if not v:
            import os
            v = os.getenv("OPENAI_API_KEY", "")
        return v


class TaskSpec(BaseModel):
    """Specification for evaluation task."""
    
    num_episodes: int = Field(default=10, ge=1, description="Episodes for evaluation")
    horizon: int = Field(default=1000, ge=1, description="Max steps per episode")
    task: str = Field(default="walker2d", description="Brax environment name")
    
    class Config:
        case_sensitive = False


class EnvironmentConfig(BaseModel):
    """Configuration for Brax environment."""
    
    name: str = Field(default="walker2d", description="Environment name")
    backend: str = Field(default="positional", description="Brax backend")
    
    class Config:
        case_sensitive = False


class ExitConditions(BaseModel):
    """Exit conditions for the loop."""
    
    target_score: float = Field(default=0.9, description="Target score threshold")
    convergence_window: int = Field(default=3, description="Iterations to check convergence")
    convergence_threshold: float = Field(default=0.01, description="Min improvement for convergence")
    max_time_hours: float = Field(default=24.0, description="Max runtime in hours")
    
    class Config:
        case_sensitive = False


# ============================================================================
# Configuration Loading Functions
# ============================================================================

def load_yaml_config(config_path: str) -> Dict[str, Any]:
    """
    Load configuration from YAML file.
    
    Args:
        config_path: Path to YAML config file
        
    Returns:
        Dictionary of configuration data
        
    Raises:
        FileNotFoundError: If config file doesn't exist
        yaml.YAMLError: If YAML is malformed
    """
    path = Path(config_path)
    
    if not path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")
    
    with open(path, 'r') as f:
        config = yaml.safe_load(f)
    
    logger.info(f"Loaded config from {config_path}")
    return config or {}


def load_loop_config(config_path: str = "configs/loop_config.yaml") -> LoopConfig:
    """Load and validate loop configuration."""
    data = load_yaml_config(config_path)
    return LoopConfig(**data)


def load_task_spec(config_path: str = "configs/task_spec.yaml") -> TaskSpec:
    """Load and validate task specification."""
    data = load_yaml_config(config_path)
    return TaskSpec(**data)


def load_environment_config(config_path: str = "configs/environment.yaml") -> EnvironmentConfig:
    """Load and validate environment configuration."""
    data = load_yaml_config(config_path)
    return EnvironmentConfig(**data)


def load_exit_conditions(config_path: str = "configs/exit_conditions.yaml") -> ExitConditions:
    """Load and validate exit conditions."""
    try:
        data = load_yaml_config(config_path)
        return ExitConditions(**data)
    except FileNotFoundError:
        logger.warning(f"Exit conditions file not found, using defaults")
        return ExitConditions()


def load_all_configs(
    config_dir: str = "configs"
) -> Tuple[LoopConfig, TaskSpec, EnvironmentConfig, ExitConditions]:
    """
    Load all configuration files.
    
    Args:
        config_dir: Directory containing config files
        
    Returns:
        Tuple of (LoopConfig, TaskSpec, EnvironmentConfig, ExitConditions)
    """
    return (
        load_loop_config(f"{config_dir}/loop_config.yaml"),
        load_task_spec(f"{config_dir}/task_spec.yaml"),
        load_environment_config(f"{config_dir}/environment.yaml"),
        load_exit_conditions(f"{config_dir}/exit_conditions.yaml"),
    )


# ============================================================================
# Configuration Validation
# ============================================================================

def validate_configs(
    loop_cfg: LoopConfig,
    task_spec: TaskSpec,
    env_cfg: EnvironmentConfig
) -> bool:
    """
    Validate configuration consistency.
    
    Args:
        loop_cfg: Loop configuration
        task_spec: Task specification
        env_cfg: Environment configuration
        
    Returns:
        True if valid, raises exception otherwise
        
    Raises:
        ValueError: If configuration is invalid
    """
    
    # Check required fields
    if not loop_cfg.openai_api_key:
        raise ValueError("OPENAI_API_KEY not set. Set via env var or config file.")
    
    if loop_cfg.num_candidates < 1:
        raise ValueError("num_candidates must be >= 1")
    
    if loop_cfg.training_steps_per_candidate < 1:
        raise ValueError("training_steps_per_candidate must be >= 1")
    
    if task_spec.num_episodes < 1:
        raise ValueError("num_episodes must be >= 1")
    
    if task_spec.horizon < 1:
        raise ValueError("horizon must be >= 1")
    
    if not env_cfg.name:
        raise ValueError("environment name must be specified")
    
    logger.info("✓ Configuration validation passed")
    return True


if __name__ == "__main__":
    # Test configuration loading
    logging.basicConfig(level=logging.INFO)
    
    try:
        loop_cfg = load_loop_config("configs/loop_config.yaml")
        task_spec = load_task_spec("configs/task_spec.yaml")
        env_cfg = load_environment_config("configs/environment.yaml")
        
        print("✓ All configurations loaded successfully")
        print(f"Loop: {loop_cfg}")
        print(f"Task: {task_spec}")
        print(f"Env: {env_cfg}")
        
    except FileNotFoundError as e:
        print(f"Config file not found. Please create config files first.")
        print(f"Error: {e}")
