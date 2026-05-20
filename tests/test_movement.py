"""Tests for the MovementSystem."""

import unittest
import tcod.ecs
from src.components import core
from src.systems import movement

class TestMovementSystem(unittest.TestCase):
    """Test suite for validating entity movement logic."""

    def test_movement_towards_target(self):
        """Verify that entities move towards their Task target."""
        world = tcod.ecs.World()
        worker = world.new_entity()
        worker.components[core.Position] = core.Position(x=0, y=0)
        worker.components[core.Task] = core.Task(target_x=2, target_y=2)
        worker.components[core.Worker] = core.Worker(state=core.WorkerState.MOVING)
        worker.components[core.Fatigue] = core.Fatigue(level=0)
        
        system = movement.MovementSystem()
        
        # Move step 1 (to 1,1)
        system.update(world)
        pos = worker.components[core.Position]
        self.assertEqual(pos.x, 1)
        self.assertEqual(pos.y, 1)
        
        # Move step 2 (to 2,2)
        system.update(world)
        pos = worker.components[core.Position]
        self.assertEqual(pos.x, 2)
        self.assertEqual(pos.y, 2)
        self.assertEqual(worker.components[core.Worker].state, core.WorkerState.MOVING)
        
        # Step 3 (at target, detect arrival)
        system.update(world)
        
        # Task should NOT be removed by movement alone anymore
        self.assertIn(core.Task, worker.components)
        # State should be IDLE when at target (waiting for work)
        self.assertEqual(worker.components[core.Worker].state, core.WorkerState.IDLE)

    def test_movement_reach(self):
        """Verify that entities stop within reach of target."""
        world = tcod.ecs.World()
        worker = world.new_entity()
        worker.components[core.Position] = core.Position(x=0, y=0)
        # Target is (2,2), but reach is 1. Should stop at (1,1).
        worker.components[core.Task] = core.Task(target_x=2, target_y=2, reach=1)
        worker.components[core.Worker] = core.Worker(state=core.WorkerState.MOVING)
        worker.components[core.Fatigue] = core.Fatigue(level=0)
        
        system = movement.MovementSystem()
        
        # Step 1: Move to (1,1)
        system.update(world)
        self.assertEqual(worker.components[core.Position].x, 1)
        self.assertEqual(worker.components[core.Position].y, 1)
        
        # Step 2: Already within reach (distance 1), should become IDLE
        system.update(world)
        self.assertEqual(worker.components[core.Position].x, 1)
        self.assertEqual(worker.components[core.Worker].state, core.WorkerState.IDLE)

    def test_negative_movement(self):
        """Verify that entities move towards their Task target in negative direction."""
        world = tcod.ecs.World()
        worker = world.new_entity()
        worker.components[core.Position] = core.Position(x=0, y=0)
        worker.components[core.Task] = core.Task(target_x=-1, target_y=-1)
        
        system = movement.MovementSystem()
        system.update(world)
        pos = worker.components[core.Position]
        self.assertEqual(pos.x, -1)
        self.assertEqual(pos.y, -1)

if __name__ == '__main__':
    unittest.main()
