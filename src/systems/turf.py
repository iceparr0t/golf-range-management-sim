"""System for handling turf growth and wear."""

import tcod.ecs
from src.components import core


class TurfSystem:
    """System responsible for turf growth cycles and wear accumulation."""

    def update(self, world: tcod.ecs.World) -> None:
        """Update turf states and process wear from active sessions.

        Args:
            world: The TCOD ECS world.
        """
        self._handle_growth(world)
        self._handle_wear(world)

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
            if turf.last_tick > 10:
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
        # Map positions to turf entities for efficient lookup
        turf_map = {}
        for entity in world.Q.all_of(components=[core.Position, core.Turf]):
            pos = entity.components[core.Position]
            turf_map[(pos.x, pos.y)] = entity

        # Find all golfers currently hitting
        for golfer_entity in world.Q.all_of(components=[core.Position, core.Golfer, core.UsageTimer]):
            golfer = golfer_entity.components[core.Golfer]
            if golfer.state != core.GolferState.HITTING:
                continue
                
            # For now, golfers stand ON the tile. 
            # (Phase 3 will move them to adjacent positions).
            pos = golfer_entity.components[core.Position]
            
            turf_entity = turf_map.get((pos.x, pos.y))
            if turf_entity:
                turf = turf_entity.components[core.Turf]
                if turf.turf_type == core.TurfType.GRASS:
                    turf.health = max(0, turf.health - 1)
                elif turf.turf_type == core.TurfType.MAT:
                    turf.wear = min(100, turf.wear + 1)
