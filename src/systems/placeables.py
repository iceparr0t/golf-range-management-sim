"""System for managing placeable facility objects."""

import tcod.ecs
from src.components import core
from src import constants


class PlaceableSystem:
    """System responsible for tracking and evaluating placeable objects."""

    def update(self, world: tcod.ecs.World) -> None:
        """Process active placeable logic each tick.

        - Dispensers: deplete balls as golfers hit nearby
        - Washers: degrade condition over time
        - Benches: static (bonus handled by fatigue system)
        """
        self._process_dispensers(world)
        self._process_washers(world)

    def _process_dispensers(self, world: tcod.ecs.World) -> None:
        """Deplete balls from dispensers near active hitting bays."""
        dispensers = list(world.Q.all_of(components=[core.Position, core.Placeable]))
        dispensers = [d for d in dispensers if d.components[core.Placeable].placeable_type == core.PlaceableType.BALL_DISPENSER]

        for golfer in world.Q.all_of(components=[core.Golfer, core.UsageTimer]).none_of(tags=["destroyed"]):
            if golfer.components[core.Golfer].state != core.GolferState.HITTING:
                continue
            if core.Task in golfer.components:
                continue

            if core.UsageTimer in golfer.relation_tag:
                bay = golfer.relation_tag[core.UsageTimer]
                bay_pos = bay.components[core.Position]

                for dispenser in dispensers:
                    d_pos = dispenser.components[core.Position]
                    placeable = dispenser.components[core.Placeable]

                    if max(abs(d_pos.x - bay_pos.x), abs(d_pos.y - bay_pos.y)) <= 2:
                        if placeable.ball_count > 0:
                            placeable.ball_count -= 1
                        placeable.operational = placeable.ball_count > 0

    def _process_washers(self, world: tcod.ecs.World) -> None:
        """Degrade washer condition near active bays."""
        washers = list(world.Q.all_of(components=[core.Position, core.Placeable]))
        washers = [w for w in washers if w.components[core.Placeable].placeable_type == core.PlaceableType.BALL_WASHER]

        for golfer in world.Q.all_of(components=[core.Golfer, core.UsageTimer]).none_of(tags=["destroyed"]):
            if golfer.components[core.Golfer].state != core.GolferState.HITTING:
                continue

            if core.UsageTimer in golfer.relation_tag:
                bay = golfer.relation_tag[core.UsageTimer]
                bay_pos = bay.components[core.Position]

                for washer in washers:
                    w_pos = washer.components[core.Position]
                    placeable = washer.components[core.Placeable]

                    if max(abs(w_pos.x - bay_pos.x), abs(w_pos.y - bay_pos.y)) <= 2:
                        placeable.condition = max(0, placeable.condition - constants.WASHER_DEGRADE_RATE)
                        if placeable.condition < constants.WASHER_REPAIR_THRESHOLD:
                            placeable.operational = False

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
