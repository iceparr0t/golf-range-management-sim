"""Tests for the RenderingSystem."""

import unittest
import tcod
import tcod.ecs
from src.components import core
from src.systems.rendering import RenderingSystem

class TestRenderingSystem(unittest.TestCase):
    """Test suite for validating entity rendering logic."""

    def test_render_entities(self):
        """Verify that entities are rendered to the console."""
        world = tcod.ecs.World()
        # Create an entity with Position and Renderable
        player = world.new_entity()
        player.components[core.Position] = core.Position(x=5, y=5)
        player.components[core.Renderable] = core.Renderable(char="@", color=(255, 0, 0))
        
        # Create a console
        console = tcod.console.Console(width=10, height=10)
        
        # Run rendering system
        system = RenderingSystem()
        system.update(world, console)
        
        # Check if the character was printed (index is y, x)
        self.assertEqual(chr(console.ch[5, 5]), "@")
        self.assertEqual(list(console.fg[5, 5]), [255, 0, 0])

if __name__ == '__main__':
    unittest.main()
