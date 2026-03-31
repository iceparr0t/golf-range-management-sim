"""Tests for selection input handling."""

import unittest
import tcod.ecs
import tcod.event
from src.main import handle_selection_input, init_world
from src.components import core

class TestSelectionInput(unittest.TestCase):
    """Test suite for validating selection state transitions."""

    def test_start_selection(self):
        """Verify that pressing ENTER starts a selection."""
        world = init_world()
        cursor = list(world.Q.all_of(tags=["cursor"]))[0]
        cursor.components[core.Position] = core.Position(x=10, y=10)
        
        event = tcod.event.KeyDown(scancode=0, sym=tcod.event.KeySym.RETURN, mod=tcod.event.Modifier.NONE, repeat=False)
        handle_selection_input(world, cursor, event)
        
        # World/Manager should now have SelectionStart
        manager = list(world.Q.all_of(tags=["manager"]))[0]
        self.assertIn(core.SelectionStart, manager.components)
        self.assertEqual(manager.components[core.SelectionStart].pos.x, 10)

    def test_finish_selection(self):
        """Verify that pressing ENTER a second time finishes a selection."""
        world = init_world()
        cursor = list(world.Q.all_of(tags=["cursor"]))[0]
        cursor.components[core.Position] = core.Position(x=20, y=20)
        
        manager = list(world.Q.all_of(tags=["manager"]))[0]
        manager.components[core.SelectionStart] = core.SelectionStart(pos=core.Position(x=10, y=10))
        
        event = tcod.event.KeyDown(scancode=0, sym=tcod.event.KeySym.RETURN, mod=tcod.event.Modifier.NONE, repeat=False)
        handle_selection_input(world, cursor, event)
        
        # SelectionStart should be gone, but we should have evidence of a finished action
        # For now, we'll just check that SelectionStart was removed.
        self.assertNotIn(core.SelectionStart, manager.components)

if __name__ == '__main__':
    unittest.main()
