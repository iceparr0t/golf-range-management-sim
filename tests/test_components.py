"""Tests for core ECS components."""

import unittest
from src.components import core

class TestCoreComponents(unittest.TestCase):
    """Test suite for validating core components."""

    def test_position_component(self):
        """Verify Position component."""
        pos = core.Position(x=10, y=20)
        self.assertEqual(pos.x, 10)
        self.assertEqual(pos.y, 20)

    def test_renderable_component(self):
        """Verify Renderable component."""
        rend = core.Renderable(char="@", color=(255, 255, 255))
        self.assertEqual(rend.char, "@")
        self.assertEqual(rend.color, (255, 255, 255))

    def test_worker_component(self):
        """Verify Worker component."""
        worker = core.Worker(state=core.WorkerState.IDLE)
        self.assertEqual(worker.state, core.WorkerState.IDLE)

if __name__ == '__main__':
    unittest.main()
