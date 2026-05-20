"""Tests for staff wage system and operating costs."""

import unittest
import tcod.ecs
from src.components import core
from src.systems.wages import WageSystem
from src import constants


class TestWageSystem(unittest.TestCase):
    """Test suite for validating staff wage deduction logic."""

    def _setup_world(self, worker_count=1, balance=1000):
        """Helper to create a world with manager and workers."""
        world = tcod.ecs.World()

        manager = world.new_entity()
        manager.tags.add("manager")
        manager.components[core.Treasury] = core.Treasury(balance=balance)

        for i in range(worker_count):
            worker = world.new_entity()
            worker.components[core.Position] = core.Position(x=5, y=5)
            worker.components[core.Worker] = core.Worker(state=core.WorkerState.IDLE)
            worker.components[core.Fatigue] = core.Fatigue(level=0)

        return world

    def test_wage_deduction_after_interval(self):
        """Verify that wages are deducted after WAGE_TICK_INTERVAL ticks."""
        world = self._setup_world(worker_count=1, balance=1000)
        system = WageSystem()

        for _ in range(constants.WAGE_TICK_INTERVAL - 1):
            system.update(world)

        manager = list(world.Q.all_of(tags=["manager"]))[0]
        self.assertEqual(manager.components[core.Treasury].balance, 1000)

        system.update(world)  # Triggers wage tick
        self.assertEqual(
            manager.components[core.Treasury].balance,
            1000 - constants.WORKER_DAILY_WAGE
        )

    def test_wage_deduction_for_multiple_workers(self):
        """Verify that wages scale with worker count."""
        world = self._setup_world(worker_count=3, balance=5000)
        system = WageSystem()

        for _ in range(constants.WAGE_TICK_INTERVAL):
            system.update(world)

        manager = list(world.Q.all_of(tags=["manager"]))[0]
        self.assertEqual(
            manager.components[core.Treasury].balance,
            5000 - (3 * constants.WORKER_DAILY_WAGE)
        )

    def test_no_wage_deduction_before_interval(self):
        """Verify that no wages are deducted before the interval."""
        world = self._setup_world(worker_count=2, balance=2000)
        system = WageSystem()

        for _ in range(constants.WAGE_TICK_INTERVAL // 2):
            system.update(world)

        manager = list(world.Q.all_of(tags=["manager"]))[0]
        self.assertEqual(manager.components[core.Treasury].balance, 2000)

    def test_negative_balance_allowed(self):
        """Verify that treasury can go negative from wage payments."""
        world = self._setup_world(worker_count=1, balance=5)
        system = WageSystem()

        for _ in range(constants.WAGE_TICK_INTERVAL):
            system.update(world)

        manager = list(world.Q.all_of(tags=["manager"]))[0]
        self.assertLess(manager.components[core.Treasury].balance, 0)

    def test_wage_logs_message(self):
        """Verify that wage payment is logged."""
        world = self._setup_world(worker_count=1, balance=1000)
        manager = list(world.Q.all_of(tags=["manager"]))[0]
        manager.components[core.MessageLog] = core.MessageLog(messages=[])

        system = WageSystem()
        for _ in range(constants.WAGE_TICK_INTERVAL):
            system.update(world)

        messages = manager.components[core.MessageLog].messages
        self.assertTrue(any("wage" in msg.lower() for msg in messages))


if __name__ == '__main__':
    unittest.main()
