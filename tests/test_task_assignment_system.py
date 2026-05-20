"""Tests for the TaskAssignmentSystem."""

import unittest
import tcod.ecs
from src.components import core
from src.systems import task_assignment

class TestTaskAssignmentSystem(unittest.TestCase):
    """Test suite for validating continuous task assignment."""

    def test_assign_pending_sites(self):
        """Verify that idle workers pick up available sites."""
        world = tcod.ecs.World()
        
        # Create an idle worker
        worker = world.new_entity()
        worker.components[core.Worker] = core.Worker(state=core.WorkerState.IDLE)
        worker.components[core.Fatigue] = core.Fatigue(level=0)
        worker.components[core.Position] = core.Position(x=0, y=0)
        
        # Create an unassigned site
        site = world.new_entity()
        site.components[core.Position] = core.Position(x=5, y=5)
        site.components[core.BuildingSite] = core.BuildingSite(progress=0, effort=100)
        
        system = task_assignment.TaskAssignmentSystem()
        system.update(world)
        
        # Worker should now have a task
        self.assertIn(core.Task, worker.components)
        self.assertEqual(worker.components[core.Task].target_x, 5)
        self.assertIn("assigned", site.tags)

    def test_do_not_assign_completed_sites(self):
        """Verify that completed sites are not assigned as tasks."""
        from src import constants
        world = tcod.ecs.World()
        worker = world.new_entity()
        worker.components[core.Position] = core.Position(x=constants.BASE_POS_X, y=constants.BASE_POS_Y)
        worker.components[core.Worker] = core.Worker(state=core.WorkerState.IDLE)
        worker.components[core.Fatigue] = core.Fatigue(level=0)
        
        site = world.new_entity()
        site.components[core.Position] = core.Position(x=5, y=5)
        site.components[core.BuildingSite] = core.BuildingSite(progress=100, effort=100)
        
        system = task_assignment.TaskAssignmentSystem()
        system.update(world)
        
        self.assertNotIn(core.Task, worker.components)

if __name__ == '__main__':
    unittest.main()
