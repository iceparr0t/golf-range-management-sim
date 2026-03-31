import unittest
import tcod.ecs
from src.components.core import Position, Task, Worker, WorkerState
from src.systems.movement import MovementSystem

class TestMovementSystem(unittest.TestCase):
    def test_movement_towards_target(self):
        """Verify that entities move towards their Task target."""
        world = tcod.ecs.World()
        worker = world.new_entity()
        worker.components[Position] = Position(x=0, y=0)
        worker.components[Task] = Task(target_x=2, target_y=2)
        worker.components[Worker] = Worker(state=WorkerState.MOVING)
        
        system = MovementSystem()
        
        # Move step 1
        system.update(world)
        pos = worker.components[Position]
        self.assertEqual(pos.x, 1)
        self.assertEqual(pos.y, 1)
        
        # Move step 2
        system.update(world)
        pos = worker.components[Position]
        self.assertEqual(pos.x, 2)
        self.assertEqual(pos.y, 2)
        
        # Task should be removed and state set to IDLE when reached
        self.assertNotIn(Task, worker.components)
        self.assertEqual(worker.components[Worker].state, WorkerState.IDLE)

    def test_negative_movement(self):
        """Verify that entities move towards their Task target in negative direction."""
        world = tcod.ecs.World()
        worker = world.new_entity()
        worker.components[Position] = Position(x=0, y=0)
        worker.components[Task] = Task(target_x=-1, target_y=-1)
        
        system = MovementSystem()
        system.update(world)
        pos = worker.components[Position]
        self.assertEqual(pos.x, -1)
        self.assertEqual(pos.y, -1)

if __name__ == '__main__':
    unittest.main()
