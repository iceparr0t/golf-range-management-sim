"""Tests for the economy system and treasury."""

import unittest
import tcod.ecs
from src.main import init_world
from src.components import core
from src import constants

class TestEconomy(unittest.TestCase):
    """Test suite for validating treasury and financial logic."""

    def test_treasury_initialization(self):
        """Verify that the world manager has a treasury with initial balance."""
        from src import constants
        world = init_world()
        manager = list(world.Q.all_of(tags=["manager"]))[0]
        
        self.assertIn(core.Treasury, manager.components)
        self.assertEqual(manager.components[core.Treasury].balance, constants.INITIAL_TREASURY_BALANCE)

    def test_payment_area_identification(self):
        """Verify that pro-shop zones are tagged as payment areas when complete."""
        from src.systems.construction import ConstructionSystem
        world = tcod.ecs.World()
        
        # Setup manager/treasury
        manager = world.new_entity()
        manager.tags.add("manager")
        manager.components[core.Treasury] = core.Treasury(balance=0)
        
        site = world.new_entity()
        site.components[core.Position] = core.Position(x=10, y=10)
        site.components[core.Zone] = core.Zone(zone_type=core.ZoneType.PRO_SHOP)
        site.components[core.BuildingSite] = core.BuildingSite(progress=99, effort=100)
        
        # Add Counter and Walls
        counter = world.new_entity()
        counter.components[core.Position] = core.Position(x=10, y=10)
        counter.components[core.Counter] = core.Counter()
        counter.components[core.BuildingSite] = core.BuildingSite(progress=100, effort=100) # Finish counter too
        for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
            wall = world.new_entity()
            wall.components[core.Position] = core.Position(x=10+dx, y=10+dy)
            wall.components[core.Renderable] = core.Renderable(char="#", color=(0,0,0))

        # Worker to finish it
        worker = world.new_entity()
        worker.components[core.Position] = core.Position(x=10, y=11)
        worker.components[core.Worker] = core.Worker()
        worker.components[core.Fatigue] = core.Fatigue(level=0)
        # Reach 1 to finish (10,10) from (10,11)
        worker.components[core.Task] = core.Task(target_x=10, target_y=10, reach=1)
        
        system = ConstructionSystem()
        from src.systems.validation import ProShopValidationSystem
        from src.systems.golfer_ai import EconomySystem
        val_system = ProShopValidationSystem()
        
        system.update(world) # Progress 99 -> 100
        system.update(world) # Completion logic runs -> adds payment_area
        val_system.update(world) # adds operational
    
        # Test payment position
        golfer = world.new_entity()
        golfer.components[core.Position] = core.Position(x=10, y=11) # in front
        golfer.components[core.Golfer] = core.Golfer(state=core.GolferState.PAYING)
        
        eco_system = EconomySystem()
        eco_system.update(world)
        self.assertIn("paid", golfer.tags)
        self.assertEqual(manager.components[core.Treasury].balance, constants.BALL_BUCKET_PRICE)
        
        pro_shops = list(world.Q.all_of(
            components=[core.Position, core.Zone],
            tags=["payment_area", "operational"]
        ))
        
        self.assertGreater(len(pro_shops), 0, "No payment areas found after completion")

    def test_premium_transaction_requires_staff(self):
        """Verify that premium items require a staffed counter."""
        world = tcod.ecs.World()
        from src.systems.golfer_ai import EconomySystem
        # Setup manager/treasury
        manager = world.new_entity()
        manager.tags.add("manager")
        manager.components[core.Treasury] = core.Treasury(balance=0)
        manager.components[core.MessageLog] = core.MessageLog(messages=[])
        
        # Operational Shop
        shop = world.new_entity()
        shop.components[core.Position] = core.Position(x=10, y=10)
        shop.components[core.Zone] = core.Zone(zone_type=core.ZoneType.PRO_SHOP)
        shop.tags.add("payment_area")
        shop.tags.add("operational")
        
        counter = world.new_entity()
        counter.components[core.Position] = core.Position(x=10, y=10)
        counter.components[core.Counter] = core.Counter()
        
        # Golfer with PREMIUM transaction
        golfer = world.new_entity()
        golfer.components[core.Position] = core.Position(x=10, y=11) # in front of (10,10)
        golfer.components[core.Golfer] = core.Golfer(state=core.GolferState.PAYING)
        golfer.components[core.PendingTransaction] = core.PendingTransaction(transaction_type=core.TransactionType.PREMIUM)
        
        system = EconomySystem()
        
        # 1. Update without staff (should NOT pay)
        system.update(world)
        self.assertNotIn("paid", golfer.tags)
        self.assertEqual(manager.components[core.Treasury].balance, 0)
        
        # 2. Add staff
        counter.tags.add("staffed")
        system.update(world)
        self.assertIn("paid", golfer.tags)
        self.assertEqual(manager.components[core.Treasury].balance, constants.PREMIUM_ITEM_PRICE)
        
        # Check for Floating Indicator
        indicators = list(world.Q.all_of(components=[core.FloatingIndicator, core.Position]))
        self.assertEqual(len(indicators), 1)
        self.assertEqual(indicators[0].components[core.Renderable].char, "+")

if __name__ == '__main__':
    unittest.main()
