"""System for handling turf growth and wear."""

import tcod.ecs
from src.components import core
from src import constants


class TurfSystem:
    """System responsible for turf growth cycles and wear accumulation."""

    def update(self, world: tcod.ecs.World) -> None:
        """Update turf states and process wear from active sessions.

        Args:
            world: The TCOD ECS world.
        """
        self._handle_growth(world)
        self._handle_wear(world)
        self._handle_tasks(world)

    def _handle_tasks(self, world: tcod.ecs.World) -> None:
        """Spawn maintenance tasks based on turf state and condition.

        Args:
            world: The TCOD ECS world.
        """
        # Map positions to active task types for efficient lookup
        active_tasks = {}
        for task_entity in world.Q.all_of(components=[core.Position, core.BuildingSite]):
            pos = task_entity.components[core.Position]
            # Identify task type by tag
            task_type = None
            for tag in ["task_seeding", "task_watering", "task_mowing", "task_mat_replacement"]:
                if tag in task_entity.tags:
                    task_type = tag
                    break
            
            if task_type:
                active_tasks[(pos.x, pos.y)] = task_type

        for entity in world.Q.all_of(components=[core.Position, core.Turf]):
            pos = entity.components[core.Position]
            turf = entity.components[core.Turf]
            
            if (pos.x, pos.y) in active_tasks:
                continue

            if turf.turf_type == core.TurfType.GRASS:
                if turf.state == core.TurfState.DIRT:
                    self._spawn_task(world, pos, "task_seeding", constants.EFFORT_SEEDING)
                elif turf.state == core.TurfState.SPROUT:
                    # Growth logic: maybe spawn watering/mowing if enough time passed?
                    # For simplicity, let's say they always need watering in SPROUT
                    # until they hit MATURE.
                    self._spawn_task(world, pos, "task_watering", constants.EFFORT_WATERING)
                elif turf.state == core.TurfState.MATURE and turf.health < 50:
                    self._spawn_task(world, pos, "task_mowing", constants.EFFORT_MOWING)
            
            elif turf.turf_type == core.TurfType.MAT:
                if turf.wear >= 100:
                    self._spawn_task(world, pos, "task_mat_replacement", constants.EFFORT_MAT_REPLACEMENT)

    def _spawn_task(self, world: tcod.ecs.World, pos: core.Position, tag: str, effort: int) -> None:
        """Helper to create a maintenance task entity.

        Args:
            world: The TCOD ECS world.
            pos: Position of the tile needing maintenance.
            tag: The specific task tag.
            effort: Amount of work required.
        """
        task = world.new_entity()
        task.components[core.Position] = pos
        task.components[core.BuildingSite] = core.BuildingSite(progress=0, effort=effort)
        task.tags.add(tag)

    def _handle_growth(self, world: tcod.ecs.World) -> None:
        """Advance grass growth stages over time.

        Args:
            world: The TCOD ECS world.
        """
        for entity in world.Q.all_of(components=[core.Turf]):
            turf = entity.components[core.Turf]
            
            if turf.turf_type != core.TurfType.GRASS:
                continue
                
            if turf.state == core.TurfState.MATURE:
                continue

            turf.last_tick += 1
            if turf.last_tick > constants.TURF_GROWTH_TICKS:
                turf.last_tick = 0
                if turf.state == core.TurfState.DIRT:
                    turf.state = core.TurfState.SPROUT
                elif turf.state == core.TurfState.SPROUT:
                    turf.state = core.TurfState.MATURE

    def _handle_wear(self, world: tcod.ecs.World) -> None:
        """Apply wear to turf tiles that are being used by golfers.

        Args:
            world: The TCOD ECS world.
        """
        # Find all golfers currently hitting
        for golfer_entity in world.Q.all_of(components=[core.Golfer, core.UsageTimer]):
            golfer = golfer_entity.components[core.Golfer]
            if golfer.state != core.GolferState.HITTING:
                continue
                
            # Use relation to find target turf
            if core.UsageTimer in golfer_entity.relation_tag:
                turf_entity = golfer_entity.relation_tag[core.UsageTimer]
                if core.Turf in turf_entity.components:
                    turf = turf_entity.components[core.Turf]
                    if turf.turf_type == core.TurfType.GRASS:
                        turf.health = max(0, turf.health - 1)
                    elif turf.turf_type == core.TurfType.MAT:
                        turf.wear = min(100, turf.wear + 1)
