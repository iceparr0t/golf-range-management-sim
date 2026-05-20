"""Tests for ball collection and dispenser restocking system."""

import unittest
import tcod.ecs
from src.components import core
from src.systems.ball_collection import BallCollectionSystem
from src import constants


class TestBallCollection(unittest.TestCase):
    """Test suite for validating ball collection mechanics."""

    def test_ball_pile_component_defaults(self):
        """Verify BallPile component has correct defaults."""
        pile = core.BallPile()
        self.assertEqual(pile.count, 0)
        self.assertEqual(pile.max_capacity, constants.BALL_PILE_MAX)

    def test_bay_accumulates_balls_from_golfer(self):
        """Verify that a hitting bay gains balls when a golfer is hitting."""
        world = tcod.ecs.World()

        bay = world.new_entity()
        bay.components[core.Position] = core.Position(x=20, y=20)
        bay.components[core.Zone] = core.Zone(zone_type=core.ZoneType.HITTING_BAY)
        bay.components[core.BallPile] = core.BallPile()

        golfer = world.new_entity()
        golfer.components[core.Position] = core.Position(x=19, y=20)
        golfer.components[core.Golfer] = core.Golfer(state=core.GolferState.HITTING)
        golfer.components[core.UsageTimer] = core.UsageTimer(remaining=100)
        golfer.relation_tag[core.UsageTimer] = bay

        system = BallCollectionSystem()
        system.update(world)

        self.assertGreater(bay.components[core.BallPile].count, 0)

    def test_ball_pile_capped_at_max(self):
        """Verify that ball pile count cannot exceed max capacity."""
        world = tcod.ecs.World()

        bay = world.new_entity()
        bay.components[core.Position] = core.Position(x=20, y=20)
        bay.components[core.Zone] = core.Zone(zone_type=core.ZoneType.HITTING_BAY)
        bay.components[core.BallPile] = core.BallPile(count=constants.BALL_PILE_MAX - 1)

        golfer = world.new_entity()
        golfer.components[core.Position] = core.Position(x=19, y=20)
        golfer.components[core.Golfer] = core.Golfer(state=core.GolferState.HITTING)
        golfer.components[core.UsageTimer] = core.UsageTimer(remaining=1)
        golfer.relation_tag[core.UsageTimer] = bay

        system = BallCollectionSystem()
        for _ in range(100):
            system.update(world)

        self.assertLessEqual(bay.components[core.BallPile].count, constants.BALL_PILE_MAX)

    def test_empty_bay_no_balls(self):
        """Verify that a bay without a golfer does not accumulate balls."""
        world = tcod.ecs.World()

        bay = world.new_entity()
        bay.components[core.Position] = core.Position(x=20, y=20)
        bay.components[core.Zone] = core.Zone(zone_type=core.ZoneType.HITTING_BAY)
        bay.components[core.BallPile] = core.BallPile()

        system = BallCollectionSystem()
        system.update(world)

        self.assertEqual(bay.components[core.BallPile].count, 0)

    def test_worker_collects_balls(self):
        """Verify that an idle worker near a ball pile gets a collection task."""
        world = tcod.ecs.World()
        manager = world.new_entity()
        manager.tags.add("manager")
        manager.components[core.Treasury] = core.Treasury(balance=1000)

        bay = world.new_entity()
        bay.components[core.Position] = core.Position(x=20, y=20)
        bay.components[core.Zone] = core.Zone(zone_type=core.ZoneType.HITTING_BAY)
        bay.components[core.BallPile] = core.BallPile(count=20)
        bay.tags.add("ball_collection_target")

        worker = world.new_entity()
        worker.components[core.Position] = core.Position(x=10, y=10)
        worker.components[core.Worker] = core.Worker(state=core.WorkerState.IDLE)
        worker.components[core.Fatigue] = core.Fatigue(level=0)

        system = BallCollectionSystem()
        system.update(world)

        # Worker should have been assigned a task to the bay position
        self.assertIn(core.Task, worker.components)
        self.assertEqual(worker.components[core.Task].target_x, 20)
        self.assertEqual(worker.components[core.Task].target_y, 20)

    def test_worker_refills_dispenser(self):
        """Verify that a worker refills a nearby dispenser when collecting balls."""
        world = tcod.ecs.World()
        manager = world.new_entity()
        manager.tags.add("manager")
        manager.components[core.Treasury] = core.Treasury(balance=1000)

        bay = world.new_entity()
        bay.components[core.Position] = core.Position(x=20, y=20)
        bay.components[core.Zone] = core.Zone(zone_type=core.ZoneType.HITTING_BAY)
        bay.components[core.BallPile] = core.BallPile(count=20)
        bay.tags.add("ball_collection_target")

        dispenser = world.new_entity()
        dispenser.components[core.Position] = core.Position(x=20, y=22)
        dispenser.components[core.Placeable] = core.Placeable(
            placeable_type=core.PlaceableType.BALL_DISPENSER,
            ball_count=0,
            max_balls=50
        )

        worker = world.new_entity()
        worker.components[core.Position] = core.Position(x=20, y=20)
        worker.components[core.Worker] = core.Worker(state=core.WorkerState.MOVING)
        worker.components[core.Fatigue] = core.Fatigue(level=0)
        worker.components[core.Task] = core.Task(target_x=20, target_y=20)

        system = BallCollectionSystem()
        system.update(world)

        self.assertEqual(bay.components[core.BallPile].count, 0)
        self.assertGreater(dispenser.components[core.Placeable].ball_count, 0)
        self.assertTrue(dispenser.components[core.Placeable].operational)


if __name__ == '__main__':
    unittest.main()
