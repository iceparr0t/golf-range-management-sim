"""Tests for UI layout constants."""

import unittest
from src import main

class TestUILayout(unittest.TestCase):
    """Test suite for validating UI layout configuration."""

    def test_layout_constants_exist(self):
        """Verify that UI layout constants are defined in src/main.py."""
        constants = [
            'SCREEN_WIDTH', 'SCREEN_HEIGHT', 
            'SIDEBAR_WIDTH', 'FOOTER_HEIGHT',
            'VIEWPORT_WIDTH', 'VIEWPORT_HEIGHT'
        ]
        for const in constants:
            with self.subTest(constant=const):
                self.assertTrue(hasattr(main, const), f"{const} missing in src/main.py")

if __name__ == '__main__':
    unittest.main()
