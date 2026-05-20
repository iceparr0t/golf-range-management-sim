"""Tests for the ConstructionSystem."""

import unittest
import tcod.ecs
from src.components import core
from src.systems import construction

class TestConstructionSystem(unittest.TestCase):
    """Test suite for validating construction progress logic."""

    def test_construction_progress(self):
        """Verify that progress increases when a worker is present."""
        world = tcod.ecs.World()
        
        # Create a building site
        site = world.new_entity()
        site.components[core.Position] = core.Position(x=5, y=5)
        site.components[core.BuildingSite] = core.BuildingSite(progress=0, effort=10)
        
        # Create a worker at the same position with a task for this site
        worker = world.new_entity()
        worker.components[core.Position] = core.Position(x=5, y=5)
        worker.components[core.Worker] = core.Worker(state=core.WorkerState.IDLE)
        worker.components[core.Fatigue] = core.Fatigue(level=0)
        worker.components[core.Task] = core.Task(target_x=5, target_y=5)
        
        system = construction.ConstructionSystem()
        
        # Tick 1
        system.update(world)
        self.assertEqual(site.components[core.BuildingSite].progress, 1)
        self.assertEqual(worker.components[core.Worker].state, core.WorkerState.BUSY)
        
        # Tick to completion (already did 1, need 9 more)
        for _ in range(9):
            system.update(world)
            
        self.assertTrue(site.components[core.BuildingSite].is_complete)
        
        # Next tick should release the worker
        system.update(world)
        self.assertNotIn(core.Task, worker.components)
        self.assertEqual(worker.components[core.Worker].state, core.WorkerState.IDLE)

    def test_adjacent_construction(self):
        """Verify that progress increases when a worker is adjacent."""
        world = tcod.ecs.World()
        
        # Site at (5,5)
        site = world.new_entity()
        site.components[core.Position] = core.Position(x=5, y=5)
        site.components[core.BuildingSite] = core.BuildingSite(progress=0, effort=10)
        
        # Worker at (4,4) - diagonal adjacency (Chebyshev distance 1)
        worker = world.new_entity()
        worker.components[core.Position] = core.Position(x=4, y=4)
        worker.components[core.Worker] = core.Worker(state=core.WorkerState.IDLE)
        worker.components[core.Fatigue] = core.Fatigue(level=0)
        worker.components[core.Task] = core.Task(target_x=5, target_y=5, reach=1)
        
        system = construction.ConstructionSystem()
        system.update(world)
        
        self.assertEqual(site.components[core.BuildingSite].progress, 1)
        self.assertEqual(worker.components[core.Worker].state, core.WorkerState.BUSY)

if __name__ == '__main__':
    unittest.main()
