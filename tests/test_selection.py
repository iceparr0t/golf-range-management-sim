"""Tests for rectangular selection logic."""

import unittest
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

if __name__ == '__main__':
    unittest.main()
