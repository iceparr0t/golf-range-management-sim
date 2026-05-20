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
        golfer.components[core.Golfer] = core.Golfer(state=core.GolferState.PAYING, skill=core.GolferSkill.INTERMEDIATE)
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


class TestGolferSkillBayPreference(unittest.TestCase):
    """Test suite for skill-based bay preference."""

    def setUp(self):
        self.world = tcod.ecs.World()
        self.manager = self.world.new_entity()
        self.manager.tags.add("manager")
        self.manager.components[core.MessageLog] = core.MessageLog(messages=[])
        self.manager.components[core.Treasury] = core.Treasury(balance=0)

        # Create MAT bay
        self.mat_bay = self.world.new_entity()
        self.mat_bay.components[core.Position] = core.Position(x=20, y=10)
        self.mat_bay.components[core.Zone] = core.Zone(zone_type=core.ZoneType.HITTING_BAY)
        self.mat_bay.components[core.Turf] = core.Turf(
            turf_type=core.TurfType.MAT, state=core.TurfState.MATURE, health=100, wear=0
        )

        # Create GRASS bay
        self.grass_bay = self.world.new_entity()
        self.grass_bay.components[core.Position] = core.Position(x=20, y=12)
        self.grass_bay.components[core.Zone] = core.Zone(zone_type=core.ZoneType.HITTING_BAY)
        self.grass_bay.components[core.Turf] = core.Turf(
            turf_type=core.TurfType.GRASS, state=core.TurfState.MATURE, health=80, wear=0
        )

        # Create DRIVING_RANGE bay
        self.dr_bay = self.world.new_entity()
        self.dr_bay.components[core.Position] = core.Position(x=20, y=14)
        self.dr_bay.components[core.Zone] = core.Zone(zone_type=core.ZoneType.DRIVING_RANGE)
        self.dr_bay.components[core.Turf] = core.Turf(
            turf_type=core.TurfType.GRASS, state=core.TurfState.MATURE, health=95, wear=0
        )

    def _setup_pro_shop(self):
        """Create a pro shop with counter."""
        shop = self.world.new_entity()
        shop.components[core.Position] = core.Position(x=5, y=5)
        shop.components[core.Zone] = core.Zone(zone_type=core.ZoneType.PRO_SHOP)
        shop.tags.add("operational")
        shop.tags.add("payment_area")

        counter = self.world.new_entity()
        counter.components[core.Position] = core.Position(x=5, y=5)
        counter.components[core.Counter] = core.Counter()
        counter.tags.add("staffed")

    def test_beginner_prefers_mat(self):
        """Verify beginners prefer MAT bays."""
        self._setup_pro_shop()
        golfer = self.world.new_entity()
        golfer.components[core.Position] = core.Position(x=5, y=6)
        golfer.components[core.Golfer] = core.Golfer(
            state=core.GolferState.PAYING, skill=core.GolferSkill.BEGINNER
        )
        golfer.tags.add("paid")

        ai_system = GolferAISystem()
        ai_system.update(self.world)

        # Should be assigned to the MAT bay
        self.assertEqual(golfer.components[core.Golfer].state, core.GolferState.HITTING)
        task = golfer.components[core.Task]
        # MAT bay is at (20, 10), so target is (19, 10)
        self.assertEqual(task.target_x, 19)
        self.assertEqual(task.target_y, 10)

    def test_pro_prefers_driving_range(self):
        """Verify PROs prefer DRIVING_RANGE or GRASS bays."""
        self._setup_pro_shop()
        golfer = self.world.new_entity()
        golfer.components[core.Position] = core.Position(x=5, y=6)
        golfer.components[core.Golfer] = core.Golfer(
            state=core.GolferState.PAYING, skill=core.GolferSkill.PRO
        )
        golfer.tags.add("paid")

        ai_system = GolferAISystem()
        ai_system.update(self.world)

        # Should be assigned to the DR bay (highest score for pro)
        self.assertEqual(golfer.components[core.Golfer].state, core.GolferState.HITTING)
        task = golfer.components[core.Task]
        # DR bay is at (20, 14), so target is (19, 14)
        self.assertEqual(task.target_x, 19)
        self.assertEqual(task.target_y, 14)


