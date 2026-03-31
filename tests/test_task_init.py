import unittest
import tcod.ecs
from src.main import init_world
from src.components.core import Task, Worker, WorkerState

class TestTaskAssignment(unittest.TestCase):
    def test_worker_has_task_initially(self):
        """Verify that the worker is spawned with a task."""
        world = init_world()
        workers = list(world.Q.all_of(components=[Worker]))
        self.assertGreater(len(workers), 0)
        
        worker = workers[0]
        self.assertIn(Task, worker.components)
        self.assertEqual(worker.components[Worker].state, WorkerState.MOVING)

if __name__ == '__main__':
    unittest.main()
