"""
SetupExecutor - Initializes the EUREKA pipeline.

This executor runs once at the beginning to set up all necessary components
including loading configuration, initializing the environment, and creating
artifact directories.
"""

import logging
from datetime import datetime
from pathlib import Path
from typing import Optional

from config.settings import load_all_configs, validate_configs
from config.models import RunMetadata, WorkflowState
from tools.utils import init_run_dir, init_leaderboard, save_json, get_env_and_source

logger = logging.getLogger(__name__)


class SetupExecutor:
    """
    Initializes the EUREKA pipeline.
    
    Responsibilities:
    - Load all configuration files
    - Validate configuration
    - Initialize Brax environment
    - Create artifacts directory
    - Initialize leaderboard
    - Extract environment source code
    - Save run metadata
    - Generate baseline rollout (optional)
    
    Example:
        >>> executor = SetupExecutor(config_dir="./agents/config")
        >>> state = executor.execute()
        >>> print(f"Run ID: {state.run_metadata.run_id}")
        >>> print(f"Artifacts dir: {state.run_metadata.artifacts_dir}")
    """
    
    def __init__(self, config_dir: str = "./agents/config"):
        """
        Initialize the SetupExecutor.
        
        Args:
            config_dir: Directory containing configuration files
        """
        self.config_dir = config_dir
        self.logger = logging.getLogger(__name__)
    
    def execute(self) -> WorkflowState:
        """
        Execute setup process.
        
        Returns:
            WorkflowState object with initialized components
            
        Raises:
            ValueError: If configuration is invalid
            FileNotFoundError: If config files not found
            
        Example:
            >>> executor = SetupExecutor()
            >>> state = executor.execute()
            >>> assert state.environment is not None
            >>> assert len(state.artifacts) > 0
        """
        
        self.logger.info("=" * 70)
        self.logger.info("SETUP EXECUTOR - Initializing EUREKA Pipeline")
        self.logger.info("=" * 70)
        
        try:
            # Step 1: Load configuration
            self.logger.info("\n[1/8] Loading configuration files...")
            loop_cfg, task_spec, env_cfg, exit_cond = load_all_configs(self.config_dir)
            self.logger.info("✓ Configuration loaded")
            self.logger.info(f"  - Loop: {loop_cfg.max_iterations} iterations, {loop_cfg.num_candidates} candidates")
            self.logger.info(f"  - Task: {task_spec.task} ({task_spec.num_episodes} episodes)")
            self.logger.info(f"  - Environment: {env_cfg.name}")
            
            # Step 2: Validate configuration
            self.logger.info("\n[2/8] Validating configuration...")
            validate_configs(loop_cfg, task_spec, env_cfg)
            self.logger.info("✓ Configuration validation passed")
            
            # Step 3: Create run directory
            self.logger.info("\n[3/8] Creating run directory...")
            run_dir = init_run_dir()
            self.logger.info(f"✓ Run directory created: {run_dir}")
            
            # Step 4: Initialize leaderboard
            self.logger.info("\n[4/8] Initializing leaderboard...")
            leaderboard_path = init_leaderboard(run_dir)
            self.logger.info(f"✓ Leaderboard initialized: {leaderboard_path}")
            
            # Step 5: Create run metadata
            self.logger.info("\n[5/8] Creating run metadata...")
            run_id = datetime.now().strftime("%Y%m%d_%H%M%S")
            metadata = RunMetadata(
                run_id=run_id,
                timestamp=datetime.now(),
                loop_config=loop_cfg.dict(),
                task_spec=task_spec.dict(),
                environment_config=env_cfg.dict(),
                artifacts_dir=run_dir,
            )
            self.logger.info(f"✓ Run metadata created: {run_id}")
            
            # Step 6: Save run metadata
            self.logger.info("\n[6/8] Saving run metadata...")
            metadata_file = f"{run_dir}/run_metadata.json"
            metadata.save_json(metadata_file)
            self.logger.info(f"✓ Metadata saved to: {metadata_file}")
            
            # Step 7: Initialize Brax environment
            self.logger.info("\n[7/8] Initializing Brax environment...")
            try:
                env, env_source = get_env_and_source(env_cfg.name)
                self.logger.info(f"✓ Environment created: {type(env).__name__}")
                
                # Save environment source
                env_source_file = f"{run_dir}/environment_source.py"
                with open(env_source_file, 'w') as f:
                    f.write(env_source)
                self.logger.info(f"✓ Environment source saved: {env_source_file}")
                
            except Exception as e:
                self.logger.warning(f"⚠ Could not initialize Brax environment: {e}")
                self.logger.info("  (Continuing without real environment for testing)")
                env = None
            
            # Step 8: Create workflow state
            self.logger.info("\n[8/8] Creating workflow state...")
            state = WorkflowState(
                run_metadata=metadata,
                environment=env,
                current_iteration=1,
                leaderboard=[],
                artifacts={
                    "run_dir": run_dir,
                    "leaderboard": leaderboard_path,
                    "metadata": metadata_file,
                }
            )
            self.logger.info("✓ Workflow state created")
            
            # Summary
            self.logger.info("\n" + "=" * 70)
            self.logger.info("✓ SETUP COMPLETE")
            self.logger.info("=" * 70)
            self.logger.info(f"\nRun Details:")
            self.logger.info(f"  Run ID: {state.run_metadata.run_id}")
            self.logger.info(f"  Artifacts Directory: {state.run_metadata.artifacts_dir}")
            self.logger.info(f"  Leaderboard: {state.artifacts['leaderboard']}")
            self.logger.info(f"  Max Iterations: {loop_cfg.max_iterations}")
            self.logger.info(f"  Candidates per Iteration: {loop_cfg.num_candidates}")
            self.logger.info("\nReady to start reward learning loop!\n")
            
            return state
            
        except Exception as e:
            self.logger.error(f"✗ Setup failed: {e}", exc_info=True)
            raise


if __name__ == "__main__":
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Run setup
    executor = SetupExecutor(config_dir="./agents/config")
    state = executor.execute()
    
    # Print results
    print("\n" + "=" * 70)
    print("Setup Results:")
    print("=" * 70)
    print(f"Run ID: {state.run_metadata.run_id}")
    print(f"Artifacts Dir: {state.artifacts['run_dir']}")
    print(f"Current Iteration: {state.current_iteration}")
    print(f"Best Score: {state.get_best_score()}")
