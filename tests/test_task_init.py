"""Tests for initial task assignment."""

import unittest
import tcod.ecs
from src.main import init_world
from src.components import core

class TestTaskAssignment(unittest.TestCase):
    """Test suite for validating worker tasks on initialization."""

    def test_worker_is_idle_initially(self):
        """Verify that the worker is spawned without a task (Idle)."""
        world = init_world()
        workers = list(world.Q.all_of(components=[core.Worker]))
        self.assertGreater(len(workers), 0)
        
        worker = workers[0]
        self.assertNotIn(core.Task, worker.components)
        self.assertEqual(worker.components[core.Worker].state, core.WorkerState.IDLE)

if __name__ == '__main__':
    unittest.main()
