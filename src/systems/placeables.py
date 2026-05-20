"""System for managing placeable facility objects."""

import tcod.ecs
from src.components import core
from src import constants


class PlaceableSystem:
    """System responsible for tracking and evaluating placeable objects."""

    def update(self, world: tcod.ecs.World) -> None:
        """Process placeable objects (rendering handled by RenderingSystem).

        Args:
            world: The ECS world.
        """
        # Deferred: Active placeable logic (e.g., dispenser refill timing, washer condition decay) was deferred to a future phase.
        # Currently relies on RenderingSystem for display and PlaceableSystem.get_satisfaction_bonus for satisfaction calculation.
        pass

    @staticmethod
    def get_satisfaction_bonus(world: tcod.ecs.World, zone_entity: tcod.ecs.Entity) -> float:
        """Calculate the satisfaction bonus from placeables at a zone.

        Args:
            world: The ECS world.
            zone_entity: The zone entity to check.

        Returns:
            Total satisfaction bonus from all placeables at the zone position.
        """
        if core.Position not in zone_entity.components:
            return 0.0

        zone_pos = zone_entity.components[core.Position]
        bonus = 0.0

        for entity in world.Q.all_of(components=[core.Position, core.Placeable]):
            p_pos = entity.components[core.Position]
            placeable = entity.components[core.Placeable]
            if p_pos.x == zone_pos.x and p_pos.y == zone_pos.y and placeable.operational:
                bonus_map = {
                    core.PlaceableType.BALL_DISPENSER: constants.SATISFACTION_BONUS_DISPENSER,
                    core.PlaceableType.BALL_WASHER: constants.SATISFACTION_BONUS_WASHER,
                    core.PlaceableType.BENCH: constants.SATISFACTION_BONUS_BENCH,
                }
                bonus += bonus_map.get(placeable.placeable_type, 0)

        return bonus

    @staticmethod
    def get_render_char(placeable_type: core.PlaceableType) -> str:
        """Get the render character for a placeable type.

        Args:
            placeable_type: The type of placeable.

        Returns:
            The character to render.
        """
        char_map = {
            core.PlaceableType.BALL_DISPENSER: "D",
            core.PlaceableType.BALL_WASHER: "W",
            core.PlaceableType.BENCH: "b",
        }
        return char_map.get(placeable_type, "?")
