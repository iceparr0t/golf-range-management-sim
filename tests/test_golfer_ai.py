"""Tests for golfer AI and economy interaction."""

import unittest
import tcod.ecs
from src.systems.golfer_ai import GolferAISystem, EconomySystem, SessionSystem, cleanup_destroyed_entities
from src.components import core
from src import constants

class TestGolferAI(unittest.TestCase):
    """Test suite for NPC golfer behavior."""

    def test_golfer_payment_flow(self):
        """Verify that a golfer moves to pro-shop and pays."""
        world = tcod.ecs.World()
        
        manager = world.new_entity()
        manager.tags.add("manager")
        manager.components[core.Treasury] = core.Treasury(balance=0)
        
        pro_shop = world.new_entity()
        pro_shop.components[core.Position] = core.Position(x=10, y=10)
        pro_shop.components[core.Zone] = core.Zone(zone_type=core.ZoneType.PRO_SHOP)
        pro_shop.tags.add("payment_area")
        pro_shop.tags.add("operational")
        
        counter = world.new_entity()
        counter.components[core.Position] = core.Position(x=10, y=10)
        counter.components[core.Counter] = core.Counter()
        
        # Add a usable Hitting Bay (otherwise golfers won't enter)
        bay = world.new_entity()
        bay.components[core.Position] = core.Position(x=20, y=20)
        bay.components[core.Zone] = core.Zone(zone_type=core.ZoneType.HITTING_BAY)
        # MATURE turf
        bay.components[core.Turf] = core.Turf(turf_type=core.TurfType.MAT, state=core.TurfState.MATURE)
        
        golfer = world.new_entity()
        golfer.components[core.Position] = core.Position(x=0, y=0)
        golfer.components[core.Golfer] = core.Golfer(state=core.GolferState.ENTERING)
        golfer.tags.add("golfer")
        
        ai_system = GolferAISystem()
        economy_system = EconomySystem()
        
        ai_system.update(world)
        self.assertIn(core.Task, golfer.components)
        # Target should be 10, 11 (in front of counter at 10, 10)
        task = golfer.components[core.Task]
        self.assertEqual(task.target_x, 10)
        self.assertEqual(task.target_y, 11)
        
        golfer.components[core.Position] = core.Position(x=10, y=11)
        economy_system.update(world)
        self.assertEqual(manager.components[core.Treasury].balance, constants.BALL_BUCKET_PRICE)
        self.assertIn("paid", golfer.tags)
        self.assertNotIn(core.Task, golfer.components)

    def test_golfer_hitting_session(self):
        """Verify that a paid golfer finds a bay and hits balls."""
        world = tcod.ecs.World()
        
        bay = world.new_entity()
        bay.components[core.Position] = core.Position(x=20, y=20)
        bay.components[core.Zone] = core.Zone(zone_type=core.ZoneType.HITTING_BAY)
        bay.components[core.BuildingSite] = core.BuildingSite(progress=100, effort=100)
        
        golfer = world.new_entity()
        golfer.components[core.Position] = core.Position(x=10, y=10)
        golfer.components[core.Golfer] = core.Golfer(state=core.GolferState.PAYING)
        golfer.tags.add("paid")
        
        ai_system = GolferAISystem()
        session_system = SessionSystem()
        
        # 1. Assign bay task
        ai_system.update(world)
        self.assertEqual(golfer.components[core.Golfer].state, core.GolferState.HITTING)
        self.assertIn(core.Task, golfer.components)
        self.assertIn("occupied", bay.tags)
        
        # 2. Timer should NOT start yet (still has task)
        session_system.update(world)
        self.assertNotIn(core.UsageTimer, golfer.components)
        
        # 3. Arrive at bay (adjacent target is x-1)
        golfer.components[core.Position] = core.Position(x=19, y=20)
        ai_system.update(world) # Should detect arrival and clear task
        self.assertNotIn(core.Task, golfer.components)
        
        # 4. Timer should start now
        session_system.update(world)
        self.assertIn(core.UsageTimer, golfer.components)
        # It ticks immediately on first update
        self.assertEqual(golfer.components[core.UsageTimer].remaining, constants.GOLFER_HITTING_DURATION - 1)
        
        # 5. Fast forward session
        golfer.components[core.UsageTimer] = core.UsageTimer(remaining=1)
        session_system.update(world) # 1 -> 0
        session_system.update(world) # 0 -> LEAVING + release bay
        
        self.assertEqual(golfer.components[core.Golfer].state, core.GolferState.LEAVING)
        self.assertNotIn("occupied", bay.tags)

    def test_golfer_departure(self):
        """Verify that a golfer leaves and is marked for destruction."""
        world = tcod.ecs.World()
        golfer = world.new_entity()
        golfer.components[core.Position] = core.Position(x=10, y=10)
        golfer.components[core.Golfer] = core.Golfer(state=core.GolferState.LEAVING)
        golfer.tags.add("golfer")
        
        ai_system = GolferAISystem()
        
        ai_system.update(world)
        self.assertIn(core.Task, golfer.components)
        self.assertEqual(golfer.components[core.Task].target_x, 0)
        
        golfer.components[core.Position] = core.Position(x=0, y=10)
        ai_system.update(world)
        self.assertIn("destroyed", golfer.tags)
        
        cleanup_destroyed_entities(world)
        self.assertEqual(len(golfer.components), 0)

if __name__ == '__main__':
    unittest.main()
