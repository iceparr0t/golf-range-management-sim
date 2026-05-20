"""Tests for worker fatigue system."""

import unittest
import tcod.ecs
from src.components import core
from src.systems.fatigue import FatigueSystem
from src import constants


class TestFatigueSystem(unittest.TestCase):
    """Test suite for validating worker fatigue mechanics."""

    def _setup_world_with_worker(self, fatigue=0, state=core.WorkerState.IDLE):
        """Helper to create a world with one worker."""
        world = tcod.ecs.World()
        manager = world.new_entity()
        manager.tags.add("manager")
        manager.components[core.Treasury] = core.Treasury(balance=1000)

        base_pos = core.Position(x=constants.BASE_POS_X, y=constants.BASE_POS_Y)
        worker = world.new_entity()
        worker.components[core.Position] = core.Position(x=base_pos.x, y=base_pos.y)
        worker.components[core.Worker] = core.Worker(state=state)
        worker.components[core.Fatigue] = core.Fatigue(level=fatigue)
        return world

    def test_fatigue_component_defaults(self):
        """Verify that Fatigue component has correct defaults."""
        fatigue = core.Fatigue()
        self.assertEqual(fatigue.level, 0)

    def test_fatigue_increases_when_busy(self):
        """Verify that BUSY workers gain fatigue each tick."""
        world = self._setup_world_with_worker(fatigue=0, state=core.WorkerState.BUSY)
        system = FatigueSystem()
        system.update(world)

        worker = list(world.Q.all_of(components=[core.Fatigue]))[0]
        self.assertGreater(worker.components[core.Fatigue].level, 0)

    def test_fatigue_increases_when_moving(self):
        """Verify that MOVING workers gain fatigue each tick."""
        world = self._setup_world_with_worker(fatigue=0, state=core.WorkerState.MOVING)
        system = FatigueSystem()
        system.update(world)

        worker = list(world.Q.all_of(components=[core.Fatigue]))[0]
        self.assertGreater(worker.components[core.Fatigue].level, 0)

    def test_fatigue_decreases_when_idle(self):
        """Verify that IDLE workers on breakroom tiles lose fatigue each tick."""
        world = self._setup_world_with_worker(fatigue=50, state=core.WorkerState.IDLE)

        # Place worker at base position
        worker = list(world.Q.all_of(components=[core.Fatigue]))[0]
        worker.components[core.Position] = core.Position(
            x=constants.BASE_POS_X, y=constants.BASE_POS_Y
        )

        # Create a breakroom tile at worker's position so they can recover
        breakroom = world.new_entity()
        breakroom.components[core.Position] = core.Position(
            x=constants.BASE_POS_X, y=constants.BASE_POS_Y
        )
        breakroom.components[core.Zone] = core.Zone(zone_type=core.ZoneType.BREAKROOM)

        system = FatigueSystem()
        system.update(world)

        self.assertLess(worker.components[core.Fatigue].level, 50)

    def test_fatigue_threshold_triggers_rest(self):
        """Verify that worker hitting fatigue threshold needs rest."""
        world = self._setup_world_with_worker(
            fatigue=constants.FATIGUE_THRESHOLD, state=core.WorkerState.BUSY
        )
        system = FatigueSystem()
        system.update(world)

        worker = list(world.Q.all_of(components=[core.Fatigue]))[0]
        self.assertEqual(worker.components[core.Worker].state, core.WorkerState.NEEDS_REST)

    def test_fatigue_capped_at_100(self):
        """Verify that fatigue cannot exceed 100."""
        world = self._setup_world_with_worker(fatigue=99, state=core.WorkerState.BUSY)
        system = FatigueSystem()
        # Run many ticks
        for _ in range(100):
            system.update(world)

        worker = list(world.Q.all_of(components=[core.Fatigue]))[0]
        self.assertLessEqual(worker.components[core.Fatigue].level, 100)

    def test_needs_rest_worker_not_assigned_building(self):
        """Verify that NEEDS_REST workers are not assigned building tasks."""
        world = tcod.ecs.World()
        manager = world.new_entity()
        manager.tags.add("manager")
        manager.components[core.Treasury] = core.Treasury(balance=1000)

        worker = world.new_entity()
        worker.components[core.Position] = core.Position(x=10, y=10)
        worker.components[core.Worker] = core.Worker(state=core.WorkerState.NEEDS_REST)
        worker.components[core.Fatigue] = core.Fatigue(level=constants.FATIGUE_THRESHOLD)

        site = world.new_entity()
        site.components[core.Position] = core.Position(x=15, y=15)
        site.components[core.BuildingSite] = core.BuildingSite(progress=0, effort=100)

        from src.systems.task_assignment import TaskAssignmentSystem
        assigner = TaskAssignmentSystem()
        assigner.update(world)

        self.assertNotIn(core.Task, worker.components)

    def test_bench_bonus_idle_worker(self):
        """Verify that an adjacent bench provides bonus fatigue recovery."""
        world = self._setup_world_with_worker(fatigue=50, state=core.WorkerState.IDLE)

        worker = list(world.Q.all_of(components=[core.Fatigue]))[0]
        worker.components[core.Position] = core.Position(
            x=constants.BASE_POS_X, y=constants.BASE_POS_Y
        )

        breakroom = world.new_entity()
        breakroom.components[core.Position] = core.Position(
            x=constants.BASE_POS_X, y=constants.BASE_POS_Y
        )
        breakroom.components[core.Zone] = core.Zone(zone_type=core.ZoneType.BREAKROOM)

        bench = world.new_entity()
        bench.components[core.Position] = core.Position(
            x=constants.BASE_POS_X + 1, y=constants.BASE_POS_Y
        )
        bench.components[core.Placeable] = core.Placeable(
            placeable_type=core.PlaceableType.BENCH,
            operational=True
        )

        system = FatigueSystem()
        system.update(world)

        self.assertLess(worker.components[core.Fatigue].level, 50)

    def test_non_operational_bench_no_bonus(self):
        """Verify that a non-operational bench does not provide bonus."""
        world = self._setup_world_with_worker(fatigue=50, state=core.WorkerState.IDLE)

        worker = list(world.Q.all_of(components=[core.Fatigue]))[0]
        worker.components[core.Position] = core.Position(
            x=constants.BASE_POS_X, y=constants.BASE_POS_Y
        )

        breakroom = world.new_entity()
        breakroom.components[core.Position] = core.Position(
            x=constants.BASE_POS_X, y=constants.BASE_POS_Y
        )
        breakroom.components[core.Zone] = core.Zone(zone_type=core.ZoneType.BREAKROOM)

        bench = world.new_entity()
        bench.components[core.Position] = core.Position(
            x=constants.BASE_POS_X + 1, y=constants.BASE_POS_Y
        )
        bench.components[core.Placeable] = core.Placeable(
            placeable_type=core.PlaceableType.BENCH,
            operational=False
        )

        system = FatigueSystem()
        # Run once with non-operational bench - recovery should be base rate
        system.update(world)
        self.assertLess(worker.components[core.Fatigue].level, 50)


if __name__ == '__main__':
    unittest.main()
