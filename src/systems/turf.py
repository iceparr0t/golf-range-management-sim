"""System for handling turf growth and wear."""

import tcod.ecs
from src.components import core
from src import constants


class TurfSystem:
    """System responsible for turf growth cycles and wear accumulation."""

    def __init__(self):
        self._growth_tick = 0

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
            for tag in ["task_seeding", "task_watering", "task_mowing", "task_mat_replacement", "task_repair_washer"]:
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
                    self._spawn_task(world, pos, "task_watering", constants.EFFORT_WATERING)
                elif turf.state == core.TurfState.MATURE and turf.health < constants.MAINTENANCE_HEALTH_THRESHOLD:
                    self._spawn_task(world, pos, "task_mowing", constants.EFFORT_MOWING)
            
            elif turf.turf_type == core.TurfType.MAT:
                if turf.wear >= constants.MAX_TURF_CONDITION:
                    self._spawn_task(world, pos, "task_mat_replacement", constants.EFFORT_MAT_REPLACEMENT)

        # Washer repair tasks
        for entity in world.Q.all_of(components=[core.Position, core.Placeable]):
            placeable = entity.components[core.Placeable]
            if placeable.placeable_type == core.PlaceableType.BALL_WASHER and placeable.condition < constants.WASHER_REPAIR_THRESHOLD:
                pos = entity.components[core.Position]
                if (pos.x, pos.y) not in active_tasks:
                    self._spawn_task(world, pos, "task_repair_washer", constants.WASHER_REPAIR_EFFORT)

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
        """Apply passive turf growth and degradation on a periodic interval.
        
        GRASS SPROUT: slowly gains health, transitions to MATURE at full health.
        GRASS MATURE: slowly loses health, transitions to DIRT at zero health.
        MAT: slowly accumulates wear over time.
        
        Args:
            world: The TCOD ECS world.
        """
        self._growth_tick += 1
        if self._growth_tick % constants.PASSIVE_GROWTH_INTERVAL != 0:
            return
        
        for entity in world.Q.all_of(components=[core.Position, core.Turf]):
            turf = entity.components[core.Turf]
            
            if turf.turf_type == core.TurfType.GRASS:
                if turf.state == core.TurfState.SPROUT:
                    # Sprout grows toward maturity
                    turf.health = min(constants.MAX_TURF_CONDITION, turf.health + constants.PASSIVE_SPROUT_GROWTH)
                    if turf.health >= constants.MAX_TURF_CONDITION:
                        turf.state = core.TurfState.MATURE
                elif turf.state == core.TurfState.MATURE:
                    # Mature grass slowly degrades
                    turf.health = max(0, turf.health - constants.PASSIVE_MATURE_DEGRADATION)
                    if turf.health <= 0:
                        turf.state = core.TurfState.DIRT
            
            elif turf.turf_type == core.TurfType.MAT:
                # Mats slowly accumulate wear
                turf.wear = min(constants.MAX_TURF_CONDITION, turf.wear + constants.PASSIVE_MAT_WEAR)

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
                        turf.health = max(0, turf.health - constants.TURF_WEAR_RATE_GRASS)
                    elif turf.turf_type == core.TurfType.MAT:
                        turf.wear = min(constants.MAX_TURF_CONDITION, turf.wear + constants.TURF_WEAR_RATE_MAT)
