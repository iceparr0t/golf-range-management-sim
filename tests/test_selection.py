"""Tests for rectangular selection logic."""

import unittest
import tcod.ecs
from src.components import core

class TestSelectionLogic(unittest.TestCase):
    """Test suite for validating selection area calculation."""

    def test_get_rectangle_coords(self):
        """Verify area coordinates for various rectangle orientations."""
        # Standard: Top-Left to Bottom-Right
        start = core.Position(x=0, y=0)
        end = core.Position(x=2, y=2)
        coords = core.get_rectangle_coords(start, end)
        expected = {(0,0), (1,0), (2,0), (0,1), (1,1), (2,1), (0,2), (1,2), (2,2)}
        self.assertEqual(set(coords), expected)

        # Inverted: Bottom-Right to Top-Left
        start = core.Position(x=2, y=2)
        end = core.Position(x=0, y=0)
        coords = core.get_rectangle_coords(start, end)
        self.assertEqual(set(coords), expected)

        # Single point
        start = core.Position(x=5, y=5)
        end = core.Position(x=5, y=5)
        coords = core.get_rectangle_coords(start, end)
        self.assertEqual(set(coords), {(5,5)})

    def test_selection_system_tags_entity(self):
        """Verify that SelectionSystem tags the entity under the cursor."""
        from src.systems.task_assignment import SelectionSystem
        world = tcod.ecs.World()
        
        # 1. Setup Cursor
        cursor = world.new_entity()
        cursor.components[core.Position] = core.Position(x=10, y=10)
        cursor.tags.add("cursor")
        
        # 2. Setup Target Entity
        target = world.new_entity()
        target.components[core.Position] = core.Position(x=10, y=10)
        target.components[core.Renderable] = core.Renderable(char="T", color=(255,255,255))
        
        system = SelectionSystem()
        system.update(world)
        
        self.assertIn(core.Selected, target.components)

if __name__ == '__main__':
    unittest.main()
