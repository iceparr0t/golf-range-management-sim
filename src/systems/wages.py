"""System for deducting staff wages from the treasury."""

import tcod.ecs
from src.components import core
from src import constants


class WageSystem:
    """System responsible for periodic wage deductions."""

    def __init__(self):
        self._tick_counter = 0

    def update(self, world: tcod.ecs.World) -> None:
        """Tick the wage counter and deduct wages when interval reached.

        Args:
            world: The ECS world.
        """
        self._tick_counter += 1

        if self._tick_counter < constants.WAGE_TICK_INTERVAL:
            return

        self._tick_counter = 0

        workers = list(world.Q.all_of(components=[core.Worker]))
        if not workers:
            return

        total_wages = len(workers) * constants.WORKER_DAILY_WAGE

        manager = list(world.Q.all_of(tags=["manager"]))[0]
        if core.Treasury not in manager.components:
            return

        treasury = manager.components[core.Treasury]
        treasury.balance -= total_wages

        if core.MessageLog in manager.components:
            manager.components[core.MessageLog].messages.append(
                f"Paid ${total_wages} in wages for {len(workers)} staff."
            )
