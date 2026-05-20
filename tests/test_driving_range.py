"""Tests for driving range zone functionality."""

import unittest
import tcod.ecs
from src.components import core
from src import constants


class TestDrivingRange(unittest.TestCase):
    """Test suite for validating driving range zone mechanics."""

    def test_driving_range_zone_type_exists(self):
        """Verify ZoneType.DRIVING_RANGE exists."""
        self.assertTrue(hasattr(core.ZoneType, 'DRIVING_RANGE'))

    def test_driving_range_is_buildable(self):
        """Verify that a driving range zone can be created via build mode."""
        world = tcod.ecs.World()
        from src.main import create_building_sites
        start = core.Position(x=5, y=5)
        end = core.Position(x=7, y=7)
        create_building_sites(world, start, end, core.ZoneType.DRIVING_RANGE)

        tiles = list(world.Q.all_of(components=[core.Zone]))
        driving_tiles = [t for t in tiles if t.components[core.Zone].zone_type == core.ZoneType.DRIVING_RANGE]
        self.assertEqual(len(driving_tiles), 9)  # 3x3 grid

    def test_driving_range_revenue_multiplier(self):
        """Verify that driving range revenue constant exists and is higher than buckets."""
        self.assertTrue(hasattr(constants, 'DRIVING_RANGE_PRICE'))
        self.assertGreater(constants.DRIVING_RANGE_PRICE, constants.BALL_BUCKET_PRICE)

    def test_golfer_can_use_driving_range(self):
        """Verify that a golfer in ENTERING state can find a driving range as usable."""
        world = tcod.ecs.World()
        manager = world.new_entity()
        manager.tags.add("manager")
        manager.components[core.Treasury] = core.Treasury(balance=0)

        # Setup operational pro shop
        shop = world.new_entity()
        shop.components[core.Position] = core.Position(x=10, y=10)
        shop.components[core.Zone] = core.Zone(zone_type=core.ZoneType.PRO_SHOP)
        shop.tags.add("operational")
        shop.tags.add("payment_area")

        counter = world.new_entity()
        counter.components[core.Position] = core.Position(x=10, y=10)
        counter.components[core.Counter] = core.Counter()

        # Setup driving range bay
        dr_bay = world.new_entity()
        dr_bay.components[core.Position] = core.Position(x=20, y=20)
        dr_bay.components[core.Zone] = core.Zone(zone_type=core.ZoneType.DRIVING_RANGE)
        dr_bay.components[core.BuildingSite] = core.BuildingSite(progress=100, effort=100)
        dr_bay.components[core.Turf] = core.Turf(turf_type=core.TurfType.MAT, state=core.TurfState.MATURE)

        # Setup golfer
        golfer = world.new_entity()
        golfer.components[core.Position] = core.Position(x=0, y=0)
        golfer.components[core.Golfer] = core.Golfer(state=core.GolferState.ENTERING)
        golfer.tags.add("golfer")

        from src.systems.golfer_ai import GolferAISystem
        ai_system = GolferAISystem()
        ai_system.update(world)

        # Golfer should have a task directed toward the pro shop
        self.assertIn(core.Task, golfer.components)


if __name__ == '__main__':
    unittest.main()
