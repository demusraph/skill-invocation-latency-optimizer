"""
SILO: Skill Invocation Latency Optimizer
A high-throughput middleware for multi-agent skill orchestration.
"""

__version__ = "0.1.0"

from .models import SkillRequest, ExecutionResult, PriorityLevel
from .core import DependencyGraph, PriorityScheduler

__all__ = ["SkillRequest", "ExecutionResult", "PriorityLevel", "DependencyGraph", "PriorityScheduler"]