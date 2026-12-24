"""
Data models for the EUREKA pipeline.

Defines all data structures used throughout the workflow.
"""

from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple
import json
from pathlib import Path


@dataclass
class RunMetadata:
    """Metadata about a pipeline run."""
    
    run_id: str
    timestamp: datetime
    loop_config: Dict[str, Any]
    task_spec: Dict[str, Any]
    environment_config: Dict[str, Any]
    artifacts_dir: str
    baseline_rollout_path: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary, handling datetime."""
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        return data
    
    def save_json(self, file_path: str) -> None:
        """Save metadata to JSON file."""
        path = Path(file_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, 'w') as f:
            json.dump(self.to_dict(), f, indent=2)


@dataclass
class CandidateResult:
    """Result of evaluating a single reward function candidate."""
    
    candidate_id: int
    iteration: int
    reward_code: str
    evaluation_score: float
    training_steps: int
    timestamp: datetime
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        return data


@dataclass
class LeaderboardEntry:
    """Entry in the iteration leaderboard."""
    
    iteration: int
    winner_id: int
    winner_score: float
    all_scores: List[float]
    reflection: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        return data
    
    def to_csv_row(self) -> str:
        """Convert to CSV row string."""
        scores_str = "|".join(str(s) for s in self.all_scores)
        reflection = (self.reflection or "").replace(",", ";").replace("\n", " ")
        return (
            f"{self.iteration},"
            f"{self.winner_id},"
            f"{self.winner_score},"
            f'"{scores_str}",'
            f'"{reflection}",'
            f"{self.timestamp.isoformat()}"
        )


@dataclass
class WorkflowState:
    """Complete state of the workflow at any point."""
    
    run_metadata: RunMetadata
    environment: Any  # Brax Env object
    current_iteration: int
    leaderboard: List[LeaderboardEntry] = field(default_factory=list)
    artifacts: Dict[str, str] = field(default_factory=dict)
    exit_reason: Optional[str] = None
    start_time: datetime = field(default_factory=datetime.now)
    
    def get_best_score(self) -> Optional[float]:
        """Get the best score achieved so far."""
        if not self.leaderboard:
            return None
        return max(entry.winner_score for entry in self.leaderboard)
    
    def get_improvement(self, window: int = 3) -> Optional[float]:
        """Get score improvement over last N iterations."""
        if len(self.leaderboard) < 2:
            return None
        
        recent = self.leaderboard[-window:]
        if len(recent) < 2:
            return None
        
        return recent[-1].winner_score - recent[0].winner_score
    
    def save_checkpoint(self, checkpoint_dir: str) -> str:
        """
        Save workflow state to checkpoint.
        
        Args:
            checkpoint_dir: Directory to save checkpoint
            
        Returns:
            Path to saved checkpoint
        """
        checkpoint_dir = Path(checkpoint_dir)
        checkpoint_dir.mkdir(parents=True, exist_ok=True)
        
        checkpoint_path = checkpoint_dir / f"checkpoint_iter_{self.current_iteration}.json"
        
        data = {
            'iteration': self.current_iteration,
            'timestamp': datetime.now().isoformat(),
            'best_score': self.get_best_score(),
            'leaderboard_size': len(self.leaderboard),
            'exit_reason': self.exit_reason,
            'artifacts': self.artifacts,
        }
        
        with open(checkpoint_path, 'w') as f:
            json.dump(data, f, indent=2)
        
        return str(checkpoint_path)


@dataclass
class EvaluationResult:
    """Result of policy evaluation."""
    
    policy_name: str
    score: float
    episodes: int
    horizon: int
    timestamp: datetime = field(default_factory=datetime.now)
    details: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        return data


if __name__ == "__main__":
    # Test data models
    metadata = RunMetadata(
        run_id="test_run_001",
        timestamp=datetime.now(),
        loop_config={"max_iterations": 10},
        task_spec={"task": "walker2d"},
        environment_config={"name": "walker2d"},
        artifacts_dir="./artifacts",
    )
    
    print("✓ RunMetadata created")
    print(json.dumps(metadata.to_dict(), indent=2, default=str))
    
    # Create leaderboard entries
    entry = LeaderboardEntry(
        iteration=1,
        winner_id=2,
        winner_score=0.75,
        all_scores=[0.6, 0.75, 0.65, 0.7],
        reflection="Policy improved movement speed",
    )
    
    print("\n✓ LeaderboardEntry created")
    print(entry.to_csv_row())
