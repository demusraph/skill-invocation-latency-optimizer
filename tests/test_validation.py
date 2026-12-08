import unittest
import time
from pydantic import ValidationError
from src.skill_invocation_latency_optimizer.models import SkillRequest, PriorityLevel, ExecutionResult
from src.skill_invocation_latency_optimizer.core import DependencyGraph

class TestValidation(unittest.TestCase):
    """Exhaustive validation suite for SILO models and core logic."""

    def test_skill_request_valid_creation(self):
        """Test successful instantiation of SkillRequest with default values."""
        req = SkillRequest(skill_name="test_skill", deadline_ms=100.0)
        self.assertEqual(req.skill_name, "test_skill")
        self.assertEqual(req.priority, PriorityLevel.MEDIUM)
        self.assertTrue(req.deadline_ms > 0)
        self.assertIsInstance(req.id, str)

    def test_skill_request_invalid_deadline(self):
        """Test that non-positive deadline raises ValidationError."""
        with self.assertRaises(ValidationError):
            SkillRequest(skill_name="fail_skill", deadline_ms=0)
        with self.assertRaises(ValidationError):
            SkillRequest(skill_name="fail_skill", deadline_ms=-50.0)

    def test_skill_request_immutability(self):
        """Test that SkillRequest is frozen via ConfigDict."""
        req = SkillRequest(skill_name="immutable", deadline_ms=10.0)
        with self.assertRaises(Exception):
            req.skill_name = "changed"

    def test_priority_level_enum(self):
        """Test PriorityLevel integer mapping."""
        self.assertEqual(int(PriorityLevel.LOW), 1)
        self.assertEqual(int(PriorityLevel.CRITICAL), 4)

    def test_execution_result_validation(self):
        """Test ExecutionResult schema enforcement."""
        res = ExecutionResult(
            request_id="uuid-123",
            latency_ms=15.5,
            success=True,
            resource_cost=0.05
        )
        self.assertTrue(res.success)
        self.assertEqual(res.latency_ms, 15.5)

    def test_dependency_graph_acyclic_detection(self):
        """Test Kahn's algorithm for acyclic graph validation."""
        graph = DependencyGraph()
        graph.add_skill("A", [])
        graph.add_skill("B", ["A"])
        graph.add_skill("C", ["B"])
        self.assertTrue(graph.is_acyclic())

    def test_dependency_graph_cycle_detection(self):
        """Test that cyclic dependencies are correctly identified."""
        graph = DependencyGraph()
        graph.add_skill("A", ["C"])
        graph.add_skill("B", ["A"])
        graph.add_skill("C", ["B"])
        # In a cycle, the count of processed nodes will not equal total nodes
        self.assertFalse(graph.is_acyclic())

    def test_skill_request_payload_flexibility(self):
        """Test that payload accepts arbitrary dictionary structures."""
        payload = {"param_a": 1, "param_b": "value", "nested": {"x": 1}}
        req = SkillRequest(skill_name="data_skill", deadline_ms=50.0, payload=payload)
        self.assertEqual(req.payload["param_a"], 1)
        self.assertEqual(req.payload["nested"]["x"], 1)

    def test_skill_request_timestamp_generation(self):
        """Test that created_at is automatically populated."""
        start = time.time()
        req = SkillRequest(skill_name="time_test", deadline_ms=10.0)
        self.assertGreaterEqual(req.created_at, start)
        self.assertLessEqual(req.created_at, time.time())

    def test_invalid_priority_assignment(self):
        """Test that invalid priority values raise ValidationError."""
        with self.assertRaises(ValidationError):
            # 99 is not a valid member of PriorityLevel IntEnum
            SkillRequest(skill_name="bad_priority", deadline_ms=10.0, priority=99)

if __name__ == "__main__":
    unittest.main()