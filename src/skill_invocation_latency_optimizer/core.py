import asyncio
import heapq
import time
from typing import Dict, List, Set, Optional
from .models import SkillRequest, PriorityLevel

class DependencyGraph:
    """JIT Dependency Graph for skill chain validation."""
    def __init__(self):
        self.adj: Dict[str, Set[str]] = {}
        self.in_degree: Dict[str, int] = {}

    def add_skill(self, skill_id: str, dependencies: List[str]):
        self.adj[skill_id] = set(dependencies)
        self.in_degree[skill_id] = len(dependencies)
        for dep in dependencies:
            if dep not in self.adj:
                self.adj[dep] = set()
                self.in_degree[dep] = 0

    def is_acyclic(self) -> bool:
        # Kahn's algorithm for cycle detection
        in_degree = self.in_degree.copy()
        queue = [u for u in self.adj if in_degree[u] == 0]
        count = 0
        while queue:
            u = queue.pop(0)
            count += 1
            for v in self.adj:
                if u in self.adj[v]:
                    in_degree[v] -= 1
                    if in_degree[v] == 0:
                        queue.append(v)
        return count == len(self.adj)

class PriorityScheduler:
    """Dynamic priority-based task interleaving scheduler."""
    def __init__(self):
        self._queue: List[tuple] = []
        self._lock = asyncio.Lock()

    async def schedule(self, request: SkillRequest):
        async with self._lock:
            # Priority inversion: Higher priority = lower value in min-heap
            # We use negative priority to simulate max-heap behavior
            priority_score = -int(request.priority)
            timestamp = request.created_at
            heapq.heappush(self._queue, (priority_score, timestamp, request))

    async def pop_next(self) -> Optional[SkillRequest]:
        async with self._lock:
            if not self._queue:
                return None
            _, _, request = heapq.heappop(self._queue)
            return request

    def __len__(self):
        return len(self._queue)