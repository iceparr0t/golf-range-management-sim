"""Tests for world initialization logic."""

import unittest
import tcod.ecs
from src.main import init_world
from src.components import core

class TestWorldInit(unittest.TestCase):
    """Test suite for validating the initial world state."""

    def test_init_world(self):
        """Verify that the world is initialized with a worker."""
        world = init_world()
        self.assertIsInstance(world, tcod.ecs.World)
        
        # Check for at least one worker entity
        workers = list(world.Q.all_of(components=[core.Position, core.Renderable, core.Worker]))
        self.assertGreater(len(workers), 0, "No worker entity created")
        
        worker = workers[0]
        self.assertEqual(worker.components[core.Renderable].char, "W")

if __name__ == '__main__':
    unittest.main()
