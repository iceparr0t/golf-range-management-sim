"""Tests for the ConstructionSystem."""

import unittest
import tcod.ecs
from src.components import core
from src import constants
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


    def test_skill_bonus_progress(self):
        """Verify that workers with higher skill get extra progress."""
        world = tcod.ecs.World()

        manager = world.new_entity()
        manager.tags.add("manager")
        manager.components[core.MessageLog] = core.MessageLog(messages=[])

        site = world.new_entity()
        site.components[core.Position] = core.Position(x=5, y=5)
        site.components[core.BuildingSite] = core.BuildingSite(progress=0, effort=20)

        # Worker with skill level 3: base 1 + (3-1)*1 = 3 progress/tick
        worker = world.new_entity()
        worker.components[core.Position] = core.Position(x=5, y=5)
        worker.components[core.Worker] = core.Worker(state=core.WorkerState.IDLE)
        worker.components[core.Fatigue] = core.Fatigue(level=0)
        worker.components[core.Task] = core.Task(target_x=5, target_y=5)
        worker.components[core.WorkerSkill] = core.WorkerSkill(level=3, experience=0.0)

        system = construction.ConstructionSystem()
        system.update(world)

        # Level 3: 1 base + (3-1)*1 = 3 total progress per tick
        self.assertEqual(site.components[core.BuildingSite].progress, 3)

    def test_xp_gain_on_task_complete(self):
        """Verify that a worker gains XP when completing a task."""
        world = tcod.ecs.World()

        manager = world.new_entity()
        manager.tags.add("manager")
        manager.components[core.MessageLog] = core.MessageLog(messages=[])

        site = world.new_entity()
        site.components[core.Position] = core.Position(x=5, y=5)
        site.components[core.BuildingSite] = core.BuildingSite(progress=9, effort=10)

        worker = world.new_entity()
        worker.components[core.Position] = core.Position(x=5, y=5)
        worker.components[core.Worker] = core.Worker(state=core.WorkerState.IDLE)
        worker.components[core.Fatigue] = core.Fatigue(level=0)
        worker.components[core.Task] = core.Task(target_x=5, target_y=5)
        worker.components[core.WorkerSkill] = core.WorkerSkill(level=1, experience=0.0)

        system = construction.ConstructionSystem()
        system.update(world)

        self.assertTrue(site.components[core.BuildingSite].is_complete)
        self.assertEqual(worker.components[core.WorkerSkill].experience, constants.XP_PER_TASK)

    def test_level_up_on_xp_threshold(self):
        """Verify that a worker levels up when gaining enough XP."""
        world = tcod.ecs.World()

        manager = world.new_entity()
        manager.tags.add("manager")
        manager.components[core.MessageLog] = core.MessageLog(messages=[])

        site = world.new_entity()
        site.components[core.Position] = core.Position(x=5, y=5)
        site.components[core.BuildingSite] = core.BuildingSite(progress=9, effort=10)

        # Worker just below level-up: 90 XP, need 100
        worker = world.new_entity()
        worker.components[core.Position] = core.Position(x=5, y=5)
        worker.components[core.Worker] = core.Worker(state=core.WorkerState.IDLE)
        worker.components[core.Fatigue] = core.Fatigue(level=0)
        worker.components[core.Task] = core.Task(target_x=5, target_y=5)
        worker.components[core.WorkerSkill] = core.WorkerSkill(level=1, experience=constants.XP_PER_LEVEL - constants.XP_PER_TASK)

        system = construction.ConstructionSystem()
        system.update(world)

        # Should have leveled up, XP resets
        self.assertEqual(worker.components[core.WorkerSkill].level, 2)
        self.assertEqual(worker.components[core.WorkerSkill].experience, 0.0)
        self.assertIn("Worker reached skill level 2!", manager.components[core.MessageLog].messages)

    def test_skill_max_level_cap(self):
        """Verify that skill level is capped at SKILL_MAX_LEVEL."""
        world = tcod.ecs.World()

        manager = world.new_entity()
        manager.tags.add("manager")
        manager.components[core.MessageLog] = core.MessageLog(messages=[])

        site = world.new_entity()
        site.components[core.Position] = core.Position(x=5, y=5)
        site.components[core.BuildingSite] = core.BuildingSite(progress=9, effort=10)

        # Worker at max level with XP just below threshold
        worker = world.new_entity()
        worker.components[core.Position] = core.Position(x=5, y=5)
        worker.components[core.Worker] = core.Worker(state=core.WorkerState.IDLE)
        worker.components[core.Fatigue] = core.Fatigue(level=0)
        worker.components[core.Task] = core.Task(target_x=5, target_y=5)
        worker.components[core.WorkerSkill] = core.WorkerSkill(level=constants.SKILL_MAX_LEVEL, experience=constants.XP_PER_LEVEL - constants.XP_PER_TASK)

        system = construction.ConstructionSystem()
        system.update(world)

        self.assertEqual(worker.components[core.WorkerSkill].level, constants.SKILL_MAX_LEVEL)

if __name__ == '__main__':
    unittest.main()
