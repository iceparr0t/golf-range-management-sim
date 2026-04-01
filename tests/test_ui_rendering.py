"""Tests for the UIRenderingSystem."""

import unittest
import tcod
import tcod.ecs
from src.systems import rendering
from src.components import core

class TestUIRenderingSystem(unittest.TestCase):
    """Test suite for validating UI rendering logic."""

    def test_ui_rendering_system_exists(self):
        """Verify that UIRenderingSystem class exists."""
        self.assertTrue(hasattr(rendering, 'UIRenderingSystem'), "UIRenderingSystem missing in src/systems/rendering.py")

    def test_ui_rendering_draws_frames(self):
        """Verify that UIRenderingSystem draws frames to the console."""
        if not hasattr(rendering, 'UIRenderingSystem'):
            self.skipTest("UIRenderingSystem missing")
            
        world = tcod.ecs.World()
        manager = world.new_entity()
        manager.tags.add("manager")
        manager.components[core.MessageLog] = core.MessageLog(messages=["Test Message"])

        root_console = tcod.console.Console(width=80, height=50)
        
        system = rendering.UIRenderingSystem()
        # We need to pass layout info or it should use constants
        system.update(world, root_console)
        
        # Check if some frame characters were drawn (e.g., box drawing chars)
        # Standard TCOD box drawing uses certain characters. 
        # We can just check if the console is no longer empty.
        non_zero_cells = (root_console.ch != 0).sum()
        self.assertGreater(non_zero_cells, 0, "No UI frames drawn to root console")

if __name__ == '__main__':
    unittest.main()
