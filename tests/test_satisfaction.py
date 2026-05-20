"""Tests for golfer satisfaction and dynamic spawn rate system."""

import unittest
import tcod.ecs
from src.components import core
from src.systems.satisfaction import SatisfactionSystem
from src.systems.golfer_ai import GolferSpawnSystem
from src import constants


class TestSatisfaction(unittest.TestCase):
    """Test suite for validating golfer satisfaction tracking."""

    def _setup_world(self):
        """Create a minimal world with manager and satisfaction tracker."""
        world = tcod.ecs.World()
        manager = world.new_entity()
        manager.tags.add("manager")
        manager.components[core.Treasury] = core.Treasury(balance=1000)
        manager.components[core.SatisfactionTracker] = core.SatisfactionTracker()
        return world

    def test_satisfaction_tracker_defaults(self):
        """Verify SatisfactionTracker starts with neutral values."""
        tracker = core.SatisfactionTracker()
        self.assertEqual(tracker.total_rating, 0)
        self.assertEqual(tracker.total_golfers, 0)

    def test_leaving_golfer_adds_rating(self):
        """Verify that a leaving golfer contributes a satisfaction rating."""
        world = self._setup_world()
        system = SatisfactionSystem()

        golfer = world.new_entity()
        golfer.components[core.Position] = core.Position(x=0, y=10)
        golfer.components[core.Golfer] = core.Golfer(state=core.GolferState.LEAVING)
        golfer.components[core.UsageTimer] = core.UsageTimer(remaining=0)

        system.update(world)

        manager = list(world.Q.all_of(tags=["manager"]))[0]
        tracker = manager.components[core.SatisfactionTracker]
        self.assertEqual(tracker.total_golfers, 1)
        self.assertGreater(tracker.total_rating, 0)

    def test_satisfaction_affects_spawn_rate(self):
        """Verify that high satisfaction decreases spawn interval (more golfers)."""
        world = self._setup_world()
        manager = list(world.Q.all_of(tags=["manager"]))[0]
        manager.components[core.SatisfactionTracker] = core.SatisfactionTracker(
            total_rating=400, total_golfers=10
        )

        spawner = GolferSpawnSystem()
        base_interval = constants.GOLFER_SPAWN_INTERVAL
        adjusted = spawner.get_adjusted_interval(world, base_interval)

        self.assertLessEqual(adjusted, base_interval)

    def test_low_satisfaction_increases_spawn_interval(self):
        """Verify that low satisfaction increases spawn interval (fewer golfers)."""
        world = self._setup_world()
        manager = list(world.Q.all_of(tags=["manager"]))[0]
        manager.components[core.SatisfactionTracker] = core.SatisfactionTracker(
            total_rating=100, total_golfers=10
        )

        spawner = GolferSpawnSystem()
        base_interval = constants.GOLFER_SPAWN_INTERVAL
        adjusted = spawner.get_adjusted_interval(world, base_interval)

        self.assertGreaterEqual(adjusted, base_interval)

    def test_no_data_uses_base_interval(self):
        """Verify that with no golfer data, base interval is used."""
        world = self._setup_world()

        spawner = GolferSpawnSystem()
        base_interval = constants.GOLFER_SPAWN_INTERVAL
        adjusted = spawner.get_adjusted_interval(world, base_interval)

        self.assertEqual(adjusted, base_interval)


if __name__ == '__main__':
    unittest.main()
