"""Tests for cursor movement logic."""

import unittest
import tcod.event
from src.main import handle_cursor_movement
from src.components.core import Position

class TestCursorMovement(unittest.TestCase):
    """Test suite for validating cursor input handling."""

    def test_cursor_movement_up(self):
        """Verify cursor moves up on ArrowUp."""
        pos = Position(x=10, y=10)
        event = tcod.event.KeyDown(scancode=0, sym=tcod.event.KeySym.UP, mod=tcod.event.Modifier.NONE, repeat=False)
        new_pos = handle_cursor_movement(pos, event)
        self.assertEqual(new_pos.y, 9)
        self.assertEqual(new_pos.x, 10)

    def test_cursor_movement_down(self):
        """Verify cursor moves down on ArrowDown."""
        pos = Position(x=10, y=10)
        event = tcod.event.KeyDown(scancode=0, sym=tcod.event.KeySym.DOWN, mod=tcod.event.Modifier.NONE, repeat=False)
        new_pos = handle_cursor_movement(pos, event)
        self.assertEqual(new_pos.y, 11)

    def test_cursor_movement_left(self):
        """Verify cursor moves left on ArrowLeft."""
        pos = Position(x=10, y=10)
        event = tcod.event.KeyDown(scancode=0, sym=tcod.event.KeySym.LEFT, mod=tcod.event.Modifier.NONE, repeat=False)
        new_pos = handle_cursor_movement(pos, event)
        self.assertEqual(new_pos.x, 9)

    def test_cursor_movement_right(self):
        """Verify cursor moves right on ArrowRight."""
        pos = Position(x=10, y=10)
        event = tcod.event.KeyDown(scancode=0, sym=tcod.event.KeySym.RIGHT, mod=tcod.event.Modifier.NONE, repeat=False)
        new_pos = handle_cursor_movement(pos, event)
        self.assertEqual(new_pos.x, 11)

if __name__ == '__main__':
    unittest.main()
