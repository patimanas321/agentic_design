#!/usr/bin/env python3
"""
Verify that the EUREKA pipeline is properly set up and all components are working.

Usage:
    python verify_setup.py           # Run all checks
    python verify_setup.py --verbose # Detailed output
"""

import sys
import os
from pathlib import Path
import argparse


def check_python_version():
    """Check Python version."""
    print("🔍 Checking Python version...")
    if sys.version_info >= (3, 8):
        print(f"✓ Python {sys.version_info.major}.{sys.version_info.minor} (OK)")
        return True
    else:
        print(f"✗ Python {sys.version_info.major}.{sys.version_info.minor} (Need 3.8+)")
        return False


def check_directory_structure():
    """Check if directory structure is correct."""
    print("\n🔍 Checking directory structure...")
    
    required_dirs = [
        "config",
        "tools",
        "executors",
        "workflow",
    ]
    
    all_ok = True
    for directory in required_dirs:
        if Path(directory).exists():
            print(f"✓ {directory}/ exists")
        else:
            print(f"✗ {directory}/ missing")
            all_ok = False
    
    return all_ok


def check_config_files():
    """Check if config files exist."""
    print("\n🔍 Checking configuration files...")
    
    required_files = [
        "config/loop_config.yaml",
        "config/task_spec.yaml",
        "config/environment.yaml",
        "config/exit_conditions.yaml",
    ]
    
    all_ok = True
    for file in required_files:
        if Path(file).exists():
            print(f"✓ {file} exists")
        else:
            print(f"✗ {file} missing")
            all_ok = False
    
    return all_ok


def check_python_files():
    """Check if all Python files exist."""
    print("\n🔍 Checking Python files...")
    
    required_files = [
        "main.py",
        "config/__init__.py",
        "config/settings.py",
        "config/models.py",
        "tools/__init__.py",
        "tools/utils.py",
        "executors/__init__.py",
        "executors/setup.py",
    ]
    
    all_ok = True
    for file in required_files:
        if Path(file).exists():
            print(f"✓ {file} exists")
        else:
            print(f"✗ {file} missing")
            all_ok = False
    
    return all_ok


def check_imports():
    """Check if all imports work."""
    print("\n🔍 Checking imports...")
    
    checks = [
        ("sys", None),
        ("os", None),
        ("json", None),
        ("yaml", "pyyaml"),
        ("pydantic", "pydantic"),
        ("pathlib", None),
        ("config.settings", None),
        ("config.models", None),
        ("tools.utils", None),
        ("executors.setup", None),
    ]
    
    all_ok = True
    for module, pip_name in checks:
        try:
            __import__(module)
            print(f"✓ {module} (OK)")
        except ImportError as e:
            pip_name = pip_name or module.split('.')[0]
            print(f"✗ {module} (Missing - install with: pip install {pip_name})")
            all_ok = False
    
    return all_ok


def check_config_loading():
    """Test configuration loading."""
    print("\n🔍 Testing configuration loading...")
    
    try:
        from config.settings import load_loop_config, load_task_spec, load_environment_config
        
        # Try loading configs
        loop_cfg = load_loop_config("config/loop_config.yaml")
        print(f"✓ LoopConfig loaded (max_iterations={loop_cfg.max_iterations})")
        
        task_spec = load_task_spec("config/task_spec.yaml")
        print(f"✓ TaskSpec loaded (task={task_spec.task})")
        
        env_cfg = load_environment_config("config/environment.yaml")
        print(f"✓ EnvironmentConfig loaded (env={env_cfg.name})")
        
        return True
    except Exception as e:
        print(f"✗ Configuration loading failed: {e}")
        return False


def check_data_models():
    """Test data models."""
    print("\n🔍 Testing data models...")
    
    try:
        from config.models import (
            RunMetadata, CandidateResult, LeaderboardEntry, WorkflowState
        )
        from datetime import datetime
        
        # Create test instances
        metadata = RunMetadata(
            run_id="test",
            timestamp=datetime.now(),
            loop_config={},
            task_spec={},
            environment_config={},
            artifacts_dir=".",
        )
        print(f"✓ RunMetadata created")
        
        entry = LeaderboardEntry(
            iteration=1,
            winner_id=0,
            winner_score=0.5,
            all_scores=[0.5],
        )
        print(f"✓ LeaderboardEntry created")
        
        return True
    except Exception as e:
        print(f"✗ Data models failed: {e}")
        return False


def check_tools():
    """Test utility tools."""
    print("\n🔍 Testing utility tools...")
    
    try:
        from tools.utils import init_run_dir, save_json, load_json
        import tempfile
        import json
        
        # Test file operations
        with tempfile.TemporaryDirectory() as tmpdir:
            # Test init_run_dir
            run_dir = init_run_dir(tmpdir)
            print(f"✓ init_run_dir() works")
            
            # Test save/load JSON
            test_data = {"key": "value"}
            test_file = Path(run_dir) / "test.json"
            save_json(test_data, str(test_file))
            loaded = load_json(str(test_file))
            assert loaded == test_data
            print(f"✓ save_json/load_json works")
        
        return True
    except Exception as e:
        print(f"✗ Tools test failed: {e}")
        return False


def check_setup_executor():
    """Test SetupExecutor."""
    print("\n🔍 Testing SetupExecutor...")
    
    try:
        from executors.setup import SetupExecutor
        
        # Create executor (don't run, just check instantiation)
        executor = SetupExecutor(config_dir="config")
        print(f"✓ SetupExecutor can be instantiated")
        
        return True
    except Exception as e:
        print(f"✗ SetupExecutor test failed: {e}")
        return False


def print_summary(results):
    """Print summary of checks."""
    print("\n" + "=" * 70)
    
    passed = sum(results.values())
    total = len(results)
    
    if passed == total:
        print(f"✅ ALL CHECKS PASSED ({passed}/{total})")
        print("=" * 70)
        print("\n🚀 You're ready to run the EUREKA pipeline!")
        print("\nQuick start:")
        print("  1. python main.py --dry-run          (Test setup)")
        print("  2. python main.py                     (Run full pipeline)")
        print("\nFor more details, see: QUICKSTART.md")
        return True
    else:
        print(f"⚠️  SOME CHECKS FAILED ({passed}/{total})")
        print("=" * 70)
        print("\nFailing checks:")
        for check, result in results.items():
            if not result:
                print(f"  - {check}")
        print("\nFix the above issues and re-run this script.")
        return False


def main():
    """Run all checks."""
    parser = argparse.ArgumentParser(description="Verify EUREKA pipeline setup")
    parser.add_argument("--verbose", action="store_true", help="Verbose output")
    args = parser.parse_args()
    
    print("=" * 70)
    print("🔧 EUREKA Pipeline - Setup Verification")
    print("=" * 70)
    
    # Change to agents directory if needed
    if Path("config").exists():
        os.chdir(Path(__file__).parent)
    
    results = {
        "Python Version": check_python_version(),
        "Directory Structure": check_directory_structure(),
        "Config Files": check_config_files(),
        "Python Files": check_python_files(),
        "Module Imports": check_imports(),
        "Configuration Loading": check_config_loading(),
        "Data Models": check_data_models(),
        "Tools": check_tools(),
        "SetupExecutor": check_setup_executor(),
    }
    
    success = print_summary(results)
    
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
