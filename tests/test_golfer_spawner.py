"""Tests for the golfer spawner system."""

import unittest
import tcod.ecs
from src.systems.golfer_ai import GolferSpawnSystem
from src.components import core

class TestGolferSpawner(unittest.TestCase):
    """Test suite for validating NPC spawning logic."""

    def test_spawn_golfer(self):
        """Verify that the spawner creates a golfer entity."""
        world = tcod.ecs.World()
        # Initialize manager for any global state needed
        manager = world.new_entity()
        manager.tags.add("manager")
        
        system = GolferSpawnSystem(interval=1) # Spawn every tick for testing
        
        # Tick 1
        system.update(world)
        
        golfers = list(world.Q.all_of(tags=["golfer"]))
        self.assertGreater(len(golfers), 0, "No golfer spawned")
        
        golfer = golfers[0]
        self.assertIn(core.Position, golfer.components)
        self.assertIn(core.Renderable, golfer.components)
        self.assertEqual(golfer.components[core.Renderable].char, "G")

if __name__ == '__main__':
    unittest.main()
