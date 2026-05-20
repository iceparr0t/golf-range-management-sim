"""Tests for dynamic pricing controls."""

import unittest
import tcod.ecs
from src.main import init_world, handle_selection_input
from src.components import core
from src import constants
from src.systems.golfer_ai import EconomySystem


class TestDynamicPricing(unittest.TestCase):
    """Test suite for validating runtime price adjustment."""

    def test_treasury_has_price_fields(self):
        """Verify that Treasury exposes bucket_price and premium_price."""
        world = init_world()
        manager = list(world.Q.all_of(tags=["manager"]))[0]
        treasury = manager.components[core.Treasury]
        self.assertEqual(treasury.bucket_price, constants.BALL_BUCKET_PRICE)
        self.assertEqual(treasury.premium_price, constants.PREMIUM_ITEM_PRICE)

    def test_golfer_pays_dynamic_bucket_price(self):
        """Verify that golfers pay the current bucket_price from Treasury."""
        world = init_world()
        manager = list(world.Q.all_of(tags=["manager"]))[0]
        treasury = manager.components[core.Treasury]
        treasury.bucket_price = 25  # Change from default

        # Setup operational shop
        shop = world.new_entity()
        shop.components[core.Position] = core.Position(x=10, y=10)
        shop.components[core.Zone] = core.Zone(zone_type=core.ZoneType.PRO_SHOP)
        shop.tags.add("operational")
        shop.tags.add("payment_area")

        counter = world.new_entity()
        counter.components[core.Position] = core.Position(x=10, y=10)
        counter.components[core.Counter] = core.Counter()

        golfer = world.new_entity()
        golfer.components[core.Position] = core.Position(x=10, y=11)
        golfer.components[core.Golfer] = core.Golfer(state=core.GolferState.PAYING)

        system = EconomySystem()
        system.update(world)

        self.assertEqual(treasury.balance, constants.INITIAL_TREASURY_BALANCE + 25)
        self.assertIn("paid", golfer.tags)

    def test_golfer_pays_dynamic_premium_price(self):
        """Verify that premium transactions use premium_price from Treasury."""
        world = tcod.ecs.World()
        manager = world.new_entity()
        manager.tags.add("manager")
        manager.components[core.Treasury] = core.Treasury(balance=0)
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

        golfer = world.new_entity()
        golfer.components[core.Position] = core.Position(x=10, y=11)
        golfer.components[core.Golfer] = core.Golfer(state=core.GolferState.PAYING)
        golfer.components[core.PendingTransaction] = core.PendingTransaction(
            transaction_type=core.TransactionType.PREMIUM
        )

        # Set custom premium price
        manager.components[core.Treasury].premium_price = 75

        system = EconomySystem()
        system.update(world)

        self.assertEqual(manager.components[core.Treasury].balance, 75)

    def test_increase_bucket_price(self):
        """Verify that pressing PLUS increases bucket_price by 5."""
        world = init_world()
        manager = list(world.Q.all_of(tags=["manager"]))[0]
        cursor = list(world.Q.all_of(tags=["cursor"]))[0]
        import tcod.event
        event = tcod.event.KeyDown(scancode=0, sym=tcod.event.KeySym.PLUS, mod=tcod.event.Modifier.NONE, repeat=False)
        handle_selection_input(world, cursor, event)
        self.assertEqual(manager.components[core.Treasury].bucket_price, constants.BALL_BUCKET_PRICE + 5)

    def test_decrease_bucket_price(self):
        """Verify that pressing MINUS decreases bucket_price by 5 (min 5)."""
        world = init_world()
        manager = list(world.Q.all_of(tags=["manager"]))[0]
        cursor = list(world.Q.all_of(tags=["cursor"]))[0]
        import tcod.event
        event = tcod.event.KeyDown(scancode=0, sym=tcod.event.KeySym.MINUS, mod=tcod.event.Modifier.NONE, repeat=False)
        handle_selection_input(world, cursor, event)
        self.assertEqual(manager.components[core.Treasury].bucket_price, constants.BALL_BUCKET_PRICE - 5)

    def test_bucket_price_floor(self):
        """Verify that bucket_price cannot go below 5."""
        world = init_world()
        manager = list(world.Q.all_of(tags=["manager"]))[0]
        cursor = list(world.Q.all_of(tags=["cursor"]))[0]
        manager.components[core.Treasury].bucket_price = 5
        import tcod.event
        event = tcod.event.KeyDown(scancode=0, sym=tcod.event.KeySym.MINUS, mod=tcod.event.Modifier.NONE, repeat=False)
        handle_selection_input(world, cursor, event)
        self.assertEqual(manager.components[core.Treasury].bucket_price, 5)


if __name__ == '__main__':
    unittest.main()