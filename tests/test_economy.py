"""Tests for the economy system and treasury."""

import unittest
import tcod.ecs
from src.main import init_world
from src.components import core

class TestEconomy(unittest.TestCase):
    """Test suite for validating treasury and financial logic."""

    def test_treasury_initialization(self):
        """Verify that the world manager has a treasury with initial balance."""
        world = init_world()
        manager = list(world.Q.all_of(tags=["manager"]))[0]
        
        self.assertIn(core.Treasury, manager.components)
        # Assuming initial balance is 0 or some starting value
        self.assertGreaterEqual(manager.components[core.Treasury].balance, 0)

if __name__ == '__main__':
    unittest.main()
