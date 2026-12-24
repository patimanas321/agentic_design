"""EUREKA Pipeline Agents Package."""

__version__ = "0.1.0"
__author__ = "Manas"
__description__ = "EUREKA-like reward learning pipeline using Microsoft Agent Framework"

from config.settings import LoopConfig, TaskSpec, EnvironmentConfig
from config.models import WorkflowState, RunMetadata, LeaderboardEntry, CandidateResult

__all__ = [
    'LoopConfig',
    'TaskSpec',
    'EnvironmentConfig',
    'WorkflowState',
    'RunMetadata',
    'LeaderboardEntry',
    'CandidateResult',
]
