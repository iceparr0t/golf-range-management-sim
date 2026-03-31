"""Tests for the MovementSystem."""

import unittest
import tcod.ecs
from src.components import core
from src.systems.movement import MovementSystem

class TestMovementSystem(unittest.TestCase):
    """Test suite for validating entity movement logic."""

    def test_movement_towards_target(self):
        """Verify that entities move towards their Task target."""
        world = tcod.ecs.World()
        worker = world.new_entity()
        worker.components[core.Position] = core.Position(x=0, y=0)
        worker.components[core.Task] = core.Task(target_x=2, target_y=2)
        worker.components[core.Worker] = core.Worker(state=core.WorkerState.MOVING)
        
        system = MovementSystem()
        
        # Move step 1
        system.update(world)
        pos = worker.components[core.Position]
        self.assertEqual(pos.x, 1)
        self.assertEqual(pos.y, 1)
        
        # Move step 2
        system.update(world)
        pos = worker.components[core.Position]
        self.assertEqual(pos.x, 2)
        self.assertEqual(pos.y, 2)
        
        # Task should be removed and state set to IDLE when reached
        self.assertNotIn(core.Task, worker.components)
        self.assertEqual(worker.components[core.Worker].state, core.WorkerState.IDLE)

    def test_negative_movement(self):
        """Verify that entities move towards their Task target in negative direction."""
        world = tcod.ecs.World()
        worker = world.new_entity()
        worker.components[core.Position] = core.Position(x=0, y=0)
        worker.components[core.Task] = core.Task(target_x=-1, target_y=-1)
        
        system = MovementSystem()
        system.update(world)
        pos = worker.components[core.Position]
        self.assertEqual(pos.x, -1)
        self.assertEqual(pos.y, -1)

if __name__ == '__main__':
    unittest.main()
