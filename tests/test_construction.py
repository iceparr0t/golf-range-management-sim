"""Tests for the ConstructionSystem."""

import unittest
import tcod.ecs
from src.components import core
from src.systems.construction import ConstructionSystem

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
        worker.components[core.Worker] = core.Worker(state=core.WorkerState.BUSY)
        # We'll use a relation or tag to link task to site in the future, 
        # but for Track 02 Phase 2, let's keep it simple: 
        # ConstructionSystem works on all sites that have a worker on top.
        
        system = ConstructionSystem()
        
        # Tick 1
        system.update(world)
        self.assertEqual(site.components[core.BuildingSite].progress, 1)
        
        # Tick to completion
        for _ in range(9):
            system.update(world)
            
        self.assertTrue(site.components[core.BuildingSite].is_complete)
        # Verify that BuildingSite is removed or tagged as finished
        # For now, let's say it stays but is_complete is True.

if __name__ == '__main__':
    unittest.main()
