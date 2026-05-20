"""System for managing worker fatigue and rest mechanics."""

import tcod.ecs
from src.components import core
from src import constants


class FatigueSystem:
    """System responsible for updating worker fatigue levels."""

    def update(self, world: tcod.ecs.World) -> None:
        """Update fatigue for all workers based on their state.

        BUSY/MOVING: gain fatigue
        IDLE at base: recover fatigue
        NEEDS_REST: mark for recovery

        Args:
            world: The ECS world.
        """
        for entity in list(world.Q.all_of(components=[core.Worker, core.Fatigue, core.Position])):
            worker = entity.components[core.Worker]
            fatigue = entity.components[core.Fatigue]
            pos = entity.components[core.Position]

            if worker.state in (core.WorkerState.BUSY, core.WorkerState.MOVING):
                fatigue.level = min(
                    constants.FATIGUE_MAX,
                    fatigue.level + constants.FATIGUE_GAIN_RATE
                )
                if fatigue.level >= constants.FATIGUE_THRESHOLD:
                    worker.state = core.WorkerState.NEEDS_REST

            elif worker.state == core.WorkerState.IDLE:
                at_base = (
                    pos.x == constants.BASE_POS_X
                    and pos.y == constants.BASE_POS_Y
                )
                if at_base and fatigue.level > 0:
                    fatigue.level = max(0, fatigue.level - constants.FATIGUE_RECOVERY_RATE)
                    if fatigue.level == 0 and core.Task not in entity.components:
                        worker.state = core.WorkerState.IDLE

            elif worker.state == core.WorkerState.NEEDS_REST:
                at_base = (
                    pos.x == constants.BASE_POS_X
                    and pos.y == constants.BASE_POS_Y
                )
                if at_base:
                    fatigue.level = max(0, fatigue.level - constants.FATIGUE_RECOVERY_RATE)
                    if fatigue.level == 0 and core.Task not in entity.components:
                        worker.state = core.WorkerState.IDLE
