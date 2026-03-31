import unittest
import tcod.ecs
from src.main import init_world
from src.components.core import Position, Renderable, Worker

class TestWorldInit(unittest.TestCase):
    def test_init_world(self):
        """Verify that the world is initialized with a worker."""
        world = init_world()
        self.assertIsInstance(world, tcod.ecs.World)
        
        # Check for at least one worker entity
        workers = list(world.Q.all_of(components=[Position, Renderable, Worker]))
        self.assertGreater(len(workers), 0, "No worker entity created")
        
        worker = workers[0]
        self.assertEqual(worker.components[Renderable].char, "W")

if __name__ == '__main__':
    unittest.main()