class TestProTipping(unittest.TestCase):
    """Test suite for pro golfer tipping behavior."""

    def setUp(self):
        self.world = tcod.ecs.World()
        self.manager = self.world.new_entity()
        self.manager.tags.add("manager")
        self.manager.components[core.Treasury] = core.Treasury(balance=0)
        self.manager.components[core.MessageLog] = core.MessageLog(messages=[])

    def _create_paying_golfer(self, skill, x=10, y=11):
        """Helper to create a golfer at payment position."""
        shop = self.world.new_entity()
        shop.components[core.Position] = core.Position(x=10, y=10)
        shop.components[core.Zone] = core.Zone(zone_type=core.ZoneType.PRO_SHOP)
        shop.tags.add("operational")
        shop.tags.add("payment_area")

        counter = self.world.new_entity()
        counter.components[core.Position] = core.Position(x=10, y=10)
        counter.components[core.Counter] = core.Counter()

        golfer = self.world.new_entity()
        golfer.components[core.Position] = core.Position(x=x, y=y)
        golfer.components[core.Golfer] = core.Golfer(state=core.GolferState.PAYING, skill=skill)
        return golfer

    def test_pro_tips_on_payment(self):
        """Verify that PRO golfers leave a tip on payment."""
        golfer = self._create_paying_golfer(core.GolferSkill.PRO)
        
        economy_system = EconomySystem()
        economy_system.update(self.world)
        
        # Should have paid bucket price + tip
        total_balance = self.manager.components[core.Treasury].balance
        self.assertGreater(total_balance, constants.BALL_BUCKET_PRICE,
                          "PRO golfer should leave a tip")
        tip_found = any("tip" in msg.lower() for msg in self.manager.components[core.MessageLog].messages)
        self.assertTrue(tip_found, "Tipping message should be logged")

    def test_beginner_does_not_tip(self):
        """Verify that beginner golfers do not leave a tip."""
        golfer = self._create_paying_golfer(core.GolferSkill.BEGINNER)
        
        economy_system = EconomySystem()
        economy_system.update(self.world)
        
        total_balance = self.manager.components[core.Treasury].balance
        self.assertEqual(total_balance, constants.BALL_BUCKET_PRICE,
                        "Beginner golfer should only pay the bucket price")

    def test_intermediate_does_not_tip(self):
        """Verify that intermediate golfers do not leave a tip."""
        golfer = self._create_paying_golfer(core.GolferSkill.INTERMEDIATE)
        
        economy_system = EconomySystem()
        economy_system.update(self.world)
        
        total_balance = self.manager.components[core.Treasury].balance
        self.assertEqual(total_balance, constants.BALL_BUCKET_PRICE,
                        "Intermediate golfer should only pay the bucket price")


class TestSessionDurationMultiplier(unittest.TestCase):
    """Test suite for skill-based session duration adjustments."""

    def test_beginner_shorter_session(self):
        """Verify that beginners have shorter sessions (x0.7)."""
        world = tcod.ecs.World()
        golfer = world.new_entity()
        golfer.components[core.Position] = core.Position(x=0, y=0)
        golfer.components[core.Golfer] = core.Golfer(state=core.GolferState.HITTING, skill=core.GolferSkill.BEGINNER)
        bay = world.new_entity()
        bay.components[core.Zone] = core.Zone(zone_type=core.ZoneType.HITTING_BAY)
        golfer.relation_tag[core.UsageTimer] = bay

        session_system = SessionSystem()
        session_system.update(world)

        expected_duration = int(constants.GOLFER_HITTING_DURATION * 0.7)
        timer = golfer.components[core.UsageTimer]
        # Timer is decremented by 1 on the same tick it's created
        self.assertEqual(timer.remaining, expected_duration - 1)

    def test_pro_longer_session(self):
        """Verify that pros have longer sessions (x1.3)."""
        world = tcod.ecs.World()
        golfer = world.new_entity()
        golfer.components[core.Position] = core.Position(x=0, y=0)
        golfer.components[core.Golfer] = core.Golfer(state=core.GolferState.HITTING, skill=core.GolferSkill.PRO)
        bay = world.new_entity()
        bay.components[core.Zone] = core.Zone(zone_type=core.ZoneType.HITTING_BAY)
        golfer.relation_tag[core.UsageTimer] = bay

        session_system = SessionSystem()
        session_system.update(world)

        expected_duration = int(constants.GOLFER_HITTING_DURATION * 1.3)
        timer = golfer.components[core.UsageTimer]
        self.assertEqual(timer.remaining, expected_duration - 1)

    def test_intermediate_default_session(self):
        """Verify that intermediate golfers have standard session duration."""
        world = tcod.ecs.World()
        golfer = world.new_entity()
        golfer.components[core.Position] = core.Position(x=0, y=0)
        golfer.components[core.Golfer] = core.Golfer(state=core.GolferState.HITTING, skill=core.GolferSkill.INTERMEDIATE)
        bay = world.new_entity()
        bay.components[core.Zone] = core.Zone(zone_type=core.ZoneType.HITTING_BAY)
        golfer.relation_tag[core.UsageTimer] = bay

        session_system = SessionSystem()
        session_system.update(world)

        expected_duration = constants.GOLFER_HITTING_DURATION
        timer = golfer.components[core.UsageTimer]
        self.assertEqual(timer.remaining, expected_duration - 1)


if __name__ == '__main__':
    unittest.main()
