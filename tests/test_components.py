import unittest
from src.components.core import Position, Renderable, Worker, WorkerState

class TestCoreComponents(unittest.TestCase):
    def test_position_component(self):
        """Verify Position component."""
        pos = Position(x=10, y=20)
        self.assertEqual(pos.x, 10)
        self.assertEqual(pos.y, 20)

    def test_renderable_component(self):
        """Verify Renderable component."""
        rend = Renderable(char="@", color=(255, 255, 255))
        self.assertEqual(rend.char, "@")
        self.assertEqual(rend.color, (255, 255, 255))

    def test_worker_component(self):
        """Verify Worker component."""
        worker = Worker(state=WorkerState.IDLE)
        self.assertEqual(worker.state, WorkerState.IDLE)

if __name__ == '__main__':
    unittest.main()
