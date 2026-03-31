import unittest
import os
import importlib.util
import tcod
import tcod.tileset

class TestMainStructure(unittest.TestCase):
    def test_main_exists(self):
        """Verify that src/main.py exists."""
        self.assertTrue(os.path.isfile('src/main.py'), "src/main.py missing")

    def test_setup_tcod(self):
        """Verify that setup_tcod returns a tileset."""
        if not os.path.isfile('src/main.py'):
            self.skipTest("src/main.py missing")
        
        spec = importlib.util.spec_from_file_location("main", "src/main.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        
        if hasattr(module, 'setup_tcod'):
            tileset = module.setup_tcod()
            self.assertIsInstance(tileset, tcod.tileset.Tileset)

if __name__ == '__main__':
    unittest.main()
