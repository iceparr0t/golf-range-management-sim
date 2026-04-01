"""Tests for spawning building sites from selections."""

import unittest
import tcod.ecs
from src.main import create_building_sites, init_world
from src.components import core
from src.systems.task_assignment import TaskAssignmentSystem

class TestSiteSpawner(unittest.TestCase):
    """Test suite for validating building site generation."""

    def test_spawn_sites_from_rectangle(self):
        """Verify that multiple sites are created for a rectangular area."""
        world = init_world()
        start = core.Position(x=0, y=0)
        end = core.Position(x=1, y=1)
        
        create_building_sites(world, start, end, core.ZoneType.HITTING_BAY)
        
        # Should have created 4 new sites (0,0), (1,0), (0,1), (1,1)
        # We query for all sites and filter by position
        sites = list(world.Q.all_of(components=[core.Position, core.BuildingSite]))
        
        for tx, ty in [(0,0), (1,0), (0,1), (1,1)]:
            found = False
            for site in sites:
                pos = site.components[core.Position]
                if pos.x == tx and pos.y == ty:
                    self.assertEqual(site.components[core.Zone].zone_type, core.ZoneType.HITTING_BAY)
                    self.assertEqual(site.components[core.BuildingSite].effort, 100)
                    found = True
                    break
            self.assertTrue(found, f"No site found at ({tx}, {ty})")

    def test_task_assignment_via_system(self):
        """Verify that idle workers are assigned tasks for new sites via the system."""
        world = init_world()
        # Ensure worker is idle
        worker = list(world.Q.all_of(components=[core.Worker]))[0]
        worker.components[core.Worker].state = core.WorkerState.IDLE
        if core.Task in worker.components:
            del worker.components[core.Task]
            
        start = core.Position(x=5, y=5)
        end = core.Position(x=5, y=5)
        
        create_building_sites(world, start, end, core.ZoneType.PRO_SHOP)
        
        # Run the assignment system
        system = TaskAssignmentSystem()
        system.update(world)
        
        # Worker should now have a task for (5,5)
        self.assertIn(core.Task, worker.components)
        self.assertEqual(worker.components[core.Task].target_x, 5)
        self.assertEqual(worker.components[core.Task].target_y, 5)

if __name__ == '__main__':
    unittest.main()
