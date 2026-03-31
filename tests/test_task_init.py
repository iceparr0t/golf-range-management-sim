"""Tests for initial task assignment."""

import unittest
import tcod.ecs
from src.main import init_world
from src.components import core

class TestTaskAssignment(unittest.TestCase):
    """Test suite for validating worker tasks on initialization."""

    def test_worker_has_task_initially(self):
        """Verify that the worker is spawned with a task."""
        world = init_world()
        workers = list(world.Q.all_of(components=[core.Worker]))
        self.assertGreater(len(workers), 0)
        
        worker = workers[0]
        self.assertIn(core.Task, worker.components)
        self.assertEqual(worker.components[core.Worker].state, core.WorkerState.MOVING)

if __name__ == '__main__':
    unittest.main()
