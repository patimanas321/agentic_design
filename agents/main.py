"""
Main entry point for the EUREKA pipeline with MAF.

This script orchestrates the entire reward learning pipeline:
1. Setup (initialize environment, config, artifacts)
2. Reward Loop (iterate K times generating and evaluating rewards)
3. Output (generate final report)

Usage:
    python main.py                    # Use default config in agents/config
    python main.py --config my_config # Use custom config directory
"""

import sys
import os
import logging
import argparse
from pathlib import Path
from datetime import datetime

# Add agents directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'agents'))

from config.settings import load_all_configs
from config.models import WorkflowState
from executors.setup import SetupExecutor
from tools.utils import setup_logging


def setup_logging_handler(log_dir: str, level: str = "INFO"):
    """Setup logging for the entire pipeline."""
    log_dir = Path(log_dir)
    log_dir.mkdir(parents=True, exist_ok=True)
    
    logger = logging.getLogger()
    logger.setLevel(getattr(logging, level))
    
    # File handler
    log_file = log_dir / f"pipeline_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    file_handler = logging.FileHandler(log_file)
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
    
    # Remove existing handlers
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
    
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger


def main():
    """
    Main entry point for the EUREKA pipeline.
    
    Example:
        >>> python main.py                    # Use default config
        >>> python main.py --config ./configs # Use custom config dir
        >>> python main.py --debug            # Enable debug logging
    """
    
    # Parse arguments
    parser = argparse.ArgumentParser(
        description="EUREKA Reward Learning Pipeline with Microsoft Agent Framework"
    )
    parser.add_argument(
        "--config",
        type=str,
        default="./agents/config",
        help="Path to configuration directory"
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug logging"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Run setup only (no training)"
    )
    
    args = parser.parse_args()
    
    # Setup logging
    log_level = "DEBUG" if args.debug else "INFO"
    logger = setup_logging_handler(
        log_dir="./logs",
        level=log_level
    )
    
    logger.info("=" * 80)
    logger.info("🚀 EUREKA PIPELINE WITH MICROSOFT AGENT FRAMEWORK")
    logger.info("=" * 80)
    logger.info(f"\nConfiguration Directory: {args.config}")
    logger.info(f"Dry Run Mode: {'ON' if args.dry_run else 'OFF'}")
    logger.info(f"Debug Mode: {'ON' if args.debug else 'OFF'}")
    
    try:
        # Step 1: Setup Phase
        logger.info("\n" + "=" * 80)
        logger.info("PHASE 1: SETUP")
        logger.info("=" * 80)
        
        setup_executor = SetupExecutor(config_dir=args.config)
        workflow_state = setup_executor.execute()
        
        # Step 2: Check if we should continue
        if args.dry_run:
            logger.info("\n" + "=" * 80)
            logger.info("DRY RUN COMPLETE - Setup successful, skipping training loop")
            logger.info("=" * 80)
            logger.info(f"\nTo run full pipeline, execute: python main.py --config {args.config}")
            return 0
        
        # Step 3: Reward Loop Phase (placeholder)
        logger.info("\n" + "=" * 80)
        logger.info("PHASE 2: REWARD LEARNING LOOP")
        logger.info("=" * 80)
        
        loop_config = workflow_state.run_metadata.loop_config
        max_iterations = loop_config['max_iterations']
        
        logger.info(f"\nStarting reward learning loop...")
        logger.info(f"Maximum iterations: {max_iterations}")
        logger.info(f"Candidates per iteration: {loop_config['num_candidates']}")
        
        for iteration in range(1, max_iterations + 1):
            logger.info(f"\n--- Iteration {iteration}/{max_iterations} ---")
            
            # TODO: Implement actual loop executors here
            # 1. RewardDesignerAgent - Generate candidates
            # 2. EvaluatorExecutor - Train and score
            # 3. SelectorExecutor - Pick winner
            # 4. ReflectorAgent - Analyze
            # 5. ExitCheckerExecutor - Check termination
            
            logger.info(f"✓ Iteration {iteration} complete (placeholder)")
            
            # For now, just log that we would continue
            if iteration == max_iterations:
                logger.info(f"\n✓ Reached maximum iterations ({max_iterations})")
                break
        
        # Step 4: Output Phase
        logger.info("\n" + "=" * 80)
        logger.info("PHASE 3: OUTPUT & REPORTING")
        logger.info("=" * 80)
        
        logger.info(f"\nFinal Results:")
        logger.info(f"  Run ID: {workflow_state.run_metadata.run_id}")
        logger.info(f"  Artifacts Directory: {workflow_state.run_metadata.artifacts_dir}")
        logger.info(f"  Iterations Completed: {workflow_state.current_iteration}")
        logger.info(f"  Best Score: {workflow_state.get_best_score()}")
        logger.info(f"  Exit Reason: {workflow_state.exit_reason or 'Not set'}")
        
        logger.info("\n" + "=" * 80)
        logger.info("✓ PIPELINE COMPLETE")
        logger.info("=" * 80)
        logger.info(f"\nArtifacts saved to: {workflow_state.run_metadata.artifacts_dir}")
        logger.info(f"Check leaderboard: {workflow_state.artifacts.get('leaderboard', 'N/A')}")
        logger.info(f"Full logs: ./logs/\n")
        
        return 0
        
    except KeyboardInterrupt:
        logger.error("\n✗ Pipeline interrupted by user")
        return 1
        
    except Exception as e:
        logger.error(f"\n✗ Pipeline failed: {e}", exc_info=True)
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
