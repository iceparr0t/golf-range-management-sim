"""Tests for UI layout constants."""

import unittest
from src import constants

class TestUILayout(unittest.TestCase):
    """Test suite for validating UI layout configuration."""

    def test_layout_constants_exist(self):
        """Verify that UI layout constants are defined in src/constants.py."""
        required_constants = [
            'SCREEN_WIDTH', 'SCREEN_HEIGHT', 
            'SIDEBAR_WIDTH', 'FOOTER_HEIGHT',
            'VIEWPORT_WIDTH', 'VIEWPORT_HEIGHT'
        ]
        for const in required_constants:
            with self.subTest(constant=const):
                self.assertTrue(hasattr(constants, const), f"{const} missing in src/constants.py")

if __name__ == '__main__':
    unittest.main()
