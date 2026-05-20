"""Tests for placeable objects system."""

import unittest
import tcod.ecs
from src.components import core
from src.systems.placeables import PlaceableSystem
from src import constants


class TestPlaceables(unittest.TestCase):
    """Test suite for validating placeable object mechanics."""

    def test_placeable_type_enum(self):
        """Verify PlaceableType enum has expected values."""
        self.assertEqual(core.PlaceableType.BALL_DISPENSER.name, "BALL_DISPENSER")
        self.assertEqual(core.PlaceableType.BALL_WASHER.name, "BALL_WASHER")
        self.assertEqual(core.PlaceableType.BENCH.name, "BENCH")

    def test_placeable_component_defaults(self):
        """Verify Placeable component has correct defaults."""
        p = core.Placeable(placeable_type=core.PlaceableType.BALL_DISPENSER)
        self.assertEqual(p.placeable_type, core.PlaceableType.BALL_DISPENSER)
        self.assertTrue(p.operational)

    def test_satisfaction_bonus_with_dispenser(self):
        """Verify that a hitting bay with a ball dispenser gives satisfaction bonus."""
        world = tcod.ecs.World()
        manager = world.new_entity()
        manager.tags.add("manager")
        manager.components[core.Treasury] = core.Treasury(balance=1000)
        manager.components[core.SatisfactionTracker] = core.SatisfactionTracker()

        bay = world.new_entity()
        bay.components[core.Position] = core.Position(x=20, y=20)
        bay.components[core.Zone] = core.Zone(zone_type=core.ZoneType.HITTING_BAY)
        bay.components[core.BuildingSite] = core.BuildingSite(progress=100, effort=100)
        bay.components[core.Turf] = core.Turf(turf_type=core.TurfType.MAT, state=core.TurfState.MATURE)

        dispenser = world.new_entity()
        dispenser.components[core.Position] = core.Position(x=20, y=20)
        dispenser.components[core.Placeable] = core.Placeable(placeable_type=core.PlaceableType.BALL_DISPENSER)
        dispenser.components[core.BuildingSite] = core.BuildingSite(progress=100, effort=100)

        system = PlaceableSystem()
        bonus = system.get_satisfaction_bonus(world, bay)
        self.assertGreater(bonus, 0)

    def test_satisfaction_no_bonus_without_placeable(self):
        """Verify no bonus without placeables."""
        world = tcod.ecs.World()

        bay = world.new_entity()
        bay.components[core.Position] = core.Position(x=20, y=20)
        bay.components[core.Zone] = core.Zone(zone_type=core.ZoneType.HITTING_BAY)

        system = PlaceableSystem()
        bonus = system.get_satisfaction_bonus(world, bay)
        self.assertEqual(bonus, 0)

    def test_placeable_rendering_chars(self):
        """Verify that each PlaceableType has a distinct render character."""
        expected = {
            core.PlaceableType.BALL_DISPENSER: "D",
            core.PlaceableType.BALL_WASHER: "W",
            core.PlaceableType.BENCH: "b",
        }
        for ptype, char in expected.items():
            self.assertEqual(PlaceableSystem.get_render_char(ptype), char)

    def test_dispenser_depletion(self):
        """Verify that a dispenser near a hitting bay loses balls."""
        world = tcod.ecs.World()
        manager = world.new_entity()
        manager.tags.add("manager")
        manager.components[core.Treasury] = core.Treasury(balance=1000)

        bay = world.new_entity()
        bay.components[core.Position] = core.Position(x=20, y=20)
        bay.components[core.Zone] = core.Zone(zone_type=core.ZoneType.HITTING_BAY)

        dispenser = world.new_entity()
        dispenser.components[core.Position] = core.Position(x=20, y=18)
        dispenser.components[core.Placeable] = core.Placeable(
            placeable_type=core.PlaceableType.BALL_DISPENSER,
            ball_count=15,
            max_balls=15
        )

        golfer = world.new_entity()
        golfer.components[core.Position] = core.Position(x=19, y=20)
        golfer.components[core.Golfer] = core.Golfer(state=core.GolferState.HITTING)
        golfer.components[core.UsageTimer] = core.UsageTimer(remaining=100)
        golfer.relation_tag[core.UsageTimer] = bay

        system = PlaceableSystem()
        for _ in range(10):
            system.update(world)

        placeable = dispenser.components[core.Placeable]
        self.assertLess(placeable.ball_count, 15)
        self.assertTrue(placeable.operational)

    def test_dispenser_goes_non_operational_when_empty(self):
        """Verify that an empty dispenser becomes non-operational."""
        world = tcod.ecs.World()
        manager = world.new_entity()
        manager.tags.add("manager")
        manager.components[core.Treasury] = core.Treasury(balance=1000)

        bay = world.new_entity()
        bay.components[core.Position] = core.Position(x=20, y=20)
        bay.components[core.Zone] = core.Zone(zone_type=core.ZoneType.HITTING_BAY)

        dispenser = world.new_entity()
        dispenser.components[core.Position] = core.Position(x=20, y=18)
        dispenser.components[core.Placeable] = core.Placeable(
            placeable_type=core.PlaceableType.BALL_DISPENSER,
            ball_count=1,
            max_balls=5
        )

        golfer = world.new_entity()
        golfer.components[core.Position] = core.Position(x=19, y=20)
        golfer.components[core.Golfer] = core.Golfer(state=core.GolferState.HITTING)
        golfer.components[core.UsageTimer] = core.UsageTimer(remaining=100)
        golfer.relation_tag[core.UsageTimer] = bay

        system = PlaceableSystem()
        for _ in range(5):
            system.update(world)

        placeable = dispenser.components[core.Placeable]
        self.assertEqual(placeable.ball_count, 0)
        self.assertFalse(placeable.operational)

    def test_washer_degradation(self):
        """Verify that a washer near a hitting bay degrades."""
        world = tcod.ecs.World()
        manager = world.new_entity()
        manager.tags.add("manager")
        manager.components[core.Treasury] = core.Treasury(balance=1000)

        bay = world.new_entity()
        bay.components[core.Position] = core.Position(x=20, y=20)
        bay.components[core.Zone] = core.Zone(zone_type=core.ZoneType.HITTING_BAY)

        washer = world.new_entity()
        washer.components[core.Position] = core.Position(x=20, y=18)
        washer.components[core.Placeable] = core.Placeable(
            placeable_type=core.PlaceableType.BALL_WASHER,
            condition=100.0
        )

        golfer = world.new_entity()
        golfer.components[core.Position] = core.Position(x=19, y=20)
        golfer.components[core.Golfer] = core.Golfer(state=core.GolferState.HITTING)
        golfer.components[core.UsageTimer] = core.UsageTimer(remaining=100)
        golfer.relation_tag[core.UsageTimer] = bay

        system = PlaceableSystem()
        for _ in range(5):
            system.update(world)

        self.assertLess(washer.components[core.Placeable].condition, 100.0)

    def test_washer_goes_non_operational_below_threshold(self):
        """Verify that a degraded washer becomes non-operational."""
        world = tcod.ecs.World()
        manager = world.new_entity()
        manager.tags.add("manager")
        manager.components[core.Treasury] = core.Treasury(balance=1000)

        bay = world.new_entity()
        bay.components[core.Position] = core.Position(x=20, y=20)
        bay.components[core.Zone] = core.Zone(zone_type=core.ZoneType.HITTING_BAY)

        washer = world.new_entity()
        washer.components[core.Position] = core.Position(x=20, y=18)
        washer.components[core.Placeable] = core.Placeable(
            placeable_type=core.PlaceableType.BALL_WASHER,
            condition=55.0
        )

        golfer = world.new_entity()
        golfer.components[core.Position] = core.Position(x=19, y=20)
        golfer.components[core.Golfer] = core.Golfer(state=core.GolferState.HITTING)
        golfer.components[core.UsageTimer] = core.UsageTimer(remaining=100)
        golfer.relation_tag[core.UsageTimer] = bay

        system = PlaceableSystem()
        for _ in range(100):
            system.update(world)

        self.assertFalse(washer.components[core.Placeable].operational)


if __name__ == '__main__':
    unittest.main()
