"""Tests for the general project setup and environment."""

import os
import unittest
import importlib.util

class TestProjectSetup(unittest.TestCase):
    """Test suite for verifying the development environment."""

    def test_directory_structure(self):
        """Verify that the required directory structure exists."""
        required_dirs = [
            'src',
            'src/systems',
            'src/components'
        ]
        for d in required_dirs:
            with self.subTest(directory=d):
                self.assertTrue(os.path.isdir(d), f"Directory '{d}' missing")

    def test_dependencies_installed(self):
        """Verify that tcod and tcod-ecs are installed."""
        for module_name in ['tcod', 'tcod.ecs']:
            with self.subTest(module=module_name):
                spec = importlib.util.find_spec(module_name)
                self.assertIsNotNone(spec, f"Module '{module_name}' not found")

if __name__ == '__main__':
    unittest.main()
