"""System for managing worker fatigue and rest mechanics."""

import tcod.ecs
from src.components import core
from src import constants


class FatigueSystem:
    """System responsible for updating worker fatigue levels."""

    def update(self, world: tcod.ecs.World) -> None:
        """Update fatigue for all workers based on their state.

        BUSY/MOVING: gain fatigue
        IDLE on breakroom: recover fatigue faster
        NEEDS_REST: mark for recovery or pathfind to breakroom

        Args:
            world: The ECS world.
        """
        # Cache breakroom tile positions for O(1) lookup
        breakroom_positions = []
        for entity in world.Q.all_of(components=[core.Position, core.Zone]):
            zone = entity.components[core.Zone]
            if zone.zone_type == core.ZoneType.BREAKROOM:
                pos = entity.components[core.Position]
                breakroom_positions.append((pos.x, pos.y))
        breakroom_set = set(breakroom_positions)

        for entity in list(world.Q.all_of(components=[core.Worker, core.Fatigue, core.Position])):
            worker = entity.components[core.Worker]
            fatigue = entity.components[core.Fatigue]
            pos = entity.components[core.Position]

            on_breakroom = (pos.x, pos.y) in breakroom_set

            if worker.state in (core.WorkerState.BUSY, core.WorkerState.MOVING):
                fatigue.level = min(
                    constants.FATIGUE_MAX,
                    fatigue.level + constants.FATIGUE_GAIN_RATE
                )
                if fatigue.level >= constants.FATIGUE_THRESHOLD:
                    worker.state = core.WorkerState.NEEDS_REST

            elif worker.state == core.WorkerState.IDLE:
                if on_breakroom and fatigue.level > 0:
                    # Check for adjacent bench bonus
                    bench_bonus = 0
                    for bench in world.Q.all_of(components=[core.Position, core.Placeable]):
                        if bench.components[core.Placeable].placeable_type == core.PlaceableType.BENCH:
                            b_pos = bench.components[core.Position]
                            if max(abs(b_pos.x - pos.x), abs(b_pos.y - pos.y)) <= 1 and bench.components[core.Placeable].operational:
                                bench_bonus = constants.BENCH_FATIGUE_BONUS
                                break

                    recovery_rate = constants.FATIGUE_RECOVERY_RATE + constants.BREAKROOM_FATIGUE_RECOVERY_BONUS + bench_bonus
                    fatigue.level = max(0, fatigue.level - recovery_rate)
                    if fatigue.level == 0:
                        if core.Task in entity.components:
                            task = entity.components[core.Task]
                            if task.target_x == pos.x and task.target_y == pos.y:
                                del entity.components[core.Task]
                        worker.state = core.WorkerState.IDLE

            elif worker.state == core.WorkerState.NEEDS_REST:
                if on_breakroom:
                    # Check for adjacent bench bonus
                    bench_bonus = 0
                    for bench in world.Q.all_of(components=[core.Position, core.Placeable]):
                        if bench.components[core.Placeable].placeable_type == core.PlaceableType.BENCH:
                            b_pos = bench.components[core.Position]
                            if max(abs(b_pos.x - pos.x), abs(b_pos.y - pos.y)) <= 1 and bench.components[core.Placeable].operational:
                                bench_bonus = constants.BENCH_FATIGUE_BONUS
                                break

                    recovery_rate = constants.FATIGUE_RECOVERY_RATE + constants.BREAKROOM_FATIGUE_RECOVERY_BONUS + bench_bonus
                    fatigue.level = max(0, fatigue.level - recovery_rate)
                    if fatigue.level == 0:
                        if core.Task in entity.components:
                            task = entity.components[core.Task]
                            if task.target_x == pos.x and task.target_y == pos.y:
                                del entity.components[core.Task]
                        worker.state = core.WorkerState.IDLE
                elif core.Task not in entity.components:
                    if breakroom_positions:
                        nearest = min(
                            breakroom_positions,
                            key=lambda bp: max(abs(bp[0] - pos.x), abs(bp[1] - pos.y))
                        )
                        entity.components[core.Task] = core.Task(
                            target_x=nearest[0],
                            target_y=nearest[1],
                            reach=0
                        )
                        worker.state = core.WorkerState.MOVING
