"""Tests for golfer secondary needs system (thirst/post-session purchases)."""

import unittest
import tcod.ecs
from src.components import core
from src.systems.golfer_needs import GolferNeedsSystem
from src import constants


class TestGolferNeeds(unittest.TestCase):
    """Test suite for validating golfer secondary needs behavior."""

    def _setup_world(self):
        """Create a minimal world with manager and operational pro-shop."""
        world = tcod.ecs.World()
        manager = world.new_entity()
        manager.tags.add("manager")
        manager.components[core.Treasury] = core.Treasury(balance=1000)
        manager.components[core.SatisfactionTracker] = core.SatisfactionTracker()
        manager.components[core.MessageLog] = core.MessageLog(messages=[])

        shop = world.new_entity()
        shop.components[core.Position] = core.Position(x=10, y=10)
        shop.components[core.Zone] = core.Zone(zone_type=core.ZoneType.PRO_SHOP)
        shop.tags.add("operational")
        shop.tags.add("payment_area")

        counter = world.new_entity()
        counter.components[core.Position] = core.Position(x=10, y=10)
        counter.components[core.Counter] = core.Counter()
        counter.tags.add("staffed")

        return world

    def test_needs_component_defaults(self):
        """Verify GolferNeeds component has correct defaults."""
        needs = core.GolferNeeds()
        self.assertGreaterEqual(needs.thirst, 0)
        self.assertLessEqual(needs.thirst, 100)
        self.assertFalse(needs.purchased_secondary)

    def test_golfer_leaving_without_thirst(self):
        """Verify a golfer with low thirst just leaves."""
        world = self._setup_world()
        golfer = world.new_entity()
        golfer.components[core.Position] = core.Position(x=0, y=10)
        golfer.components[core.Golfer] = core.Golfer(state=core.GolferState.LEAVING)
        golfer.components[core.GolferNeeds] = core.GolferNeeds(thirst=20)

        system = GolferNeedsSystem()
        system.update(world)

        # No purchase made, still marked as leaving
        self.assertEqual(golfer.components[core.Golfer].state, core.GolferState.LEAVING)

    def test_golfer_with_high_thirst_goes_to_counter(self):
        """Verify a thirsty golfer transitions to SECONDARY_PURCHASE state."""
        world = self._setup_world()
        golfer = world.new_entity()
        golfer.components[core.Position] = core.Position(x=5, y=10)
        golfer.components[core.Golfer] = core.Golfer(state=core.GolferState.LEAVING)
        golfer.components[core.GolferNeeds] = core.GolferNeeds(thirst=70)

        system = GolferNeedsSystem()
        system.update(world)

        # Golfer should be assigned task to counter
        self.assertIn(core.Task, golfer.components)

    def test_secondary_purchase_adds_to_treasury(self):
        """Verify that a secondary purchase at the counter adds to treasury."""
        world = self._setup_world()
        manager = list(world.Q.all_of(tags=["manager"]))[0]

        golfer = world.new_entity()
        golfer.components[core.Position] = core.Position(x=10, y=11)
        golfer.components[core.Golfer] = core.Golfer(state=core.GolferState.SECONDARY_PURCHASE)
        golfer.components[core.GolferNeeds] = core.GolferNeeds(thirst=70)

        system = GolferNeedsSystem()
        system.update(world)

        self.assertIn("paid_secondary", golfer.tags)
        initial_balance = 1000
        self.assertEqual(
            manager.components[core.Treasury].balance,
            initial_balance + manager.components[core.Treasury].premium_price
        )


if __name__ == '__main__':
    unittest.main()
