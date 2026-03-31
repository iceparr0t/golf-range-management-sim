import unittest
import os
import importlib.util

class TestMainStructure(unittest.TestCase):
    def test_main_exists(self):
        """Verify that src/main.py exists."""
        self.assertTrue(os.path.isfile('src/main.py'), "src/main.py missing")

    def test_main_function_exists(self):
        """Verify that src/main.py has a main function."""
        if not os.path.isfile('src/main.py'):
            self.skipTest("src/main.py missing")
        
        spec = importlib.util.spec_from_file_location("main", "src/main.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        self.assertTrue(hasattr(module, 'main'), "main function missing in src/main.py")

if __name__ == '__main__':
    unittest.main()
