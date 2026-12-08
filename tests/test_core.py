import unittest
import asyncio
import time
from typing import List
from src.skill_invocation_latency_optimizer.models import SkillRequest, PriorityLevel
from src.skill_invocation_latency_optimizer.core import DependencyGraph, PriorityScheduler

class TestCoreLogic(unittest.TestCase):

    def setUp(self):
        self.graph = DependencyGraph()
        self.scheduler = PriorityScheduler()

    def test_dependency_graph_acyclic_detection(self):
        """Verify that a valid DAG returns True for is_acyclic."""
        self.graph.add_skill("A", [])
        self.graph.add_skill("B", ["A"])
        self.graph.add_skill("C", ["B"])
        self.assertTrue(self.graph.is_acyclic())

    def test_dependency_graph_cycle_detection(self):
        """Verify that a cyclic graph returns False for is_acyclic."""
        self.graph.add_skill("A", ["C"])
        self.graph.add_skill("B", ["A"])
        self.graph.add_skill("C", ["B"])
        self.assertFalse(self.graph.is_acyclic())

    def test_dependency_graph_complex_structure(self):
        """Verify complex DAG structure handling."""
        self.graph.add_skill("root", [])
        self.graph.add_skill("child1", ["root"])
        self.graph.add_skill("child2", ["root"])
        self.graph.add_skill("leaf", ["child1", "child2"])
        self.assertTrue(self.graph.is_acyclic())

    def test_scheduler_priority_ordering(self):
        """Verify that higher priority tasks are popped before lower priority tasks."""
        async def run():
            req_low = SkillRequest(skill_name="low", priority=PriorityLevel.LOW, deadline_ms=100.0)
            req_high = SkillRequest(skill_name="high", priority=PriorityLevel.CRITICAL, deadline_ms=100.0)
            
            await self.scheduler.schedule(req_low)
            await self.scheduler.schedule(req_high)
            
            popped = await self.scheduler.pop_next()
            self.assertEqual(popped.priority, PriorityLevel.CRITICAL)
            
            popped_next = await self.scheduler.pop_next()
            self.assertEqual(popped_next.priority, PriorityLevel.LOW)
        
        asyncio.run(run())

    def test_scheduler_fifo_for_same_priority(self):
        """Verify that tasks with same priority are processed in FIFO order based on timestamp."""
        async def run():
            t1 = time.time()
            req1 = SkillRequest(skill_name="first", priority=PriorityLevel.MEDIUM, deadline_ms=100.0, created_at=t1)
            req2 = SkillRequest(skill_name="second", priority=PriorityLevel.MEDIUM, deadline_ms=100.0, created_at=t1 + 0.1)
            
            await self.scheduler.schedule(req1)
            await self.scheduler.schedule(req2)
            
            p1 = await self.scheduler.pop_next()
            p2 = await self.scheduler.pop_next()
            
            self.assertEqual(p1.skill_name, "first")
            self.assertEqual(p2.skill_name, "second")
        
        asyncio.run(run())

    def test_scheduler_empty_pop(self):
        """Verify that popping from an empty scheduler returns None."""
        async def run():
            result = await self.scheduler.pop_next()
            self.assertIsNone(result)
        
        asyncio.run(run())

    def test_skill_request_immutability(self):
        """Verify that SkillRequest is frozen (immutable)."""
        req = SkillRequest(skill_name="test", deadline_ms=10.0)
        with self.assertRaises(Exception):
            req.skill_name = "modified"

    def test_scheduler_length(self):
        """Verify that __len__ correctly tracks queue size."""
        async def run():
            req = SkillRequest(skill_name="test", deadline_ms=10.0)
            await self.scheduler.schedule(req)
            self.assertEqual(len(self.scheduler), 1)
            await self.scheduler.pop_next()
            self.assertEqual(len(self.scheduler), 0)
        
        asyncio.run(run())

    def test_priority_level_values(self):
        """Verify IntEnum values for PriorityLevel."""
        self.assertEqual(PriorityLevel.LOW, 1)
        self.assertEqual(PriorityLevel.CRITICAL, 4)

    def test_dependency_graph_in_degree_tracking(self):
        """Verify that in-degree is correctly calculated for nodes."""
        self.graph.add_skill("A", ["B", "C"])
        self.assertEqual(self.graph.in_degree["A"], 2)
        self.assertEqual(self.graph.in_degree["B"], 0)
        self.assertEqual(self.graph.in_degree["C"], 0)

if __name__ == "__main__":
    unittest.main()