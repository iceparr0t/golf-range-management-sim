"""Tests for golfer AI and economy interaction."""

import unittest
import tcod.ecs
from src.systems.golfer_ai import GolferAISystem
from src.systems.golfer_ai import EconomySystem
from src.components import core

class TestGolferAI(unittest.TestCase):
    """Test suite for NPC golfer behavior."""

    def test_golfer_payment_flow(self):
        """Verify that a golfer moves to pro-shop and pays."""
        world = tcod.ecs.World()
        
        # 1. Setup Manager and Treasury
        manager = world.new_entity()
        manager.tags.add("manager")
        manager.components[core.Treasury] = core.Treasury(balance=0)
        
        # 2. Setup Pro-Shop (Payment Area)
        pro_shop = world.new_entity()
        pro_shop.components[core.Position] = core.Position(x=10, y=10)
        pro_shop.components[core.Zone] = core.Zone(zone_type=core.ZoneType.PRO_SHOP)
        pro_shop.tags.add("payment_area")
        
        # 3. Setup Golfer
        golfer = world.new_entity()
        golfer.components[core.Position] = core.Position(x=0, y=0)
        golfer.components[core.Golfer] = core.Golfer(state=core.GolferState.ENTERING)
        golfer.tags.add("golfer")
        
        ai_system = GolferAISystem()
        economy_system = EconomySystem()
        
        # Tick 1: AI should assign task to move to Pro-Shop
        ai_system.update(world)
        self.assertIn(core.Task, golfer.components)
        self.assertEqual(golfer.components[core.Task].target_x, 10)
        self.assertEqual(golfer.components[core.Task].target_y, 10)
        
        # 4. Move golfer to Pro-Shop
        golfer.components[core.Position] = core.Position(x=10, y=10)
        
        # Tick 2: Economy system should process payment
        economy_system.update(world)
        self.assertEqual(manager.components[core.Treasury].balance, 10) # Assuming 10 per bucket
        self.assertIn("paid", golfer.tags)

    def test_golfer_hitting_session(self):
        """Verify that a paid golfer finds a bay and hits balls."""
        world = tcod.ecs.World()
        
        # 1. Setup Hitting Bay
        bay = world.new_entity()
        bay.components[core.Position] = core.Position(x=20, y=20)
        bay.components[core.Zone] = core.Zone(zone_type=core.ZoneType.HITTING_BAY)
        bay.components[core.BuildingSite] = core.BuildingSite(progress=100, effort=100)
        
        # 2. Setup Paid Golfer
        golfer = world.new_entity()
        golfer.components[core.Position] = core.Position(x=10, y=10)
        golfer.components[core.Golfer] = core.Golfer(state=core.GolferState.PAYING)
        golfer.tags.add("paid")
        
        ai_system = GolferAISystem()
        
        # Tick 1: AI should assign task to move to Hitting Bay
        ai_system.update(world)
        self.assertEqual(golfer.components[core.Golfer].state, core.GolferState.HITTING)
        self.assertIn(core.Task, golfer.components)
        self.assertEqual(golfer.components[core.Task].target_x, 20)
        
        # 3. Move golfer to Bay
        golfer.components[core.Position] = core.Position(x=20, y=20)
        
        # We need a system to handle the session duration
        from src.systems.golfer_ai import SessionSystem
        session_system = SessionSystem()
        
        # First tick at bay should initialize timer
        session_system.update(world)
        self.assertIn(core.UsageTimer, golfer.components)
        initial_time = golfer.components[core.UsageTimer].remaining
        self.assertGreater(initial_time, 0)
        
        # Tick should decrement timer
        session_system.update(world)
        self.assertEqual(golfer.components[core.UsageTimer].remaining, initial_time - 1)

if __name__ == '__main__':
    unittest.main()
